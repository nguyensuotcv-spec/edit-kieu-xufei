import AVFoundation
import Vision
let u=URL(fileURLWithPath:CommandLine.arguments[1]);let a=AVURLAsset(url:u);let t=a.tracks(withMediaType:.video)[0]
FileHandle.standardError.write("\(t.naturalSize) \(t.nominalFrameRate) \(a.duration.seconds)\n".data(using:.utf8)!)
let r=try! AVAssetReader(asset:a);let o=AVAssetReaderTrackOutput(track:t,outputSettings:[kCVPixelBufferPixelFormatTypeKey as String:kCVPixelFormatType_32BGRA]);r.add(o);r.startReading()
while let b=o.copyNextSampleBuffer(){autoreleasepool{
 guard let p=CMSampleBufferGetImageBuffer(b) else{return}
 let q=VNDetectFaceLandmarksRequest();try? VNImageRequestHandler(cvPixelBuffer:p,options:[:]).perform([q]);let s=CMSampleBufferGetPresentationTimeStamp(b).seconds
 if let f=q.results?.max(by:{$0.boundingBox.width<$1.boundingBox.width}){let c=f.boundingBox
  var d=0.0;if let l=f.landmarks?.leftPupil?.normalizedPoints.first,let m=f.landmarks?.rightPupil?.normalizedPoints.first{let W=Double(CVPixelBufferGetWidth(p)),H=Double(CVPixelBufferGetHeight(p));d=hypot(Double(l.x-m.x)*Double(c.width)*W,Double(l.y-m.y)*Double(c.height)*H)/W}
  print(String(format:"%.3f %.4f %.4f %.4f %.4f",s,d,c.width,c.midX,1-c.midY))}else{print(String(format:"%.3f 0 0 0 0",s))}}}
