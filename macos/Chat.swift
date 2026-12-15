import SwiftUI
import AppKit
func adaptive(_ a:UInt32,_ b:UInt32)->Color{
 Color(nsColor:NSColor(name:nil,dynamicProvider:{ theme in
  let c=theme.bestMatch(from:[.aqua,.darkAqua]) == .darkAqua ? b:a
  return NSColor(srgbRed:CGFloat(c>>16)/255,green:CGFloat((c>>8)&255)/255,blue:CGFloat(c&255)/255,alpha:1)
 }))
}
let sea=adaptive(0x10655E,0x83D1BE)
let paper=adaptive(0xFAF9F5,0x222321)
let rail=adaptive(0xF1F0EA,0x1C1D1B)
let card=adaptive(0xFFFFFF,0x30312F)
let ink=adaptive(0x292925,0xEBE9E1)
let subdued=adaptive(0x706F68,0xADADA6)
let mist=ink.opacity(0.10)
let buttonGreen=adaptive(0x10655E,0x297669)
struct Avatar:View {
 var size:CGFloat
 var body:some View{Image(nsImage:NSApp.applicationIconImage).resizable().frame(width:size,height:size)}
}
struct Mini:View {
 let icon:String;let title:String;var action:()->Void
 @State private var over=false
 init(_ icon:String,_ title:String,_ action:@escaping ()->Void){self.icon=icon;self.title=title;self.action=action}
 var body:some View{
  Button(action:action){Image(systemName:icon).font(.system(size:13,weight:.medium)).frame(width:27,height:27).background(over ? mist:Color.clear,in:RoundedRectangle(cornerRadius:7)).contentShape(Rectangle())}.buttonStyle(.plain).onHover{over=$0}.help(title).accessibilityLabel(title)
 }
}
struct CopyBtn:View{
 let value:String
 @State private var copied=false
 var body:some View{
  Mini(copied ? "checkmark":"doc.on.doc",copied ? "已复制":"复制"){
   copyText(value);copied=true;DispatchQueue.main.asyncAfter(deadline:.now()+1.4){copied=false}
  }.foregroundStyle(copied ? sea:subdued)
 }
}
final class EntryView:NSTextView{
 var onSend:()->Void={}
 var onFile:([URL])->Void={_ in}
 var onImage:((Data,String)->Void)?
 func handleFiles(_ board:NSPasteboard)->Bool{
  guard onImage != nil else{return false}
  if board.types?.contains(.fileURL)==true,let files=board.readObjects(forClasses:[NSURL.self],options:[.urlReadingFileURLsOnly:true]) as? [URL],!files.isEmpty{
   onFile(files);return true
  }
  if let d=board.data(forType:.png){onImage?(d,"png");return true}
  if let d=board.data(forType:.tiff){onImage?(d,"tiff");return true}
  return false
 }
 var returnSends=true
 override func keyDown(with event:NSEvent) {
  let mods=event.modifierFlags.intersection([.command,.shift,.option,.control])
  if (event.keyCode==36 || event.keyCode==76),!hasMarkedText(){
   if mods.contains(.command) || (returnSends && mods.isEmpty){onSend();return}
   if mods.contains(.shift) || mods.contains(.option){insertNewline(nil);return}
  }
  super.keyDown(with:event)
 }
 override func performKeyEquivalent(with event:NSEvent)->Bool{
  if event.modifierFlags.intersection([.command,.shift,.option,.control]) == .command,
     event.charactersIgnoringModifiers?.lowercased()=="v",window?.firstResponder === self,isEditable,handleFiles(.general){return true}
  return super.performKeyEquivalent(with:event)
 }
 override func paste(_ sender: Any?){if !handleFiles(.general){pasteAsPlainText(sender)}}
 override func draggingEntered(_ sender:NSDraggingInfo)->NSDragOperation{
  if onImage != nil, sender.draggingPasteboard.availableType(from:[.fileURL,.png,.tiff]) != nil{return .copy}
  return super.draggingEntered(sender)
 }
 override func draggingUpdated(_ sender:NSDraggingInfo)->NSDragOperation{
  if onImage != nil, sender.draggingPasteboard.availableType(from:[.fileURL,.png,.tiff]) != nil{return .copy}
  return super.draggingUpdated(sender)
 }
 override func performDragOperation(_ sender:NSDraggingInfo)->Bool{
  if handleFiles(sender.draggingPasteboard){return true}
  return super.performDragOperation(sender)
 }
}
struct InputBox:NSViewRepresentable{
 @Binding var text:String
 @Binding var height:CGFloat
 let disabled:Bool;let focus:Int;let enter:Bool;let send:()->Void;let add:([URL])->Void;let pasteImage:((Data,String)->Void)?
 class Coordinator:NSObject,NSTextViewDelegate {
  var owner:InputBox;var last = -1
  init(_ owner:InputBox){self.owner=owner}
  func textDidChange(_ notification:Notification){
   guard let t=notification.object as? NSTextView else{return}
   if !t.hasMarkedText(){owner.text=t.string}
   measure(t)
  }
  func measure(_ t:NSTextView){
   guard let layout=t.layoutManager,let container=t.textContainer else{return}
   layout.ensureLayout(for:container)
   let h=min(148,max(28,ceil(layout.usedRect(for:container).height)+9))
   if abs(h-owner.height)>1{DispatchQueue.main.async{[weak self] in self?.owner.height=h}}
  }
 }
 func makeCoordinator()->Coordinator{Coordinator(self)}
 func makeNSView(context:Context)->NSScrollView{
  let scroll=NSScrollView()
  scroll.drawsBackground=false;scroll.hasVerticalScroller=true;scroll.autohidesScrollers=true
  let t=EntryView(frame:NSRect(x:0,y:0,width:300,height:30))
  t.font=NSFont.systemFont(ofSize:16);t.isRichText=false;t.allowsUndo=true
  t.isAutomaticQuoteSubstitutionEnabled=false;t.isAutomaticDashSubstitutionEnabled=false;t.isAutomaticTextReplacementEnabled=false
  t.isAutomaticSpellingCorrectionEnabled=false;t.isContinuousSpellCheckingEnabled=false;t.isAutomaticLinkDetectionEnabled=false
  t.textColor = .labelColor;t.insertionPointColor = .labelColor;t.drawsBackground=false
  t.textContainerInset=NSSize(width:0,height:3)
  t.isVerticallyResizable=true;t.isHorizontallyResizable=false
  t.textContainer?.widthTracksTextView=true;t.autoresizingMask=[.width]
  t.textContainer?.containerSize=NSSize(width:300,height:CGFloat.greatestFiniteMagnitude)
  t.maxSize=NSSize(width:CGFloat.greatestFiniteMagnitude,height:CGFloat.greatestFiniteMagnitude)
  t.delegate=context.coordinator;t.registerForDraggedTypes([.fileURL,.string,.png,.tiff])
  scroll.documentView=t
  return scroll
 }
 func updateNSView(_ scroll:NSScrollView,context:Context){
  guard let t=scroll.documentView as? EntryView else{return}
  let c=context.coordinator;c.owner=self;t.onSend=send;t.onFile=add;t.onImage=pasteImage;t.returnSends=enter
  t.isEditable = !disabled
  if !t.hasMarkedText() && t.string != text{
   t.string=text;t.undoManager?.removeAllActions(withTarget:t)
   t.setSelectedRange(NSRange(location:t.string.utf16.count,length:0));t.scrollRangeToVisible(t.selectedRange())
  }
  c.measure(t)
  if c.last != focus && !disabled{
   c.last=focus;DispatchQueue.main.async{t.window?.makeFirstResponder(t)}
  }
 }
}
func inlineText(_ s:String)->AttributedString{
 var t=(try? AttributedString(markdown:s,options:.init(interpretedSyntax:.inlineOnlyPreservingWhitespace))) ?? AttributedString(s)
 // Keep offline answers inert, including generated URLs.
 for run in t.runs where run.link != nil{t[run.range].link=nil}
 return t
}
enum Paragraph {case plain(String),heading(String,Int),quote(String),bullet(String),rule,table([[String]])}
func parseText(_ value:String)->[Paragraph]{
 let lines=value.components(separatedBy:"\n").map{$0.trimmingCharacters(in:.whitespaces)}
 var blocks=[Paragraph](),body=[String]()
 func flush(){if !body.isEmpty{blocks.append(.plain(body.joined(separator:"\n")));body=[]}}
 var i=0
 func cells(_ line:String)->[String]{line.trimmingCharacters(in:CharacterSet(charactersIn:"|")).components(separatedBy:"|").map{$0.trimmingCharacters(in:.whitespaces)}}
 while i<lines.count{
  let line=lines[i];i+=1
  let h=line.prefix(while:{$0=="#"}).count
  if line.isEmpty{flush()}
  else if h>0 && h<7 && line.dropFirst(h).first==" "{flush();blocks.append(.heading(String(line.dropFirst(h+1)),h))}
  else if line=="---" || line=="***"{flush();blocks.append(.rule)}
  else if line.hasPrefix("> "){flush();blocks.append(.quote(String(line.dropFirst(2))))}
  else if line.hasPrefix("- ") || line.hasPrefix("* "){flush();blocks.append(.bullet(String(line.dropFirst(2))))}
  else if line.contains("|") && i<lines.count && lines[i].contains("|") && lines[i].contains("---") && lines[i].allSatisfy({"| :-".contains($0)}){
   flush();var rows=[cells(line)];i+=1
   while i<lines.count && lines[i].contains("|"){rows.append(cells(lines[i]));i+=1}
   blocks.append(.table(rows))
  }else{body.append(line)}
 }
 flush();return blocks
}
struct RichText:View {
 let raw:String;let size:CGFloat
 var body:some View{
  let parts=parseText(raw)
  VStack(alignment:.leading,spacing:9){
   ForEach(parts.indices,id:\.self){i in
    switch parts[i]{
    case .plain(let text):Text(inlineText(text))
    case .heading(let text,let level):Text(inlineText(text)).font(.system(size:size+(level==1 ? 6:level==2 ? 3:1),weight:.semibold)).padding(.top,i==0 ? 0:7)
    case .quote(let text):HStack(spacing:12){RoundedRectangle(cornerRadius:2).fill(sea.opacity(0.5)).frame(width:3);Text(inlineText(text)).foregroundStyle(subdued)}.fixedSize(horizontal:false,vertical:true)
    case .rule:Divider().padding(.vertical,4)
    case .bullet(let text):HStack(alignment:.firstTextBaseline,spacing:10){Text("•").foregroundStyle(sea);Text(inlineText(text))}.padding(.leading,4)
    case .table(let rows):
     ScrollView(.horizontal){
      Grid(alignment:.leading,horizontalSpacing:22,verticalSpacing:9){
       ForEach(rows.indices,id:\.self){j in
        GridRow{ForEach(rows[j].indices,id:\.self){k in Text(inlineText(rows[j][k])).fontWeight(j==0 ? .semibold:.regular).frame(maxWidth:270,alignment:.leading).fixedSize(horizontal:false,vertical:true)}}
        if j==0{Divider().gridCellUnsizedAxes(.horizontal)}
       }
      }.padding(14).background(rail,in:RoundedRectangle(cornerRadius:10))
     }
    }
   }
  }.font(.system(size:size)).lineSpacing(5).textSelection(.enabled).frame(maxWidth:.infinity,alignment:.leading)
 }
}
let syntaxPattern=try! NSRegularExpression(pattern:#"(?m)("(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])*')|(//[^\n]*|#[^\n]*)|\b(func|return|var|let|def|from|import|if|else|elif|for|in|is|of|as|async|await|struct|try|throw|throws|except|raise|class|static|case|break|continue|while|switch|with|public|private|const|function|new|true|false|True|False|None|null|print|self|this|fn|type|enum|package|interface|export|yield|and|or|not)\b|\b(\d+(?:\.\d+)?)\b"#)
func highlighted(_ s:String)->AttributedString{
 var a=AttributedString(s)
 guard s.utf8.count<36000 else{return a}
 for m in syntaxPattern.matches(in:s,range:NSRange(s.startIndex...,in:s)){
  guard let r=Range(m.range,in:s),let range=Range(r,in:a) else{continue}
  let color:Color
  if m.range(at:1).location != NSNotFound{color=sea}
  else if m.range(at:2).location != NSNotFound{color=subdued}
  else if m.range(at:3).location != NSNotFound{color=adaptive(0x8B3E79,0xECAAE0)}
  else{color=adaptive(0x975017,0xF4B684)}
  a[range].foregroundColor=color
 }
 return a
}
struct CodePanel:View{
 let language:String;let code:String;var full=false;var streaming=false
 @EnvironmentObject var m:StateModel
 @State private var expand=false
 var body:some View{
  let lines=code.components(separatedBy:"\n")
  let short = !full && !streaming && !expand && lines.count>30
  let body=short ? lines.prefix(24).joined(separator:"\n"):code
  VStack(alignment:.leading,spacing:0){
   HStack(spacing:5){
    Text(language.isEmpty ? "CODE":language.uppercased()).font(.system(size:11,weight:.semibold,design:.monospaced)).tracking(0.8)
    Text("·  \(lines.count) 行").font(.caption)
    Spacer()
    if !full{Mini("arrow.up.left.and.arrow.down.right","展开代码"){m.snippet=Snippet(language:language,text:code)}}
    Mini("square.and.arrow.down","另存代码"){saveCode(language,code)}
    CopyBtn(value:code)
   }.padding(.horizontal,13).padding(.vertical,7).background(mist.opacity(0.38)).foregroundStyle(subdued)
   Divider()
   ScrollView(full ? [.horizontal,.vertical]:.horizontal){
    HStack(alignment:.top,spacing:14){
     if full{Text((1...max(1,lines.count)).map{String($0)}.joined(separator:"\n")).multilineTextAlignment(.trailing).foregroundStyle(subdued)}
     Text(streaming ? AttributedString(body):highlighted(body)).textSelection(.enabled)
    }.font(.system(size:full ? 14:13,design:.monospaced)).lineSpacing(4).fixedSize().padding(15)
   }.frame(maxWidth:.infinity,alignment:.leading)
   if short{Button("显示全部 \(lines.count) 行"){expand=true}.buttonStyle(.plain).foregroundStyle(sea).padding(.horizontal,15).padding(.bottom,12)}
  }.background(card,in:RoundedRectangle(cornerRadius:13)).clipShape(RoundedRectangle(cornerRadius:13)).overlay(RoundedRectangle(cornerRadius:13).stroke(mist))
 }
}
struct Message:View{
 let turn:[String:String];var index:Int?=nil;var streaming=false
 @EnvironmentObject var m:StateModel
 @AppStorage("readerSize") var size=16.0
 var body:some View{
  let content=turn["content"] ?? ""
  if turn["role"]=="user"{
   HStack{Spacer(minLength:54)
    VStack(alignment:.trailing,spacing:4){
     if let files=turn["attachments"],!files.isEmpty{Label(files,systemImage:"paperclip").lineLimit(1).font(.caption).foregroundStyle(subdued)}
     Text(verbatim:content).font(.system(size:size-1)).lineSpacing(5).textSelection(.enabled).padding(.horizontal,17).padding(.vertical,12).background(rail,in:RoundedRectangle(cornerRadius:18))
     if let i=index{
      HStack(spacing:3){Mini("pencil","编辑并新建分支"){m.branch(i,send:false)}.disabled(m.busy);CopyBtn(value:content)}.foregroundStyle(subdued)
     }
    }
   }
  }else{
   VStack(alignment:.leading,spacing:12){
    let chunks=content.components(separatedBy:"```")
    ForEach(chunks.indices,id:\.self){i in
     if i%2==1{
      let lines=chunks[i].components(separatedBy:"\n")
      let code=lines.dropFirst().joined(separator:"\n")
      CodePanel(language:String((lines.first ?? "").prefix(26)).lowercased(),code:code.hasSuffix("\n") ? String(code.dropLast()):code,streaming:streaming && i==chunks.count-1)
     }else{
      let t=chunks[i].trimmingCharacters(in:.whitespacesAndNewlines)
      if !t.isEmpty{RichText(raw:t,size:size)}
     }
    }
    if let i=index{
     HStack(spacing:4){
      Avatar(size:23)
      CopyBtn(value:content)
      if i>0{Mini("arrow.clockwise","从此处重新生成，保留原对话"){m.branch(i-1,send:true)}.disabled(m.busy)}
      if i==m.history.count-1 && (turn["info"] ?? "").contains("输出未完"){
       Button("继续"){m.prompts[0]="请从上次中断处继续，无需重复已有内容。";m.start()}.disabled(m.busy || !m.prompts[0].isEmpty)
      }
      Spacer()
      Text(turn["info"] ?? "").font(.system(size:11)).lineLimit(3).help(turn["info"] ?? "").textSelection(.enabled)
     }.foregroundStyle(subdued)
    }
   }.frame(maxWidth:.infinity,alignment:.leading)
  }
 }
}
