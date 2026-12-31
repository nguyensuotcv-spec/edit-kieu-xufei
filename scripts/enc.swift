import Foundation
import AVFoundation
import CoreVideo
let a = CommandLine.arguments
let out = URL(fileURLWithPath: a[1]); let w = Int(a[2])!; let h = Int(a[3])!; let fps = Int32(a[4])!
try? FileManager.default.removeItem(at: out)
let wr = try AVAssetWriter(outputURL: out, fileType: .mp4)
let inp = AVAssetWriterInput(mediaType: .video, outputSettings: [
    AVVideoCodecKey: AVVideoCodecType.h264, AVVideoWidthKey: w, AVVideoHeightKey: h,
    AVVideoColorPropertiesKey: [AVVideoColorPrimariesKey: AVVideoColorPrimaries_ITU_R_709_2,
        AVVideoTransferFunctionKey: AVVideoTransferFunction_ITU_R_709_2, AVVideoYCbCrMatrixKey: AVVideoYCbCrMatrix_ITU_R_709_2],
    AVVideoCompressionPropertiesKey: [AVVideoAverageBitRateKey: 12_000_000, AVVideoProfileLevelKey: AVVideoProfileLevelH264HighAutoLevel]])
inp.expectsMediaDataInRealTime = false
let ad = AVAssetWriterInputPixelBufferAdaptor(assetWriterInput: inp, sourcePixelBufferAttributes: [
    kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32BGRA, kCVPixelBufferWidthKey as String: w, kCVPixelBufferHeightKey as String: h])
wr.add(inp); wr.startWriting(); wr.startSession(atSourceTime: .zero)
let size = w * h * 4
func readFrame() -> Data? {
    var d = Data(capacity: size)
    while d.count < size {
        let c = FileHandle.standardInput.readData(ofLength: size - d.count)
        if c.isEmpty { return nil }
        d.append(c)
    }
    return d
}
var i: Int64 = 0
while true {
    let more: Bool = autoreleasepool {
        guard let d = readFrame() else { return false }
        var pb: CVPixelBuffer?
        CVPixelBufferPoolCreatePixelBuffer(nil, ad.pixelBufferPool!, &pb)
        CVPixelBufferLockBaseAddress(pb!, [])
        let base = CVPixelBufferGetBaseAddress(pb!)!; let bpr = CVPixelBufferGetBytesPerRow(pb!)
        d.withUnsafeBytes { p in for y in 0..<h { memcpy(base + y * bpr, p.baseAddress! + y * w * 4, w * 4) } }
        CVPixelBufferUnlockBaseAddress(pb!, [])
        while !inp.isReadyForMoreMediaData { usleep(2000) }
        ad.append(pb!, withPresentationTime: CMTime(value: i, timescale: fps)); i += 1
        return true
    }
    if !more { break }
}
inp.markAsFinished()
let sem = DispatchSemaphore(value: 0)
wr.finishWriting { sem.signal() }
sem.wait()
if wr.status != .completed { fputs("fail \(String(describing: wr.error))\n", stderr); exit(1) }
