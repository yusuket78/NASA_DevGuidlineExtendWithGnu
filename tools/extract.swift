import PDFKit
import AppKit
for file in CommandLine.arguments.dropFirst() {
 let d=PDFDocument(url:URL(fileURLWithPath:file))!
 for i in 0..<d.pageCount {
 let p=d.page(at:i)!, id=String(format:"%@%03d",file.contains("GNU") ? "G":"N",i+1)
 let s=p.string! as NSString
 try s.write(toFile:"work/text/"+id+".txt",atomically:true,encoding:String.Encoding.utf8.rawValue)
 let lines=p.selection(for:p.bounds(for:.mediaBox))!.selectionsByLine().map{ l -> String in
 let r=l.bounds(for:p)
 return String(format:"%.1f\t%.1f\t%.1f\t%.1f\t%@",r.minX,r.minY,r.maxX,r.height,l.string!.replacingOccurrences(of:"\n",with:" "))
 }
 try lines.joined(separator:"\n").write(toFile:"work/layout/"+id+".tsv",atomically:true,encoding:.utf8)
 let im=p.thumbnail(of:NSSize(width:920,height:1190),for:.mediaBox)
 try NSBitmapImageRep(data:im.tiffRepresentation!)!.representation(using:.jpeg,properties:[.compressionFactor:0.77])!.write(to:URL(fileURLWithPath:"work/images/"+id+".jpg"))
 }}
