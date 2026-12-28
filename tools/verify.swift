import AppKit
import PDFKit
struct Card:Decodable {let title,body,meta,check,ref:String}
struct Sheet:Decodable {let name,unit:String;let cards:[Card];let toc:[String]?}
func url(_ s:String)->URL {URL(fileURLWithPath:s)}
let sheets=try JSONDecoder().decode([Sheet].self,from:Data(contentsOf:url("work/layout.json")))
let originals=["input/NASA-STD-87398-RevisionB.pdf","input/GNU_Coding_Standards.pdf"].map{PDFDocument(url:url($0))!}
let path=url("output/extended.pdf")
let test=PDFDocument(url:path)!
func norm(_ s:String)->String {s.precomposedStringWithCompatibilityMapping.replacingOccurrences(of:"‒",with:"–").components(separatedBy:.whitespacesAndNewlines).joined()}
var n=sheets.count
for orig in originals {for i in 0..<orig.pageCount {
 let a=orig.page(at:i)!,b=test.page(at:n)!
 if norm(a.string ?? "") != norm(b.string ?? "") {let dif=zip(norm(a.string!),norm(b.string!)).first{$0.0 != $0.1};print("diff",n+1,dif as Any)}
 if a.bounds(for:.mediaBox) != b.bounds(for:.mediaBox){print("size",n,a.bounds(for:.mediaBox),b.bounds(for:.mediaBox))}
 autoreleasepool {
 let size=NSSize(width:800,height:1040)
 if a.thumbnail(of:size,for:.mediaBox).tiffRepresentation != b.thumbnail(of:size,for:.mediaBox).tiffRepresentation { print("pixels",n+1) }
 }
 n+=1
}}
for (i,s) in sheets.enumerated(){
 let p=test.page(at:i)!,body=norm(p.string ?? "")
 for c in s.cards {for v in [c.title,c.meta,c.body,c.check,c.ref] where !v.isEmpty {
 if !body.contains(norm(v)){print("check",i+1,v.prefix(30),norm(v).filter{!body.contains($0)})}
 }}
 if [0,3,6,23].contains(i){
 let im=p.thumbnail(of:NSSize(width:595,height:842),for:.mediaBox)
 try NSBitmapImageRep(data:im.tiffRepresentation!)!.representation(using:.png,properties:[:])!.write(to:url("/private/tmp/guide-\(i).png"))
 }
}
print("pages",n,"bookmarks",test.outlineRoot!.numberOfChildren)
