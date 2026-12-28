import AppKit
import PDFKit
struct Card:Decodable {let title,body,meta,check,ref:String}
struct Sheet:Decodable {let name,unit:String;let cards:[Card];let toc:[String]?}
func url(_ s:String)->URL {URL(fileURLWithPath:s)}
let sheets=try JSONDecoder().decode([Sheet].self,from:Data(contentsOf:url("work/layout.json")))
var rect=CGRect(x:0,y:0,width:595,height:842)
let buffer=NSMutableData()
let ctx=CGContext(consumer:CGDataConsumer(data:buffer)!,mediaBox:&rect,nil)!
let ink=NSColor(red:0.07,green:0.18,blue:0.28,alpha:1),teal=NSColor(red:0,green:0.39,blue:0.38,alpha:1),gray=NSColor(red:0.24,green:0.33,blue:0.43,alpha:1)
func box(_ x:CGFloat,_ y:CGFloat,_ w:CGFloat,_ h:CGFloat,_ c:NSColor){
 c.setFill();NSRect(x:x,y:842-y-h,width:w,height:h).fill()
}
func text(_ s:String,_ x:CGFloat,_ y:CGFloat,_ w:CGFloat,_ h:CGFloat,_ size:CGFloat,_ color:NSColor=ink,_ bold:Bool=false){
 if s.isEmpty{return}
 let style=NSMutableParagraphStyle();style.lineSpacing=2
 let font=NSFont(name:bold ? "HiraginoSans-W6":"HiraginoSans-W3",size:size)!
 let a=NSMutableAttributedString(string:s,attributes:[.font:font,.foregroundColor:color,.paragraphStyle:style])
 let rx=try! NSRegularExpression(pattern:"ll|II")
 for match in rx.matches(in:s,range:NSRange(location:0,length:a.length)){
 a.addAttribute(.font,value:NSFont(name:bold ? "Menlo-Bold":"Menlo-Regular",size:size*0.92)!,range:match.range)
 }
 let opts:NSString.DrawingOptions=[.usesLineFragmentOrigin,.usesFontLeading]
 let b=a.boundingRect(with:NSSize(width:w,height:800),options:opts)
 if b.height>h+0.1 {fatalError("overflow \(b.height) > \(h) \(s)")}
 a.draw(with:NSRect(x:x,y:842-y-h,width:w,height:h),options:opts)
}
for (i,s) in sheets.enumerated(){
 ctx.beginPDFPage(nil)
 NSGraphicsContext.saveGraphicsState()
 NSGraphicsContext.current=NSGraphicsContext(cgContext:ctx,flipped:false)
 box(0,0,595,842,.white);box(0,0,595,7,teal)
 text("SOFTWARE ASSURANCE    /    NASA-STD-8739.8B   +   GNU",40,27,360,19,9,teal,true)
 text(s.unit,392,27,190,20,9,gray)
 text(s.name,40,58,524,44,22,ink,true)
 if let toc=s.toc {
 box(40,116,515,93,ink)
 text("非公式草案   0.1     /     2026.12.28",56,132,470,27,14,.white,true)
 text("本編 45 条    ・    GNU 固有の追加案 6 条    ・    保留 5 件    ・    原典 154 頁",56,171,480,25,11,.white)
 text("目次    /    PDF ページ",40,237,475,27,13,teal,true)
 for (j,t) in toc.enumerated(){
 let x=CGFloat(40+(j/13)*268),y=CGFloat(282+(j%13)*35)
 box(x,y+25,246,0.6,NSColor(white:0.84,alpha:1))
 text(String(t.prefix(2)),x,y,26,22,10,teal,true)
 text(String(t.dropFirst(4)),x+29,y,222,31,10,ink)
 }
 }else{
 for (j,c) in s.cards.enumerated(){
 let y=CGFloat(112+224*j)
 box(40,y,515,1,teal)
 text(c.meta,40,y+10,515,21,10,teal,true)
 text(c.title,40,y+36,515,27,15,ink,true)
 text(c.body,40,y+68,515,82,11.5)
 if !c.check.isEmpty {
 box(40,y+151,515,41,NSColor(red:0.93,green:0.96,blue:0.97,alpha:1))
 text((c.meta.hasPrefix("EXT-") ? "確認例　":"")+c.check,49,y+156,497,34,9.6,gray)
 }
 text(c.ref,40,y+198,515,21,8.4,gray)
 }
 }
 box(40,793,515,0.6,gray)
 text("内部検討用    /    追加案・確認例は未承認     •     N = NASA   /   G = GNU",40,805,450,19,9,gray)
 text(String(format:"%02d",i+1),527,802,40,25,12,teal,true)
 NSGraphicsContext.restoreGraphicsState()
 ctx.endPDFPage()
}
ctx.closePDF()
let doc=PDFDocument(data:buffer as Data)!
let originals=["input/NASA-STD-87398-RevisionB.pdf","input/GNU_Coding_Standards.pdf"].map{PDFDocument(url:url($0))!}
for i in 0..<65 {doc.insert(originals[0].page(at:i)!,at:doc.pageCount)}
try doc.dataRepresentation()!.write(to:url("work/part.pdf"))
