import AVFoundation
// thong_tin <file...>: mỗi file một dòng: rộng cao hình/giây giây có_tiếng đường_dẫn
for p in CommandLine.arguments.dropFirst(){
  let a=AVURLAsset(url:URL(fileURLWithPath:p));guard let v=a.tracks(withMediaType:.video).first else{print("0 0 0 \(a.duration.seconds) \(a.tracks(withMediaType:.audio).isEmpty ? 0:1) \(p)");continue}
  let s=v.naturalSize.applying(v.preferredTransform)
  print("\(Int(abs(s.width))) \(Int(abs(s.height))) \(v.nominalFrameRate) \(a.duration.seconds) \(a.tracks(withMediaType:.audio).isEmpty ? 0:1) \(p)")
}
