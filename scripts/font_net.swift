import CoreText
import Foundation
// net <font> <wght> : in ra tung glyph: G <id> <advance> roi cac net M/L/Q/Z theo don vi em
let a=CommandLine.arguments;let ds=CTFontManagerCreateFontDescriptorsFromURL(URL(fileURLWithPath:a[1]) as CFURL) as! [CTFontDescriptor]
let v=[NSNumber(value:0x77676874):NSNumber(value:Double(a[2])!)] as CFDictionary
let d=CTFontDescriptorCreateCopyWithAttributes(ds[0],[kCTFontVariationAttribute:v] as CFDictionary)
let f=CTFontCreateWithFontDescriptor(d,1000,nil);var o=""
for g in 0..<CTFontGetGlyphCount(f){var q=CGGlyph(g);var s=CGSize.zero;CTFontGetAdvancesForGlyphs(f,.horizontal,&q,&s,1);o+="G \(g) \(s.width)\n"
 if let p=CTFontCreatePathForGlyph(f,q,nil){p.applyWithBlock{e in let t=e.pointee,k=t.points
  switch t.type{case .moveToPoint:o+="M \(k[0].x) \(k[0].y)\n";case .addLineToPoint:o+="L \(k[0].x) \(k[0].y)\n";case .addQuadCurveToPoint:o+="Q \(k[0].x) \(k[0].y) \(k[1].x) \(k[1].y)\n";case .addCurveToPoint:o+="C\n";case .closeSubpath:o+="Z\n";@unknown default:break}}}}
FileHandle.standardOutput.write(o.data(using:.utf8)!)
