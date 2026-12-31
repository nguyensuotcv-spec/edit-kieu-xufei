// tach_nguoi <clip vào> <giây bắt đầu> <số giây> <ra.mov> [rộng cao fps]
// Tách người khỏi nền (Vision, mức accurate) -> ProRes 4444 có alpha. Đặt lớp này TRÊN lớp chữ để chữ nằm sau người.
import Foundation
import AVFoundation
import Vision
import CoreImage
let a = CommandLine.arguments
guard a.count >= 5 else { print("tach_nguoi <vao> <bat dau> <giay> <ra.mov> [w h fps]"); exit(1) }
let W = a.count > 5 ? Int(a[5])! : 1080, H = a.count > 6 ? Int(a[6])! : 1920, fps = Int32(a.count > 7 ? Int(a[7])! : 30)
let asset = AVURLAsset(url: URL(fileURLWithPath: a[1]))
let g = AVAssetImageGenerator(asset: asset)
g.appliesPreferredTrackTransform = true; g.requestedTimeToleranceBefore = .zero; g.requestedTimeToleranceAfter = .zero
let out = URL(fileURLWithPath: a[4]); try? FileManager.default.removeItem(at: out)
let wr = try! AVAssetWriter(outputURL: out, fileType: .mov)
let inp = AVAssetWriterInput(mediaType: .video, outputSettings: [AVVideoCodecKey: AVVideoCodecType.proRes4444, AVVideoWidthKey: W, AVVideoHeightKey: H])
let ad = AVAssetWriterInputPixelBufferAdaptor(assetWriterInput: inp, sourcePixelBufferAttributes: [kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32BGRA, kCVPixelBufferWidthKey as String: W, kCVPixelBufferHeightKey as String: H])
wr.add(inp); wr.startWriting(); wr.startSession(atSourceTime: .zero)
let ctx = CIContext(options: [.cacheIntermediates: false]), srgb = CGColorSpace(name: CGColorSpace.sRGB)!
let req = VNGeneratePersonSegmentationRequest(); req.qualityLevel = .accurate; req.outputPixelFormat = kCVPixelFormatType_OneComponent8
let seq = VNSequenceRequestHandler()
let n = Int((Double(a[3])! * Double(fps)).rounded()), t0 = Double(a[2])!
for i in 0..<n { autoreleasepool {
    let t = CMTime(seconds: t0 + (Double(i) + 0.5) / Double(fps), preferredTimescale: 60000)
    guard let cg = try? g.copyCGImage(at: t, actualTime: nil) else { print("thieu khung", i); return }
    var im = CIImage(cgImage: cg)
    let s = max(Double(W) / im.extent.width, Double(H) / im.extent.height)
    im = im.transformed(by: CGAffineTransform(scaleX: s, y: s))
    im = im.transformed(by: CGAffineTransform(translationX: (Double(W) - im.extent.width) / 2 - im.extent.minX, y: (Double(H) - im.extent.height) / 2 - im.extent.minY)).cropped(to: CGRect(x: 0, y: 0, width: W, height: H))
    try! seq.perform([req], on: im)
    guard let mb = req.results?.first?.pixelBuffer else { return }
    var m = CIImage(cvPixelBuffer: mb)
    m = m.transformed(by: CGAffineTransform(scaleX: Double(W) / m.extent.width, y: Double(H) / m.extent.height))
    let r = im.applyingFilter("CIBlendWithMask", parameters: ["inputBackgroundImage": CIImage(color: .clear).cropped(to: im.extent), "inputMaskImage": m])
    while !inp.isReadyForMoreMediaData { usleep(1000) }
    var pb: CVPixelBuffer?; CVPixelBufferPoolCreatePixelBuffer(nil, ad.pixelBufferPool!, &pb)
    ctx.render(r, to: pb!, bounds: im.extent, colorSpace: srgb)
    ad.append(pb!, withPresentationTime: CMTime(value: CMTimeValue(i), timescale: fps))
} }
inp.markAsFinished(); let sm = DispatchSemaphore(value: 0); wr.finishWriting { sm.signal() }; sm.wait(); print("khung", n, "trang thai", wr.status.rawValue)
