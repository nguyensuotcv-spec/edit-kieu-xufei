import AVFoundation
// ghep <hinh.mp4> <ra.mp4> [<file> <tu> <giay> <vi tri>]...: gan tieng cac doan vao ban xem thu
let a = CommandLine.arguments; let c = AVMutableComposition(); func T(_ s: String) -> CMTime { CMTime(seconds: Double(s)!, preferredTimescale: 44100) }
let h = AVURLAsset(url: URL(fileURLWithPath: a[1])); let v = c.addMutableTrack(withMediaType: .video, preferredTrackID: kCMPersistentTrackID_Invalid)!; try v.insertTimeRange(CMTimeRange(start: .zero, duration: h.duration), of: h.tracks(withMediaType: .video)[0], at: .zero)
let u = c.addMutableTrack(withMediaType: .audio, preferredTrackID: kCMPersistentTrackID_Invalid)!; var i = 3
while i + 3 < a.count { let f = AVURLAsset(url: URL(fileURLWithPath: a[i])); if let t = f.tracks(withMediaType: .audio).first { try u.insertTimeRange(CMTimeRange(start: T(a[i+1]), duration: T(a[i+2])), of: t, at: T(a[i+3])) }; i += 4 }
let ra = URL(fileURLWithPath: a[2]); try? FileManager.default.removeItem(at: ra); let e = AVAssetExportSession(asset: c, presetName: AVAssetExportPresetHighestQuality)!; e.outputURL = ra; e.outputFileType = .mp4
let m = DispatchSemaphore(value: 0); e.exportAsynchronously { m.signal() }; m.wait(); if e.status != .completed { fputs("loi \(String(describing: e.error))\n", stderr); exit(1) }
