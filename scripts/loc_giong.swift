import AVFoundation
// loc_giong <vào.wav> <ra.wav> [mức 0-100]: tách giọng khỏi tiếng ồn bằng bộ Sound Isolation có sẵn trên macOS 13 trở lên
let a=CommandLine.arguments
guard a.count>2 else{print("loc_giong <vào.wav> <ra.wav> [mức 0-100]");exit(1)}
let f=try AVAudioFile(forReading:URL(fileURLWithPath:a[1])),fm=f.processingFormat
let d=AudioComponentDescription(componentType:kAudioUnitType_Effect,componentSubType:kAudioUnitSubType_AUSoundIsolation,componentManufacturer:kAudioUnitManufacturer_Apple,componentFlags:0,componentFlagsMask:0)
let e=AVAudioEngine(),p=AVAudioPlayerNode(),u=AVAudioUnitEffect(audioComponentDescription:d)
e.attach(p);e.attach(u);e.connect(p,to:u,format:fm);e.connect(u,to:e.mainMixerNode,format:fm)
AudioUnitSetParameter(u.audioUnit,AudioUnitParameterID(kAUSoundIsolationParam_WetDryMixPercent),kAudioUnitScope_Global,0,Float(a.count>3 ? a[3]:"100")!,0)
AudioUnitSetParameter(u.audioUnit,AudioUnitParameterID(kAUSoundIsolationParam_SoundToIsolate),kAudioUnitScope_Global,0,0,0)     // 0: giọng chất lượng cao
try e.enableManualRenderingMode(.offline,format:fm,maximumFrameCount:4096)
try e.start();p.scheduleFile(f,at:nil);p.play()
var o:AVAudioFile?=try AVAudioFile(forWriting:URL(fileURLWithPath:a[2]),settings:[AVFormatIDKey:kAudioFormatLinearPCM,AVSampleRateKey:fm.sampleRate,AVNumberOfChannelsKey:fm.channelCount,AVLinearPCMBitDepthKey:16,AVLinearPCMIsFloatKey:false])
let b=AVAudioPCMBuffer(pcmFormat:e.manualRenderingFormat,frameCapacity:4096)!
let tre=AVAudioFrameCount(u.latency*fm.sampleRate);let het=f.length+Int64(tre)
while e.manualRenderingSampleTime<het{let n=min(4096,AVAudioFrameCount(het-e.manualRenderingSampleTime));if try e.renderOffline(n,to:b) == .success{try o!.write(from:b)}}
o=nil                                          // phải đóng file thì đầu file mới ghi đúng độ dài
print("trễ \(tre) mẫu, \(f.length) mẫu")
