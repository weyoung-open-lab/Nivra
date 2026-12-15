import SwiftUI
import AppKit
import ImageIO

let photoTypes:Set<String>=["png","jpg","jpeg","heic","heif","tif","tiff","webp"]
let officeTypes:Set<String>=["doc","docx","xls","xlsx","ppt","pptx","rtf","pdf"]
struct AttachmentPreview:Identifiable{
 let id=UUID()
 let file:URL
 let text:String
 let detail:String
}
extension URL {
 var ext:String{pathExtension.lowercased()}
 var isPhoto:Bool{photoTypes.contains(ext)}
 var attachmentSymbol:String{
  if isPhoto{return "photo"}
  switch ext{
  case "doc","docx","rtf":return "doc.richtext"
  case "pdf":return "doc.text.image"
  case "xls","xlsx","csv","tsv":return "tablecells"
  case "ppt","pptx":return "rectangle.on.rectangle"
  default:return "doc.text"
  }
 }
 var tintColor:Color{
  switch ext{
  case "doc","docx","rtf":return adaptive(0x3563A2,0x93BCFF)
  case "ppt","pptx":return adaptive(0xBB552D,0xFFAE84)
  case "pdf":return adaptive(0xAE423F,0xF39490)
  default:return sea
  }
 }
}
extension StateModel {
 var hasPhotos:Bool{files.contains(where:{$0.isPhoto})}
 var allowsAttachments:Bool{mode==0 && !busy}
 var inputHint:String{
  if mode==1{return "描述你想要的画面…"}
  if mode==2{return "描述主体、动作和镜头…"}
  if files.isEmpty{return "给 Nivra 发消息，或拖入图片和文件…"}
  if hasPhotos{return "想了解图片中的哪些细节？"}
  if files.contains(where:{$0.ext=="pdf"}){return "询问文档内容，或指定「第 2-4 页」…"}
  return "询问附件内容，或让 Nivra 提取关键信息…"
 }
 var fileCaption:String{files.map{$0.lastPathComponent}.joined(separator:"、")}
 func removeFile(_ u:URL){
  guard !busy else{return}
  files.removeAll{$0==u};pasteData.removeValue(forKey:u);fileSizes.removeValue(forKey:u)
  status="";focus+=1
 }
 func clearFiles(){files=[];pasteData=[:];fileSizes=[:]}
 func addPaste(_ data:Data,_ suffix:String){
  guard allowsAttachments else{return}
  guard !data.isEmpty,data.count<=32*1024*1024 else{status="粘贴图片最大支持 32 MB";return}
  let key=URL(fileURLWithPath:"/NivraClipboard/"+UUID().uuidString+"/粘贴图片-\(pasteIndex)."+suffix)
  pasteData[key]=data;add([key])
  if !files.contains(key){pasteData.removeValue(forKey:key)}else{pasteIndex+=1}
 }
 func add(_ urls:[URL]){
  guard allowsAttachments else{return}
  var incoming=files,sizes=fileSizes
  for u in urls{
   let url=pasteData[u]==nil ? u.standardizedFileURL.resolvingSymlinksInPath():u
   guard u.isFileURL else{status="请选择本机文件";return}
   if incoming.contains(url){continue}
   var size=pasteData[url]?.count
   if size==nil{
    guard let r=try? url.resourceValues(forKeys:[.fileSizeKey,.isRegularFileKey,.ubiquitousItemDownloadingStatusKey]),r.isRegularFile==true,r.ubiquitousItemDownloadingStatus != .notDownloaded else{status="文件不可用，请确保已下载到本机 · "+url.lastPathComponent;return}
    size=r.fileSize
   }
   let mb=url.isPhoto || officeTypes.contains(url.ext) ? 32:2
   guard let size,size>0,size<=mb*1024*1024 else{status="文件为空或超过 \(mb) MB · "+url.lastPathComponent;return}
   sizes[url]=size;incoming.append(url)
  }
  guard incoming.count<=8,incoming.filter({$0.isPhoto}).count<=4 else{status="每次最多 8 个附件，其中图片最多 4 张";return}
  guard sizes.values.reduce(0,+)<=96*1024*1024 else{status="附件合计超过 96 MB，请分批添加";return}
  fileSizes=sizes;files=incoming;status="";focus+=1
 }
 func pick(){
  guard allowsAttachments else{return}
  let panel=NSOpenPanel()
  panel.message="可选图片、PDF、Word、Excel、PowerPoint、文本和代码。最多 8 个附件，其中图片最多 4 张。"
  panel.prompt="添加到对话"
  panel.allowsMultipleSelection=true;panel.canChooseDirectories=false
  if panel.runModal() == .OK{add(panel.urls)}
 }
 func prepareAttachmentInfo(_ selected:[URL])->[[String:String]]{
  selected.map{url in
   if let data=pasteData[url]{return ["name":url.lastPathComponent,"inline":data.base64EncodedString()]}
   return ["path":url.path]
  }
 }
}
struct PhotoThumb:View{
 let file:URL
 let data:Data?
 var side:CGFloat
 @State private var thumb:NSImage?
 var body:some View {
  Group{
   if let thumb{Image(nsImage:thumb).resizable().scaledToFit()}
   else{Image(systemName:"photo").foregroundStyle(sea)}
  }.frame(width:side,height:side).background(paper,in:RoundedRectangle(cornerRadius:7)).clipShape(RoundedRectangle(cornerRadius:7))
  .task(id:file){
   let file=file,inline=data,n=Int(side*2.2)
   let rendered=await Task.detached(priority:.utility){()->CGImage? in
    let opt=[kCGImageSourceShouldCache:false] as CFDictionary
    let src:CGImageSource?
    if let inline{src=CGImageSourceCreateWithData(inline as CFData,opt)}
    else{src=CGImageSourceCreateWithURL(file as CFURL,opt)}
    guard let src else{return nil}
    let prefs:[CFString:Any]=[kCGImageSourceCreateThumbnailFromImageAlways:true,kCGImageSourceThumbnailMaxPixelSize:n,kCGImageSourceCreateThumbnailWithTransform:true]
    return CGImageSourceCreateThumbnailAtIndex(src,0,prefs as CFDictionary)
   }.value
   if let rendered,!Task.isCancelled{thumb=NSImage(cgImage:rendered,size:.zero)}
  }
 }
}
struct AttachmentStrip:View{
 @ObservedObject var m:StateModel
 var body:some View{
  HStack(spacing:8){
   ScrollView(.horizontal){
    HStack(spacing:9){
     ForEach(m.files,id:\.self){u in
      HStack(spacing:4){
       Button{m.start(preview:u)}label:{
        HStack(spacing:9){
         if u.isPhoto{PhotoThumb(file:u,data:m.pasteData[u],side:36)}
         else{Image(systemName:u.attachmentSymbol).font(.system(size:17)).frame(width:34,height:36).foregroundStyle(u.tintColor).background(u.tintColor.opacity(0.09),in:RoundedRectangle(cornerRadius:7))}
         VStack(alignment:.leading,spacing:4){
          Text(u.lastPathComponent).font(.system(size:13,weight:.medium)).lineLimit(1).truncationMode(.middle).frame(maxWidth:162,alignment:.leading)
          let size=ByteCountFormatter.string(fromByteCount:Int64(m.fileSizes[u] ?? 0),countStyle:.file)
          Text((u.ext.isEmpty ? "TXT":u.ext.uppercased())+" · "+size+"  ·  预览").font(.system(size:11)).foregroundStyle(subdued)
         }
        }.contentShape(Rectangle())
       }.buttonStyle(.plain).help("预览提取的内容 · "+u.lastPathComponent)
       Mini("xmark","移除 "+u.lastPathComponent){m.removeFile(u)}.foregroundStyle(subdued)
      }.padding(.vertical,8).padding(.leading,8).padding(.trailing,3).background(paper,in:RoundedRectangle(cornerRadius:12)).overlay(RoundedRectangle(cornerRadius:12).stroke(mist))
     }
    }.padding(1)
   }.scrollIndicators(.hidden)
   if m.files.count>1{Mini("xmark.circle","移除全部附件"){m.clearFiles();m.status=""}.foregroundStyle(subdued)}
  }.frame(height:55).disabled(m.busy)
 }
}
struct PreviewPanel:View{
 let item:AttachmentPreview
 let data:Data?
 @Environment(\.dismiss) var dismiss
 var body:some View{
  VStack(alignment:.leading,spacing:14){
   HStack{
    Image(systemName:item.file.attachmentSymbol).foregroundStyle(item.file.tintColor)
    Text(item.file.lastPathComponent).font(.title3.bold()).lineLimit(1).truncationMode(.middle)
    Spacer()
    CopyBtn(value:item.text)
    Button("完成"){dismiss()}.keyboardShortcut(.defaultAction)
   }
   Text(item.detail).font(.callout).foregroundStyle(subdued)
   HStack(alignment:.top,spacing:14){
    if item.file.isPhoto{PhotoThumb(file:item.file,data:data,side:300)}
    ScrollView{
     Text(verbatim:item.text).font(.system(size:14)).lineSpacing(5).textSelection(.enabled).frame(maxWidth:.infinity,alignment:.leading).padding(16)
    }.frame(maxWidth:.infinity,maxHeight:.infinity).background(card,in:RoundedRectangle(cornerRadius:12)).overlay(RoundedRectangle(cornerRadius:12).stroke(mist))
   }
   Label("仅在本机预览。发送时重新读取附件，长文会按问题选取片段。",systemImage:"lock").font(.caption).foregroundStyle(subdued)
  }.padding(24).frame(width:730,height:502).background(paper)
 }
}
