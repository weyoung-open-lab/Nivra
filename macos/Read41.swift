import Foundation
import CoreGraphics
import ImageIO
import PDFKit
import Vision
import UniformTypeIdentifiers

func emit(_ row:[String:Any]){
 if let d = try? JSONSerialization.data(withJSONObject:row) {
  FileHandle.standardOutput.write(d)
  FileHandle.standardOutput.write(Data([10]))
 }
}
func fail(_ s:String)->Never{emit(["error":s]);exit(1)}
func readText(_ image:CGImage)throws->String{
 let r=VNRecognizeTextRequest()
 r.recognitionLevel = .accurate
 r.usesLanguageCorrection = true
 let languages=try r.supportedRecognitionLanguages()
 r.recognitionLanguages=["zh-Hans","en-US","zh-Hant"].filter{languages.contains($0)}
 try VNImageRequestHandler(cgImage:image,options:[:]).perform([r])
 // Keep cells with a shared baseline in a single row.
 let boxes=(r.results ?? []).sorted{$0.boundingBox.midY>$1.boundingBox.midY}
 var lines=[[VNRecognizedTextObservation]]()
 for box in boxes{
  if let last=lines.last?.first{
   let a=last.boundingBox,b=box.boundingBox
   if abs(a.midY-b.midY)<0.55*min(a.height,b.height){
    lines[lines.count-1].append(box);continue
   }
  }
  lines.append([box])
 }
 return lines.map{line in
  line.sorted{$0.boundingBox.minX<$1.boundingBox.minX}.compactMap{$0.topCandidates(1).first?.string}.joined(separator:"   |   ")
 }.joined(separator:"\n")
}
func raster(_ page:PDFPage)->CGImage? {
 guard let ref=page.pageRef else{return nil}
 let box=ref.getBoxRect(.cropBox)
 var w=box.width,h=box.height
 if ref.rotationAngle%180 != 0 {swap(&w,&h)}
 guard w.isFinite && h.isFinite && w>0 && h>0 else{return nil}
 let scale=1800/max(w,h)
 let width=max(1,Int(w*scale)),height=max(1,Int(h*scale))
 let rect=CGRect(x:0,y:0,width:width,height:height)
 guard let c=CGContext(data:nil,width:width,height:height,bitsPerComponent:8,bytesPerRow:0,space:CGColorSpaceCreateDeviceRGB(),bitmapInfo:CGImageAlphaInfo.noneSkipLast.rawValue) else{return nil}
 c.setFillColor(gray:1,alpha:1);c.fill(rect)
 c.concatenate(ref.getDrawingTransform(.cropBox,rect:rect,rotate:0,preserveAspectRatio:true))
 c.drawPDFPage(ref);return c.makeImage()
}
func pdf(_ bytes:Data){
 guard let doc=PDFDocument(data:bytes) else{fail("PDF 无法打开，请检查文件是否完整")}
 guard !doc.isLocked else{fail("PDF 已加密，请先在本机解锁并另存副本")}
 guard doc.allowsCopying else{fail("PDF 限制文字复制，未提取内容")}
 guard doc.pageCount>0,doc.pageCount<=500 else{fail("支持 1 至 500 页 PDF，请分卷后读取")}
 var ocr=0,chars=0
 let wanted=Set((CommandLine.arguments.count>2 ? CommandLine.arguments[2]:"").split(separator:",").compactMap{Int($0)})
 for i in 0..<doc.pageCount {
  if !wanted.isEmpty && !wanted.contains(i+1){continue}
  autoreleasepool{
   guard let page=doc.page(at:i) else{fail("PDF 第 \(i+1) 页无法读取")}
   var s=(page.string ?? "").trimmingCharacters(in:.whitespacesAndNewlines)
   var scanned=false
   if s.filter({$0.isLetter || $0.isNumber}).count<12 {
    guard ocr<60 else{fail("需识字的页面超过 60 页，请在问题中指定「第 1-20 页」等范围")}
    ocr+=1
    if let img=raster(page) {
     do{
      let text=try readText(img)
      if text.count>s.count{s=text;scanned=true}
     }catch{if s.isEmpty{fail("PDF 第 \(i+1) 页本机识字失败")}}
    }
   }
   chars+=s.utf8.count
   if chars>8000000{fail("PDF 文字过多，请在问题中指定页码范围")}
   emit(["page":i+1,"pages":doc.pageCount,"text":s,"scanned":scanned])
  }
 }
}
func imageData(_ bytes:Data){
 guard let src=CGImageSourceCreateWithData(bytes as CFData,nil),
       let type=CGImageSourceGetType(src) as String?,
       ["public.png","public.jpeg","public.heic","public.heif","public.tiff","org.webmproject.webp"].contains(type)
 else{fail("图片损坏或不支持该格式，请使用 JPG、PNG 或 HEIC")}
 let props=CGImageSourceCopyPropertiesAtIndex(src,0,nil) as? [CFString:Any]
 guard let w=props?[kCGImagePropertyPixelWidth] as? Int,let h=props?[kCGImagePropertyPixelHeight] as? Int,w>0,h>0,w<=65535,h<=65535,w*h<=96000000 else{fail("图片尺寸异常或超过 9600 万像素")}
 func down(_ limit:Int)->CGImage?{
  let options:[CFString:Any]=[kCGImageSourceCreateThumbnailFromImageAlways:true,kCGImageSourceCreateThumbnailWithTransform:true,kCGImageSourceThumbnailMaxPixelSize:limit,kCGImageSourceShouldCacheImmediately:true]
  return CGImageSourceCreateThumbnailAtIndex(src,0,options as CFDictionary)
 }
 guard let img=down(1800) else{fail("无法解码图片")}
 let ocr=(try? readText(img)) ?? ""
 let limit=CommandLine.arguments.count>2 ? (Int(CommandLine.arguments[2]) ?? 1024):1024
 let pic=down(min(1152,max(512,limit))) ?? img
 let data=NSMutableData()
 guard let dest=CGImageDestinationCreateWithData(data,UTType.jpeg.identifier as CFString,1,nil) else{fail("无法处理图片")}
 let opts:[CFString:Any]=[kCGImageDestinationLossyCompressionQuality:0.91,kCGImageDestinationBackgroundColor:CGColor(gray:1,alpha:1)]
 CGImageDestinationAddImage(dest,pic,opts as CFDictionary)
 guard CGImageDestinationFinalize(dest) else{fail("图片转换失败")}
 emit(["text":String(ocr.prefix(24000)),"base64":data.base64EncodedString(options:[]),"width":w,"height":h])
}
let input=FileHandle.standardInput.readDataToEndOfFile()
switch CommandLine.arguments.dropFirst().first{
case "image":imageData(input)
case "pdf":pdf(input)
default:fail("未知读取方式")
}
