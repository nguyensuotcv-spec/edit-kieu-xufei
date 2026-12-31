import Speech
import AVFoundation
import Foundation
let url = URL(fileURLWithPath: CommandLine.arguments[1])
let sem = DispatchSemaphore(value: 0)
Task {
  do {
    let t = DictationTranscriber(locale: Locale(identifier: "vi_VN"), contentHints: [], transcriptionOptions: [.punctuation], reportingOptions: [], attributeOptions: [.audioTimeRange])
    let an = SpeechAnalyzer(modules: [t])
    let f = try AVAudioFile(forReading: url)
    let reader = Task { () -> [[Any]] in
      var out: [[Any]] = []
      for try await r in t.results {
        for run in r.text.runs {
          let w = String(r.text[run.range].characters)
          if let tr = run.audioTimeRange { out.append([w, tr.start.seconds, tr.end.seconds]) }
        }
      }
      return out
    }
    if let last = try await an.analyzeSequence(from: f) { try await an.finalizeAndFinish(through: last) } else { await an.cancelAndFinishNow() }
    let o = try await reader.value
    let d = try JSONSerialization.data(withJSONObject: o)
    try d.write(to: URL(fileURLWithPath: CommandLine.arguments[2]))
    print("words", o.count)
  } catch { print("ERR", error) }
  sem.signal()
}
sem.wait()
