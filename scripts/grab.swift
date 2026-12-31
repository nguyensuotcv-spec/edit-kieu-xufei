import AVFoundation
import CoreGraphics
import ImageIO
import UniformTypeIdentifiers
let a = CommandLine.arguments   // video outprefix t1 t2 ...
let asset = AVURLAsset(url: URL(fileURLWithPath: a[1]))
let g = AVAssetImageGenerator(asset: asset)
g.appliesPreferredTrackTransform = true
g.requestedTimeToleranceBefore = .zero; g.requestedTimeToleranceAfter = .zero
g.maximumSize = CGSize(width: 1920, height: 1920)
if a.count == 3 || a[2] == "-" {   // chỉ hỏi thông tin: rộng cao giây
  let v = asset.tracks(withMediaType: .video)[0]; let z = v.naturalSize.applying(v.preferredTransform)
  print(Int(abs(z.width)), Int(abs(z.height)), CMTimeGetSeconds(asset.duration)); exit(0)
}
for (n,s) in a.dropFirst(3).enumerated() {
  let t = CMTime(seconds: Double(s)!, preferredTimescale: 600)
  if let img = try? g.copyCGImage(at: t, actualTime: nil) {
    let u = URL(fileURLWithPath: String(format:"%@_%03d.png", a[2], n))
    let d = CGImageDestinationCreateWithURL(u as CFURL, UTType.png.identifier as CFString, 1, nil)!
    CGImageDestinationAddImage(d, img, nil); CGImageDestinationFinalize(d)
  }
}
