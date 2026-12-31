// enc_alpha out.mov w h fps  < khung BGRA (premultiplied) nối tiếp  -> ProRes 4444 có alpha
import Foundation
import AVFoundation
let a = CommandLine.arguments
let out = URL(fileURLWithPath: a[1]); let w = Int(a[2])!, h = Int(a[3])!; let fps = Int32(a[4])!
try? FileManager.default.removeItem(at: out)
let wr = try! AVAssetWriter(outputURL: out, fileType: .mov)
let inp = AVAssetWriterInput(mediaType: .video, outputSettings: [AVVideoCodecKey: AVVideoCodecType.proRes4444, AVVideoWidthKey: w, AVVideoHeightKey: h])
let ad = AVAssetWriterInputPixelBufferAdaptor(assetWriterInput: inp, sourcePixelBufferAttributes: [kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32BGRA, kCVPixelBufferWidthKey as String: w, kCVPixelBufferHeightKey as String: h])
wr.add(inp); wr.startWriting(); wr.startSession(atSourceTime: .zero)
let size = w * h * 4; var i: Int64 = 0
while true {
    var d = Data(capacity: size)
    while d.count < size { let c = FileHandle.standardInput.readData(ofLength: size - d.count); if c.isEmpty { break }; d.append(c) }
    if d.count < size { break }
    while !inp.isReadyForMoreMediaData { usleep(1000) }
    var pb: CVPixelBuffer?; CVPixelBufferPoolCreatePixelBuffer(nil, ad.pixelBufferPool!, &pb)
    CVPixelBufferLockBaseAddress(pb!, []); let base = CVPixelBufferGetBaseAddress(pb!)!; let rb = CVPixelBufferGetBytesPerRow(pb!)
    d.withUnsafeBytes { p in for y in 0..<h { memcpy(base + y * rb, p.baseAddress! + y * w * 4, w * 4) } }
    CVPixelBufferUnlockBaseAddress(pb!, [])
    ad.append(pb!, withPresentationTime: CMTime(value: i, timescale: fps)); i += 1
}
inp.markAsFinished(); let s = DispatchSemaphore(value: 0); wr.finishWriting { s.signal() }; s.wait(); print("frames", i, wr.status.rawValue)
