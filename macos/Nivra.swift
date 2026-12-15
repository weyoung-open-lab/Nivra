import SwiftUI
import AppKit
import AVKit
import UniformTypeIdentifiers
let testSVG="请仅用一个 svg 代码块画一只正在骑自行车的鹈鹕。侧视图，白羽毛、长橙色喙和喉囊，两只脚踩在踏板上，车架、两个带辐条的完整车轮都要清楚。用 800×600 的 viewBox，简洁矢量插画，限 35 个图形。不使用脚本、链接、外部资源。"
let testFilm="side view, full body, one white anthropomorphic pelican with a long orange bill riding a red bicycle, pedaling along a seaside road, two visible wheels, blue sky, charming storybook cartoon illustration"
struct Row:View {
 var icon:String;var label:String;var active=false;var action:()->Void
 @State var hover=false
 var body:some View {
  Button(action:action){
   HStack(spacing:11){
    if !icon.isEmpty{Image(systemName:icon).frame(width:17).foregroundStyle(active || icon=="plus.circle.fill" ? sea:ink)}
    Text(label).lineLimit(1).font(.system(size:14,weight:active ? .medium:.regular))
    Spacer(minLength:0)
   }.padding(.horizontal,11).frame(height:36).background(active ? sea.opacity(0.09) : hover ? mist:Color.clear,in:RoundedRectangle(cornerRadius:9)).contentShape(Rectangle())
  }.buttonStyle(.plain).onHover{hover=$0}
 }
}
struct Settings:View{
 @AppStorage("preferences") var preferences=""
 @AppStorage("enter") var enter=true
 @AppStorage("theme") var theme=0
 @AppStorage("readerSize") var size=16.0
 @Environment(\.dismiss) var dismiss
 var body:some View{
  VStack(alignment:.leading,spacing:22){
   HStack{Text("偏好设置").font(.title2.bold());Spacer();Button("完成"){dismiss()}.keyboardShortcut(.defaultAction)}
   Picker("外观",selection:$theme){Text("跟随系统").tag(0);Text("浅色").tag(1);Text("深色").tag(2)}.pickerStyle(.segmented)
   HStack{Text("正文字号");Slider(value:$size,in:14...21,step:1);Text("\(Int(size))").monospacedDigit()}
   Toggle("回车发送，Shift + 回车换行",isOn:$enter)
   VStack(alignment:.leading,spacing:9){
    Text("希望 Nivra 怎样回答？").font(.headline)
    TextEditor(text:$preferences).font(.body).scrollContentBackground(.hidden).padding(10).background(rail,in:RoundedRectangle(cornerRadius:10)).frame(height:126)
    Text("例如，默认用中文，写代码时优先 Swift。保存在本机，对后续问答生效。\(preferences.count) / 1200").foregroundStyle(subdued).font(.caption)
   }
   Divider()
   HStack{Label("模型在本机运行",systemImage:"lock");Spacer();Button("使用说明"){NSWorkspace.shared.open(base.appendingPathComponent("使用说明.txt"))}}
  }.onChange(of:preferences){_,s in if s.count>1200{preferences=String(s.prefix(1200))}}.padding(27).frame(width:474).background(paper)
 }
}
struct Studio:View{
 @Environment(\.openWindow) var openWindow
 @StateObject var m=StateModel()
 @AppStorage("sidebar") var sidebar=true
 @AppStorage("theme") var theme=0
 @AppStorage("enter") var enter=true
 @State var query=""
 @State var searching=false
 @State var prefs=false
 @State var library=false
 @State var follow=true
 @State var drag=false
 @State var inputHeight:CGFloat=30
 @FocusState var searchFocus:Bool
 var empty:Bool{m.mode==0 ? m.history.isEmpty && m.pending.isEmpty:m.paths[m.mode].isEmpty}
 var title:String{m.mode==0 ? m.current?.title ?? (m.pending.isEmpty ? "新对话":"正在回答") : names[m.mode]}
 func search(){sidebar=true;searching=true;DispatchQueue.main.asyncAfter(deadline:.now()+0.1){searchFocus=true}}
 func useExample(_ text:String){
  guard m.prompts[m.mode].isEmpty else{m.status="输入框中已有内容，请先保存或清空";return}
  m.prompts[m.mode]=text;m.focus+=1
 }
 func pelican(){
  if m.mode==2 && !m.vectors[2] && m.seed.isEmpty{m.seed="42"}
  useExample(m.mode==0 ? testSVG:testFilm)
 }
 func caption(_ s:String)->some View{Text(s).font(.system(size:12,weight:.medium)).foregroundStyle(subdued).padding(.leading,11).padding(.top,19).padding(.bottom,5)}
 @ViewBuilder func actions(_ item:ThreadItem)->some View{
  Button(item.pinned==true ? "取消置顶":"置顶"){m.pin(item)}
  Button("重命名…"){m.rename(item)}
  Button("导出对话为 Markdown…"){m.export(item)}
  Divider()
  Button("从列表移除，保留作品文件"){m.forget(item.id)}.disabled(m.busy)
 }
 var list:some View{
  let results=m.threads.filter{t in query.isEmpty || t.title.localizedCaseInsensitiveContains(query) || t.turns.contains{($0["content"] ?? "").localizedCaseInsensitiveContains(query)}}
  return ScrollView{
   LazyVStack(alignment:.leading,spacing:1){
    ForEach([true,false],id:\.self){pin in
     let items=results.filter{($0.pinned ?? false)==pin}
     if !items.isEmpty{
      caption(pin ? "已置顶":"最近对话")
      ForEach(items){item in
       Row(icon:pin ? "pin.fill":"",label:item.title,active:m.active==item.id && m.mode==0){m.openThread(item)}.disabled(m.busy).contextMenu{actions(item)}.help(item.title)
      }
     }
    }
    if results.isEmpty{caption(query.isEmpty ? "暂无对话":"没有匹配的对话")}
   }
  }.scrollIndicators(.hidden)
 }
 var left:some View{
  VStack(alignment:.leading,spacing:3){
   HStack(spacing:7){
    Avatar(size:34);Text("Nivra").font(.custom("Georgia-Bold",size:24));Spacer()
    Mini("sidebar.left","收起侧栏"){sidebar=false}.foregroundStyle(subdued)
   }.padding(.horizontal,6).padding(.bottom,18)
   Row(icon:"plus.circle.fill",label:"新对话"){m.openThread(nil)}.disabled(m.busy)
   Row(icon:"magnifyingglass",label:"搜索对话"){if searching{searching=false;query="";m.focus+=1}else{search()}}
   if searching{
    HStack{TextField("搜索标题或正文",text:$query).textFieldStyle(.plain).focused($searchFocus).onExitCommand{searching=false;query=""}
     Mini("xmark.circle.fill","结束搜索"){searching=false;query="";m.focus+=1}
    }.padding(.horizontal,10).padding(.vertical,4).background(card,in:RoundedRectangle(cornerRadius:9))
   }
   Row(icon:"folder",label:"本地作品"){m.refresh();library=true}
   caption("创作")
   ForEach(0..<3,id:\.self){i in
    Row(icon:icons[i],label:names[i],active:m.mode==i){m.switchTo(i)}.disabled(m.busy)
   }
   list
   Divider().padding(.vertical,7)
   Row(icon:"checkmark.shield",label:"离线自检"){m.check()}.disabled(m.busy)
   HStack(spacing:10){
    Button{openWindow(id:"brand")}label:{VStack(alignment:.leading,spacing:3){
     Text("WE YOUNG").font(.system(size:12,weight:.semibold)).tracking(1.3);Text("Nivra  1.0").font(.caption).foregroundStyle(subdued)
    }}.buttonStyle(.plain).help("关于 Nivra")
    Spacer()
    Mini("slider.horizontal.3","偏好设置"){prefs=true}
   }.padding(.horizontal,11).padding(.vertical,10)
  }.padding(14).frame(width:225).background(rail)
 }
 var libraryPanel:some View{
  VStack(alignment:.leading,spacing:18){
   HStack{Text("本地作品").font(.title2.bold());Spacer();Button("打开作品文件夹"){NSWorkspace.shared.open(out)};Button("完成"){library=false}.keyboardShortcut(.defaultAction)}
   Text("在这里回看图片和视频。对话、代码和生成记录可在作品文件夹中找到。").font(.callout).foregroundStyle(subdued)
   List(m.recent,id:\.self){url in
    HStack{
     let isPhoto=url.pathExtension=="png"
     Image(systemName:isPhoto ? "photo":"film").frame(width:26).foregroundStyle(sea)
     Text(url.lastPathComponent).lineLimit(1);Spacer()
     Button("查看"){library=false;m.showMedia(url)}.disabled(m.busy)
     Mini("folder","在访达中显示"){NSWorkspace.shared.activateFileViewerSelecting([url])}
    }.padding(.vertical,4)
   }.scrollContentBackground(.hidden).background(card,in:RoundedRectangle(cornerRadius:12))
  }.padding(26).frame(width:575,height:435).background(paper)
 }
 var top:some View{
  HStack(spacing:10){
   if !sidebar{
    Mini("sidebar.left","展开侧栏"){sidebar=true}
    Mini("square.and.pencil","新对话"){m.openThread(nil)}.disabled(m.busy)
   }
   Text(title).lineLimit(1).font(.system(size:14,weight:.medium))
   if let item=m.current,m.mode==0{
    Menu{actions(item)}label:{Image(systemName:"chevron.down")}.menuStyle(.borderlessButton).menuIndicator(.hidden).fixedSize()
   }
   Spacer()
   if !m.paths[m.mode].isEmpty{
    if m.mode>0{
     Mini("text.badge.plus","复用这件作品的描述"){m.restorePrompt()}.disabled(m.busy)
     Mini("square.and.pencil","清空并创作新作品"){m.clear()}.disabled(m.busy)
    }
    Mini("folder","在访达中显示"){NSWorkspace.shared.activateFileViewerSelecting([URL(fileURLWithPath:m.paths[m.mode])])}
   }
   HStack(spacing:6){Image(systemName:"lock.fill").font(.system(size:10));Text("本机离线").font(.system(size:12,weight:.medium))}.foregroundStyle(sea).padding(.horizontal,11).padding(.vertical,7).background(sea.opacity(0.07),in:Capsule()).help("推理仅在此 Mac 上进行")
   Menu{
    Button("偏好设置…"){prefs=true};Button("使用说明"){NSWorkspace.shared.open(base.appendingPathComponent("使用说明.txt"))};Button("关于 Nivra"){openWindow(id:"brand")}
   }label:{Image(systemName:"ellipsis")}.menuStyle(.borderlessButton).menuIndicator(.hidden).fixedSize()
  }.padding(.horizontal,23).frame(height:54)
 }
 var settings:some View{
  VStack(spacing:11){
   HStack(spacing:12){
    Toggle("矢量",isOn:$m.vectors[m.mode])
    if !m.vectors[m.mode] {
     Picker("风格",selection:$m.style[m.mode]){ForEach(styles.indices,id:\.self){Text(styles[$0]).tag($0)}}.labelsHidden().frame(width:78)
     Picker("比例",selection:$m.ratios[m.mode]){Text("方形").tag(0);Text("横版").tag(1);Text("竖版").tag(2)}.labelsHidden().pickerStyle(.segmented).frame(width:152)
     Picker("质量",selection:$m.fine[m.mode]){Text("快速").tag(false);Text(m.mode==1 ? "精细 ×2":"精细").tag(true)}.labelsHidden().pickerStyle(.segmented).frame(width:131)
     Spacer(minLength:0)
     TextField("随机种子",text:$m.seed).textFieldStyle(.roundedBorder).frame(width:102)
    }else{Spacer();Text("独立图层 · 矢量绘制").foregroundStyle(subdued)}
   }
   if m.mode==2{
    HStack{Picker("时长",selection:$m.seconds){ForEach([2,5,6,7,8,9,10],id:\.self){i in Text("\(i) 秒").tag(i)}}.pickerStyle(.segmented).frame(maxWidth:476);Spacer();Text(m.vectors[2] ? "24 帧/秒":"8 帧/秒").font(.caption).foregroundStyle(subdued)}
   }
  }.padding(.horizontal,5).disabled(m.busy)
 }
 var composerTools:some View{
  HStack(spacing:13){
   if m.mode==0{
    Button{m.pick()}label:{Image(systemName:"plus").font(.system(size:16)).frame(width:30,height:30).background(paper,in:Circle()).overlay(Circle().stroke(mist))}.help("添加图片、PDF、Word、Excel、PPT、文本或代码  ⌘O").accessibilityLabel("添加图片和文件").disabled(m.busy)
    Menu{
     Button("四则运算    /calc"){useExample("/calc ")}
     Button("排版 JSON    /json"){useExample("/json ")}
     Button("检查 Python 语法    /check"){useExample("/check\n")}
     Divider()
     Button("鹈鹕骑车测试"){pelican()}
    }label:{Label("工具",systemImage:"wrench.and.screwdriver")}.menuStyle(.borderlessButton).fixedSize().disabled(m.busy)
   }else{
    Menu{ForEach(0..<3,id:\.self){i in Button(names[i]){m.switchTo(i)}}}label:{Label(names[m.mode],systemImage:icons[m.mode])}.menuStyle(.borderlessButton).fixedSize().disabled(m.busy)
   }
   Spacer()
   if m.mode==0 && m.hasPhotos{
    Label("视觉 · 4B",systemImage:"eye").font(.callout).foregroundStyle(sea).help("附图时使用本机视觉模型。移除图片后恢复原模型。")
   }else if m.mode==0{
    Menu{
     Picker("本机模型",selection:$m.strategy){
      Text("省电 · 4B    轻量对话").tag(0)
      Text("均衡 · 9B    写作与代码复核").tag(1)
      Text("深思 · 9B    多步推理，等待较久").tag(2)
     }.pickerStyle(.inline)
    }label:{HStack{if m.strategy==2{Image(systemName:"brain.head.profile")};Text(m.modelName)}}.menuStyle(.borderlessButton).fixedSize().disabled(m.busy)
   }else{Text(m.modelName).font(.callout).foregroundStyle(subdued)}
   if m.busy{
    Button{m.stop()}label:{Image(systemName:"stop.fill").foregroundStyle(.white).frame(width:35,height:35).background(buttonGreen,in:Circle())}.help("停止")
   }else{
    let ready = (m.mode==0 && !m.files.isEmpty) || !m.prompts[m.mode].trimmingCharacters(in:.whitespacesAndNewlines).isEmpty
    Button{m.start()}label:{Image(systemName:"arrow.up").font(.system(size:17,weight:.semibold)).foregroundStyle(.white).frame(width:35,height:35).background(ready ? buttonGreen:buttonGreen.opacity(0.47),in:Circle())}.disabled(!ready).keyboardShortcut(.return,modifiers:.command).help(m.mode==0 && m.prompts[0].isEmpty && !m.files.isEmpty ? "直接发送，自动概括附件":"发送 ⌘ + 回车")
   }
  }.buttonStyle(.plain)
 }
 var editor:some View{
  VStack(alignment:.leading,spacing:13){
   if m.mode==0 && !m.files.isEmpty{AttachmentStrip(m:m)}
   ZStack(alignment:.topLeading){
    if m.prompts[m.mode].isEmpty{Text(m.inputHint).foregroundStyle(subdued).padding(.horizontal,5).padding(.top,3).allowsHitTesting(false)}
    InputBox(text:$m.prompts[m.mode],height:$inputHeight,disabled:m.busy,focus:m.focus,enter:enter,send:{m.start()},add:{m.add($0)},pasteImage:m.mode==0 ? {m.addPaste($0,$1)}:nil)
   }.font(.system(size:16)).frame(height:max(empty ? 66:37,inputHeight))
   composerTools
  }.padding(17).background(card,in:RoundedRectangle(cornerRadius:22)).overlay(RoundedRectangle(cornerRadius:22).stroke(drag ? sea:ink.opacity(0.14),lineWidth:drag ? 2:1)).shadow(color:.black.opacity(0.055),radius:9,y:4)
  .onDrop(of:[UTType.fileURL],isTargeted:$drag){items in
   guard m.mode==0 && !m.busy else{return false}
   for item in items{item.loadDataRepresentation(forTypeIdentifier:UTType.fileURL.identifier){data,_ in
    if let data,let url=URL(dataRepresentation:data,relativeTo:nil){DispatchQueue.main.async{m.add([url])}}
   }}
   return true
  }
 }
 func chip(_ title:String,_ symbol:String,_ action:@escaping ()->Void)->some View {
  Button(action:action){Label(title,systemImage:symbol).font(.system(size:13)).padding(.horizontal,13).padding(.vertical,8).background(card.opacity(0.43),in:Capsule()).overlay(Capsule().stroke(ink.opacity(0.13)))}.buttonStyle(.plain)
 }
 var suggestions:some View{
  HStack(spacing:10){
   if m.mode==0 && !m.files.isEmpty{
    chip(m.hasPhotos ? "描述图片":"概括要点",m.hasPhotos ? "photo":"text.alignleft"){useExample(m.hasPhotos ? "请描述图片中的主体、动作和背景。":"请按文件概括主要内容，列出关键数据并标注出处。")}
    if let first=m.files.first,m.files.count==1{chip("预览原文","text.viewfinder"){m.start(preview:first)}}
    if m.files.count>1{chip("比较附件","rectangle.split.2x1"){useExample("请比较这些附件的主要内容，指出相同点和差异，并注明文件名。")}}
    chip("继续添加","plus"){m.pick()}
   }else if m.mode==0{
    chip("写代码","chevron.left.forwardslash.chevron.right"){useExample(examples[0])}
    chip("读图与文件","paperclip"){m.pick()}
    chip("画一张图","photo"){m.switchTo(1)}
    chip("做视频","video"){m.switchTo(2)}
   }else{
    chip("试试示例","sparkles"){useExample(examples[m.mode])}
    chip("鹈鹕骑车测试","bicycle"){pelican()}
    chip("回看作品","square.grid.2x2"){m.refresh();library=true}
   }
  }.disabled(m.busy)
 }
 var dialog:some View{
  ScrollViewReader{proxy in
   ScrollView{
    LazyVStack(alignment:.leading,spacing:19){
     ForEach(m.history.indices,id:\.self){i in Message(turn:m.history[i],index:i)}
     if !m.pending.isEmpty{
      Message(turn:["role":"user","content":m.pending,"attachments":m.fileCaption])
      if !m.answer.isEmpty{Message(turn:["role":"assistant","content":m.answer],streaming:true)}
     }
     Color.clear.frame(height:1).id("end")
    }.padding(.vertical,12).padding(.horizontal,4)
   }.onScrollPhaseChange{_,phase,ctx in
    if phase == .interacting || phase == .decelerating{follow=false}
    if phase == .idle && ctx.geometry.contentSize.height-ctx.geometry.visibleRect.maxY<45{follow=true}
   }
   .onChange(of:m.answer.count){_,_ in if m.busy && follow{proxy.scrollTo("end",anchor:.bottom)}}
   .onChange(of:m.pending){_,new in if !new.isEmpty{follow=true};if follow{proxy.scrollTo("end",anchor:.bottom)}}
   .onChange(of:m.active){_,_ in follow=true;proxy.scrollTo("end",anchor:.bottom)}
   .onAppear{follow=true;proxy.scrollTo("end",anchor:.bottom)}
   .overlay(alignment:.bottom){
    if !follow{Button{follow=true;proxy.scrollTo("end",anchor:.bottom)}label:{Image(systemName:"arrow.down").frame(width:32,height:32).background(card,in:Circle()).shadow(radius:2)}.buttonStyle(.plain).help("回到最新消息")}
   }
  }
 }
 var status:some View{
  HStack(spacing:8){
   if m.busy{ProgressView().controlSize(.small)}
   Text(m.status).font(.callout).lineLimit(3).textSelection(.enabled).foregroundStyle(subdued)
   if m.busy{Text(m.started,style:.timer).font(.caption.monospacedDigit()).foregroundStyle(subdued).fixedSize()}
   else{Mini("xmark","收起提示"){m.status=""}.foregroundStyle(subdued)}
  }
 }
 var center:some View{
  VStack(spacing:16){
   if empty{
    Spacer()
    HStack(spacing:13){
     Avatar(size:51)
     Text(["今天想一起做什么？","想画一幅怎样的图？","想拍一段怎样的画面？"][m.mode]).font(.custom("Songti SC",size:35)).fontWeight(.medium)
    }.padding(.bottom,12)
   }else if m.mode==0{dialog}
   else if m.mode==1,let img=m.photo{Image(nsImage:img).resizable().scaledToFit().clipShape(RoundedRectangle(cornerRadius:14)).frame(maxWidth:.infinity,maxHeight:.infinity)}
   else if m.mode==2,let player=m.player{VideoPlayer(player:player).clipShape(RoundedRectangle(cornerRadius:14)).frame(maxHeight:.infinity)}
   if m.mode>0{settings}
   if m.busy || !m.status.isEmpty{status}
   editor
   if empty && m.prompts[m.mode].isEmpty{suggestions}
   else if empty{Color.clear.frame(height:33)}
   if empty{Spacer();Spacer().frame(height:33)}
  }.frame(maxWidth:735,maxHeight:.infinity).padding(.horizontal,28)
 }
 var shortcuts:some View{
  Group{
   Button("新对话"){m.openThread(nil)}.keyboardShortcut("n")
   Button("查找对话"){search()}.keyboardShortcut("f")
   Button("偏好设置"){prefs=true}.keyboardShortcut(",")
   Button("侧栏"){sidebar.toggle()}.keyboardShortcut("s",modifiers:[.command,.control])
   Button("添加文件"){if m.mode==0 && !m.busy{m.pick()}}.keyboardShortcut("o")
  }.frame(width:0,height:0).opacity(0).accessibilityHidden(true)
 }
 var body:some View{
  HStack(spacing:0){
   if sidebar{left;Divider()}
   VStack(spacing:0){
    top;center
    Text(m.mode==0 ? (enter ? "回车发送    ·    Shift + 回车换行":"⌘ + 回车发送")+"    ·    重要信息请核对" : "作品与生成参数自动保存在这台 Mac 上").font(.system(size:12)).foregroundStyle(subdued).padding(.vertical,14)
   }.frame(maxWidth:.infinity,maxHeight:.infinity).background(paper)
  }.foregroundStyle(ink).tint(sea).frame(minWidth:915,minHeight:668)
  .background{shortcuts}
  .sheet(isPresented:$prefs){Settings()}
  .sheet(isPresented:$library){libraryPanel}
  .sheet(item:$m.attachmentPreview){item in PreviewPanel(item:item,data:m.pasteData[item.file])}
  .sheet(item:$m.snippet){s in
   VStack(spacing:14){
    HStack{Text("代码阅读").font(.title3.bold());Spacer();Button("完成"){m.snippet=nil}.keyboardShortcut(.defaultAction)}
    CodePanel(language:s.language,code:s.text,full:true)
   }.padding(20).frame(minWidth:730,minHeight:510).background(paper)
  }
  .sheet(isPresented:Binding(get:{m.renameID != nil},set:{if !$0{m.renameID=nil}})){
   VStack(alignment:.leading,spacing:16){
    Text("重命名对话").font(.title3.bold());TextField("标题",text:$m.editingName)
    HStack{Spacer();Button("取消"){m.renameID=nil}.keyboardShortcut(.cancelAction);Button("保存"){m.commitRename()}.keyboardShortcut(.defaultAction)}
   }.padding(24).frame(width:420)
  }
  .environmentObject(m).preferredColorScheme(theme==0 ? nil:(theme==2 ? .dark:.light))
  .onChange(of:m.prompts){_,_ in m.scheduleSave()}
  .onReceive(NotificationCenter.default.publisher(for:NSApplication.willTerminateNotification)){_ in m.saveDraft();m.stop()}
 }
}
struct Credits:View {
 var body: some View {
  VStack(alignment:.leading,spacing:22){
   HStack(spacing:16) {
    Image(nsImage:NSApp.applicationIconImage).resizable().frame(width:82,height:82)
    VStack(alignment:.leading,spacing:6){
     Text("Nivra").font(.system(size:30,weight:.semibold))
     Text("WE YOUNG").font(.system(size:12,weight:.medium)).tracking(2.4).foregroundStyle(.secondary)
    }
    Spacer()
    Text("1.0").font(.body.monospaced()).foregroundStyle(.secondary)
   }
   Text("Nivra 是一款离线 AI 工作室，将编程、绘图和视频生成整合到一个 Mac 应用中。模型在本机运行，断网后也能继续创作。").lineSpacing(5)
   Divider()
   VStack(alignment:.leading,spacing:9) {
    Text("联合署名").font(.caption).foregroundStyle(.secondary)
    Text("杭州未泱纪元科技有限公司")
    Text("四川永霜学术网络科技有限公司")
    Text("宜宾永霜医学实验室有限公司")
   }
   Divider()
   VStack(alignment:.leading,spacing:7){
    Text("技术说明").font(.caption)
    Text("应用采用 AI 辅助开发，集成第三方模型 Qwen 3.5、DreamShaper 8、AnimateDiff Lightning 和 Real-ESRGAN。").lineSpacing(3)
   }.font(.callout).foregroundStyle(.secondary)
  }.textSelection(.enabled).padding(30).frame(width:486).fixedSize(horizontal:false,vertical:true)
 }
}
struct BrandMenu:Commands {
 @Environment(\.openWindow) private var openWindow
 var body: some Commands {
  CommandGroup(replacing:.appInfo){Button("关于Nivra"){openWindow(id:"brand")}}
 }
}
@main struct Flight:App{
 var body: some Scene{
  Window("Nivra",id:"studio"){Studio()}.defaultSize(width:1100,height:780).commands{BrandMenu()}
  Window("关于Nivra",id:"brand"){Credits()}.windowResizability(.contentSize).defaultLaunchBehavior(.suppressed)
 }
}
