import re,math,io,xml.etree.ElementTree as ET
import resvg_py
from PIL import Image
def draw(prompt,video,path,ask,chat,say,seconds=4,writer_factory=None):
 say(status='正在本机设计矢量图层…')
 system="""You are a professional vector illustrator. Output only one valid SVG with viewBox="0 0 640 640". Create a beautiful, legible flat illustration based on user description with a full background rectangle, a coherent color palette, layered detail, highlights and shadows. Keep the main subject centered, large and recognizable. Only use svg, g, rect, path, circle, ellipse, polygon, polyline, line, defs, linearGradient, stop. No scripts, external references, CSS, text or animation tags. Use direct fill and stroke attributes. Use only 10 to 15 shapes, short integer coordinates, concise data. End with </svg> within 900 tokens. Avoid patterns and repeated details."""
 if video:system+=' Wrap the entire moving subject inside one <g id="move"> group, and include secondary moving objects like clouds in <g id="drift">. Keep background separate. These groups are animated by the renderer.'
 raw=ask(chat(system,prompt),1500)
 raw=re.sub(r"<!--.*?(?:-->|$)","",raw,flags=re.S)
 if '<svg' in raw and '</svg>' not in raw:
  raw=raw[:raw.rfind('>')+1]
  tags=[]
  for tag in re.findall(r'<[^>]+>',raw[raw.index('<svg'):]):
   if tag.startswith('</') and tags:tags.pop()
   elif not tag.endswith('/>'):tags.append(tag[1:-1].split()[0])
  raw+=''.join('</'+x+'>' for x in reversed(tags))
 svg=raw[raw.find('<svg'):raw.rfind('</svg>')+6]
 if not svg or '<!' in svg:raise ValueError('未能生成完整图形，请简化描述后重试')
 tree=ET.fromstring(svg)
 for node in tree.iter():
  node.tag=node.tag.split('}')[-1]
  if node.tag not in 'svg g rect path circle ellipse polygon polyline line defs linearGradient radialGradient stop'.split():raise ValueError('图层格式不兼容，请重试')
  for item in node.attrib.pop("style","").split(";"):
   if ":" in item:
    k,v=item.split(":",1);node.set(k.strip(),v.strip())
  for key,val in list(node.attrib.items()):
   if key not in 'id x y width height viewBox rx ry cx cy r d points x1 x2 y1 y2 transform opacity fill stroke stroke-width stroke-linecap stroke-linejoin fill-opacity stroke-opacity fill-rule offset stop-color stop-opacity gradientUnits gradientTransform'.split() or ('url' in val.lower() and not re.fullmatch(r'url\(#[\w-]+\)',val)):del node.attrib[key]
 if len(list(tree.iter()))<4:raise ValueError('图层不足，请简化描述重试')
 tree.set('xmlns','http://www.w3.org/2000/svg')
 tree.set('width','640');tree.set('height','640')
 ET.ElementTree(tree).write(path.with_suffix('.svg'),encoding='utf-8')
 def render(size):
  return resvg_py.svg_to_bytes(svg_string=ET.tostring(tree,encoding='unicode'),width=size,height=size,background='white',skip_system_fonts=True)
 if not video:path.write_bytes(render(1280));return '矢量插画'
 layers=[n for n in tree.iter() if n.get('id') in ('move','drift')]
 if not layers:layers=[n for n in list(tree) if n.tag not in ['defs','rect']][-5:]
 if not layers:raise ValueError('没有可动画的图层，请指定运动主体')
 old=[n.get('transform','') for n in layers]
 if writer_factory:
  writer=writer_factory(path,640,640,24)
 else:
  import imageio_ffmpeg as ff
  writer=ff.write_frames(str(path),(640,640),fps=24,codec='libx264',pix_fmt_out='yuv420p')
 writer.send(None)
 try:
  for i in range(seconds*24):
   t=2*math.pi*i/(seconds*24)
   if i%24==0:say(status=f'正在渲染图层动画 · {i//24+1} / {seconds}')
   for n,orig in zip(layers,old):
    x,y=(36*math.sin(t),0) if n.get('id')=='drift' else (18*math.sin(t),10*math.sin(2*t))
    n.set('transform',f'translate({x} {y}) '+orig)
   writer.send(Image.open(io.BytesIO(render(640))).convert('RGB').tobytes())
 finally:writer.close()
 return '矢量图层动画'
