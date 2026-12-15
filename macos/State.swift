import SwiftUI
import AVKit
import AppKit

let home = FileManager.default.homeDirectoryForCurrentUser
let base = home.appendingPathComponent("Library/Application Support/Nivra")
let out = base.appendingPathComponent("作品")
let names = ["对话与编程","生成图片","生成视频"]
let icons = ["bubble.left","photo","film"]
let examples = ["用 Python 写一个批量整理下载文件夹的脚本，先预览，不移动文件。","晨雾中的松林与湖泊，远山倒映在水中，柔和的金色阳光，风景摄影","一艘红色帆船在蓝色海面上航行，白云缓缓飘动，电影感"]
let styles = ["自由","摄影","电影","水彩","插画","黏土"]
let tags = ["","editorial photograph, natural light, realistic texture","cinematic framing, dramatic lighting, subtle film grain","watercolor painting, transparent washes, cotton paper","children's book illustration, clean outlines, charming colors","handmade clay animation, miniature diorama, soft light"]
let choices = ["省电 · 4B","均衡 · 9B","深思 · 9B"]
let archive=base.appendingPathComponent("Nivra-threads.json")
let draftURL=base.appendingPathComponent("Nivra-drafts.json")
struct ThreadItem: Codable, Identifiable {
 var id=UUID()
 var turns=[[String:String]]()
 var path=""
 var alias:String?
 var pinned:Bool?
 var title:String{alias ?? String((turns.first?["content"] ?? "新对话").replacingOccurrences(of:"\n",with:" ").prefix(90))}
}
func copyText(_ s:String){NSPasteboard.general.clearContents();NSPasteboard.general.setString(s,forType:.string)}
func saveText(_ code:String,_ name:String){
 let panel=NSSavePanel();panel.nameFieldStringValue=name;panel.directoryURL=out
 if panel.runModal() == .OK,let url=panel.url{do{try code.write(to:url,atomically:true,encoding:.utf8)}catch{NSAlert(error:error).runModal()}}
}
func saveCode(_ lang:String,_ code:String){
 let ext=["python":"py","python3":"py","javascript":"js","typescript":"ts","swift":"swift","html":"html","css":"css","rust":"rs","java":"java","go":"go","json":"json","cpp":"cpp","c":"c","bash":"sh","sql":"sql","ruby":"rb","markdown":"md","jsx":"jsx","tsx":"tsx","svg":"svg","py":"py","js":"js","ts":"ts","sh":"sh","yaml":"yaml"][lang] ?? "txt"
 saveText(code,"main."+ext)
}
struct Snippet:Identifiable { let id=UUID();let language:String;let text:String }
final class StateModel: ObservableObject{
 @Published var mode = 0
 @Published var prompts = ["","",""]
 @Published var paths = ["","",""]
 @Published var answer = ""
 @Published var status = ""
 @Published var busy = false
 @Published var fine = [false,true,false]
 @Published var vectors = [false,false,false]
 @Published var strategy=UserDefaults.standard.object(forKey:"strategy") as? Int ?? 1 {
  didSet{UserDefaults.standard.set(strategy,forKey:"strategy")}
 }
 @Published var ratios = [0,0,1]
 @Published var seconds = 5
 @Published var seed = ""
 @Published var style = [0,0,0]
 @Published var files = [URL]()
 @Published var attachmentPreview:AttachmentPreview?
 var pasteData=[URL:Data]()
 var pasteIndex=1
 var fileSizes=[URL:Int]()
 @Published var player: AVPlayer?
 @Published var photo:NSImage?
 @Published var history = [[String:String]]()
 @Published var active=UUID()
 @Published var pending=""
 @Published var focus=0
 @Published var started=Date()
 @Published var threads:[ThreadItem]=[]
 @Published var snippet:Snippet?
 @Published var editingName=""
 @Published var renameID:UUID?
 @Published var recent=[URL]()
 var job: Process?
 var drafts=[String:String]()
 var saveWork:DispatchWorkItem?
 var damaged=false
 var deep:Bool{strategy != 0}
 var draftKey:String {history.isEmpty ? "new" : active.uuidString}
 var current:ThreadItem?{threads.first{$0.id==active}}
 var modelName:String{
  if mode==0{return hasPhotos ? "视觉 · 4B":choices[strategy]}
  if vectors[mode]{return "矢量创作"}
  return mode==1 ? "DreamShaper 8" : "AnimateDiff Lightning"
 }
 init(){
  if FileManager.default.fileExists(atPath:archive.path){
   do{threads=try JSONDecoder().decode([ThreadItem].self,from:Data(contentsOf:archive))}
   catch{damaged=true;status="对话目录读取失败，已保护原文件。新问答仍保存到作品文件夹。"}
  }
  drafts=(try? JSONDecoder().decode([String:String].self,from:Data(contentsOf:draftURL))) ?? [:]
  prompts=[drafts["new"] ?? "",drafts["image"] ?? "",drafts["video"] ?? ""]
  refresh()
 }
 func refresh(){
  recent=((try? FileManager.default.contentsOfDirectory(at:out,includingPropertiesForKeys:[.contentModificationDateKey],options:.skipsHiddenFiles)) ?? []).filter{["png","mp4"].contains($0.pathExtension) && !$0.lastPathComponent.contains(".partial.")}
  recent.sort{((try? $0.resourceValues(forKeys:[.contentModificationDateKey]).contentModificationDate) ?? .distantPast) > ((try? $1.resourceValues(forKeys:[.contentModificationDateKey]).contentModificationDate) ?? .distantPast)}
 }
 func showMedia(_ url:URL){
  guard !busy else{return}
  player?.pause()
  if url.pathExtension=="mp4"{mode=2;player=AVPlayer(url:url)}else{mode=1;photo=NSImage(contentsOf:url)}
  paths[mode]=url.path;status=url.lastPathComponent
 }
 func restorePrompt(){
  let u=URL(fileURLWithPath:paths[mode]).deletingPathExtension().appendingPathExtension("txt")
  guard let memo=try? String(contentsOf:u,encoding:.utf8) else{status="找不到这件作品的记录";return}
  let text=memo.components(separatedBy:"\n\n").first ?? ""
  if prompts[mode].isEmpty{prompts[mode]=text;focus+=1;status="已填入作品描述，请核对生成选项"}
  else{copyText(text);status="输入框中已有内容，已复制作品描述"}
 }
 func persist(){
  guard !damaged else{return}
  do{try JSONEncoder().encode(threads).write(to:archive,options:.atomic)}
  catch{status="对话目录未保存，回答仍在作品文件夹中"}
 }
 func saveDraft(){
  saveWork?.cancel()
  if !pending.isEmpty{drafts[draftKey]=pending}
  else{drafts[draftKey]=prompts[0].isEmpty ? nil : prompts[0]}
  drafts["image"]=prompts[1];drafts["video"]=prompts[2]
  do{try JSONEncoder().encode(drafts).write(to:draftURL,options:.atomic)}catch{status="本机草稿保存失败"}
 }
 func scheduleSave(){
  saveWork?.cancel()
  let task=DispatchWorkItem{[weak self] in self?.saveDraft()}
  saveWork=task;DispatchQueue.main.asyncAfter(deadline:.now()+0.55,execute:task)
 }
 func storeThread(){
  var t=current ?? ThreadItem();t.id=active;t.turns=history;t.path=paths[0]
  threads.removeAll{$0.id==active};threads.insert(t,at:0);persist()
 }
 func switchTo(_ i:Int){guard !busy else{return};player?.pause();mode=i;status="";focus+=1;if i>0{refresh()}}
 func openThread(_ item:ThreadItem?){
  guard !busy else{return}
  saveDraft();switchTo(0);active=item?.id ?? UUID()
  history=item?.turns ?? [];answer="";pending="";clearFiles();paths[0]=item?.path ?? ""
  prompts[0]=drafts[draftKey] ?? ""
 }
 func branch(_ i:Int,send:Bool){
  guard !busy, history.indices.contains(i),history[i]["role"]=="user" else{return}
  saveDraft()
  let text=history[i]["content"] ?? ""
  active=UUID();history=Array(history.prefix(i));answer="";paths[0]=""
  if !history.isEmpty{storeThread()}
  prompts[0]=text;focus+=1
  status="已保留原对话，修改后会另存为新对话"+(files.isEmpty ? "":" · 已沿用当前附件")
  if send{start()}
 }
 func pin(_ item:ThreadItem){if let i=threads.firstIndex(where:{$0.id==item.id}){threads[i].pinned = !(item.pinned ?? false);persist()}}
 func rename(_ item:ThreadItem){editingName=item.title;renameID=item.id}
 func commitRename(){
  let title=editingName.trimmingCharacters(in:.whitespacesAndNewlines)
  if let i=threads.firstIndex(where:{$0.id==renameID}){threads[i].alias=title.isEmpty ? nil:String(title.prefix(90));persist()}
  renameID=nil
 }
 func export(_ item:ThreadItem){
  let text=item.turns.map{($0["role"]=="user" ? "## 我" : "## Nivra")+"\n\n"+($0["content"] ?? "")}.joined(separator:"\n\n")
  saveText("# "+item.title+"\n\n"+text+"\n","Nivra-对话.md")
 }
 func forget(_ id:UUID){
  guard !busy else{return}
  if active==id{openThread(nil)}
  threads.removeAll{$0.id==id};drafts.removeValue(forKey:id.uuidString);persist();saveDraft()
 }
 func clear(){guard !busy else{return};prompts[mode]="";paths[mode]="";status="";if mode==2{player?.pause();player=nil};if mode==1{photo=nil};focus+=1}
 func check(){
  guard !busy else{return}
  let p=Process(), reader=Pipe()
  p.executableURL=URL(fileURLWithPath:"/usr/bin/sandbox-exec")
  p.currentDirectoryURL=base
  p.arguments=["-f",base.appendingPathComponent("closed.sb").path,base.appendingPathComponent("mediaenv/bin/python").path,"-I",base.appendingPathComponent("health41.py").path]
  p.standardOutput=reader
  do {try p.run()} catch {status=error.localizedDescription;return}
  busy=true;started=Date();status="检查本地资源和推理环境…";job=p
  DispatchQueue.global().async{
   let result=String(decoding:reader.fileHandleForReading.readDataToEndOfFile(),as:UTF8.self).trimmingCharacters(in:.whitespacesAndNewlines)
   p.waitUntilExit()
   DispatchQueue.main.async{self.status=result.isEmpty ? "检查未完成" : result;self.busy=false;self.job=nil}
  }
 }
 func stop(){if let p=job,p.isRunning{status="正在停止…";p.terminate()}}
 func start(preview:URL?=nil){
  let idx=mode, typed=prompts[mode].trimmingCharacters(in:.whitespacesAndNewlines)
  let prompt=typed.isEmpty && idx==0 && !files.isEmpty && preview==nil ? (hasPhotos ? "请描述图片中的主体、动作和背景，并概括其他附件的内容。":"请按文件概括主要内容，列出关键数据并标注出处。"):typed
  guard !busy,preview != nil || !prompt.isEmpty else{return}
  guard prompt.count<=24000 else{status="输入过长，请分段发送。";return}
  let selected=idx==0 ? (preview.map{[$0]} ?? files):[]
  let pictures=selected.contains(where:{$0.isPhoto})
  let parts=prepareAttachmentInfo(selected)
  let savedPrompt=prompts[mode]
  if idx>0 && !vectors[idx] && !seed.isEmpty && UInt32(seed)==nil{status="种子请填 0 至 4294967295 的整数，或留空";return}
  let p=Process(), reader=Pipe(), writer=Pipe()
  p.executableURL=URL(fileURLWithPath:"/usr/bin/sandbox-exec")
  p.currentDirectoryURL=base
  let large=idx==0 && deep && !pictures && preview==nil
  let closed=large || preview != nil
  p.arguments=["-f",base.appendingPathComponent(closed ? "closed.sb":"local.sb").path,base.appendingPathComponent(large ? "llm/bin/python":"mediaenv/bin/python").path,"-I",base.appendingPathComponent("launch41.py").path,idx==0 ? "coder41":"engine4"]
  p.standardOutput=reader;p.standardInput=writer
  let log=base.appendingPathComponent("last41.log")
  FileManager.default.createFile(atPath:log.path,contents:nil)
  p.standardError=try? FileHandle(forWritingTo:log)
  let pref=UserDefaults.standard.string(forKey:"preferences") ?? ""
  let tag=idx==0 || vectors[idx] ? "" : tags[style[idx]]
  let payload:[String:Any]=["mode":idx,"prompt":prompt,"styleTag":tag,"vector":vectors[idx],"quality":fine[idx],"history":idx==0 ? Array(history.suffix(16)) : [],"attachments":parts,"preview":preview != nil,"deep":large,"strategy":strategy==2 ? "reason":"balanced","preferences":pref,"ratio":ratios[idx],"seed":seed,"seconds":seconds]
  guard let data=try? JSONSerialization.data(withJSONObject:payload) else{status="无法读取输入";return}
  do {try p.run()} catch {status=error.localizedDescription;return}
  saveDraft();busy=true;status="准备中…";job=p;started=Date()
  let previousPath=paths[idx]
  if preview==nil{paths[idx]=""}
  if idx==0 && preview==nil{pending=prompt;answer="";prompts[0]=""}
  if idx==2{player?.pause();player=nil}
  DispatchQueue.global().async {
   try? writer.fileHandleForWriting.write(contentsOf:data)
   try? writer.fileHandleForWriting.close()
   var buffer=Data()
   while true {
    let chunk=reader.fileHandleForReading.availableData
    if chunk.isEmpty {break}
    buffer.append(chunk)
    while let i=buffer.firstIndex(of:10){
     let line=buffer[..<i];buffer.removeSubrange(...i)
     guard let d=(try? JSONSerialization.jsonObject(with:line)) as? [String:String] else{continue}
     DispatchQueue.main.async {
      if let value=d["preview"],let file=preview{
       self.attachmentPreview=AttachmentPreview(file:file,text:value,detail:d["detail"] ?? "")
       self.status=""
      }
      if let s=d["status"]{self.status=s}
      if d["reset"] != nil{self.answer=""}
      if let s=d["token"]{self.answer+=s;if self.status != "正在生成…"{self.status="正在生成…"}}
      if let s=d["error"]{self.status="出错了 · "+s}
      if let path=d["path"]{
       self.paths[idx]=path
       self.status=idx==0 ? "" : "已保存到本机作品文件夹"
       if idx==2{self.player=AVPlayer(url:URL(fileURLWithPath:path));self.player?.play()}
       if idx==1{self.photo=NSImage(contentsOfFile:path)}
       if idx==0{
        self.drafts.removeValue(forKey:self.draftKey)
        let check=d["check"] ?? ""
        let model=check.hasPrefix("本机") ? "工具" : self.modelName
        let info=[model,(d["elapsed"] ?? "")+" 秒",check].filter{!$0.isEmpty}.joined(separator:"  ·  ")
        self.history += [["role":"user","content":prompt,"attachments":self.fileCaption],["role":"assistant","content":self.answer,"info":info]]
        self.pending="";self.storeThread();self.saveDraft()
       }else{self.refresh()}
      }
     }
    }
   }
   p.waitUntilExit()
   DispatchQueue.main.async {
    self.busy=false;self.job=nil;self.focus+=1
    if preview != nil{
     if self.attachmentPreview==nil && !self.status.hasPrefix("出错"){self.status="预览已停止"}
     return
    }
    if self.paths[idx].isEmpty {
     self.paths[idx]=previousPath
     if idx==0{self.pending="";self.prompts[0]=savedPrompt;self.answer=""}
     if idx==2 && !previousPath.isEmpty{self.player=AVPlayer(url:URL(fileURLWithPath:previousPath))}
     if !self.status.hasPrefix("出错"){self.status="已停止，本次输入已保留。"}
    }
   }
  }
 }
}
