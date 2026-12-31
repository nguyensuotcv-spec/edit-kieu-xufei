import AVFoundation
// doan <video> <bat dau> <giay> <rong> <cao>: xuat khung BGRA 30 hinh/giay ra stdout
let a = CommandLine.arguments; let asset = AVURLAsset(url: URL(fileURLWithPath: a[1])); let s = Double(a[2])!, d = Double(a[3])!, w = Int(a[4])!, h = Int(a[5])!
let v = asset.tracks(withMediaType: .video)[0]; let r = try AVAssetReader(asset: asset); r.timeRange = CMTimeRange(start: CMTime(seconds: max(0, s - 0.1), preferredTimescale: 600), duration: CMTime(seconds: d + 0.3, preferredTimescale: 600))
let o = AVAssetReaderTrackOutput(track: v, outputSettings: [kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32BGRA, kCVPixelBufferWidthKey as String: w, kCVPixelBufferHeightKey as String: h]); r.add(o); r.startReading()
let n = Int((d * 30).rounded()); var k = 0; var cu = Data()
func lay(_ p: CVPixelBuffer) -> Data { CVPixelBufferLockBaseAddress(p, .readOnly); defer { CVPixelBufferUnlockBaseAddress(p, .readOnly) }
  let b = CVPixelBufferGetBaseAddress(p)!, l = CVPixelBufferGetBytesPerRow(p); var q = Data(capacity: w * h * 4); for y in 0..<h { q.append(Data(bytes: b + y * l, count: w * 4)) }; return q }
while k < n, let b = o.copyNextSampleBuffer() { autoreleasepool { let t = CMTimeGetSeconds(CMSampleBufferGetPresentationTimeStamp(b)); guard let p = CMSampleBufferGetImageBuffer(b) else { return }
  while k < n && !cu.isEmpty && s + Double(k) / 30 < t - 0.004 { FileHandle.standardOutput.write(cu); k += 1 }; cu = lay(p) } }
while k < n && !cu.isEmpty { FileHandle.standardOutput.write(cu); k += 1 }
