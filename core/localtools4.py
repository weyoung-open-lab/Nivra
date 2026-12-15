"""Small deterministic tools. No eval, execution, plugin loading or I/O."""
import ast,decimal,json,re
from decimal import Decimal
def calculate(s):
 s=s.strip().translate(str.maketrans('（），×÷−＋－＊／','(),*/-+-*/')).rstrip('=？?').strip()
 if not re.fullmatch(r'[0-9+*/(). \t\-]{1,512}',s):raise ValueError('仅支持十进制数字、加减乘除和括号')
 expr=ast.parse(s,mode='eval').body
 if len(list(ast.walk(expr)))>200:raise ValueError('表达式过长')
 def visit(node):
  if isinstance(node,ast.Constant) and type(node.value) in (int,float):
   return Decimal(ast.get_source_segment(s,node))
  if isinstance(node,ast.UnaryOp):
   if isinstance(node.op,ast.USub):return -visit(node.operand)
   if isinstance(node.op,ast.UAdd):return +visit(node.operand)
  if isinstance(node,ast.BinOp):
   a,b=visit(node.left),visit(node.right)
   if isinstance(node.op,ast.Add):return a+b
   if isinstance(node.op,ast.Sub):return a-b
   if isinstance(node.op,ast.Mult):return a*b
   if isinstance(node.op,ast.Div):return a/b
  raise ValueError('仅支持四则运算')
 with decimal.localcontext() as ctx:
  ctx.prec=50
  ctx.clear_flags()
  value=+visit(expr)
  if abs(value.adjusted())>512:raise ValueError('数值超出显示范围')
  result=format(value,'f')
  if '.' in result:result=result.rstrip('0').rstrip('.')
  return ('≈ ' if ctx.flags[decimal.Inexact] else '')+result
def reject(value):raise ValueError('非法 JSON 数值 '+value)
def unique(pairs):
 d={}
 for k,v in pairs:
  if k in d:raise ValueError('JSON 中有重复字段 '+k[:42])
  d[k]=v
 return d
def dispatch(d):
 s=d['prompt'].strip()
 if d.get('files'):return
 m=re.fullmatch(r'/(calc|json|check)(?:\s+([\s\S]*))?',s)
 if m:cmd,src=m[1],(m[2] or '').strip()
 elif re.fullmatch(r'(?:(?:请)?计算[ ：:]*)?[\d（(＋+−\-][\d\s+*/.()×÷＋－＊／（）−\-]*[=？?]?',s) and re.search(r'[+/*×÷＋－＊／−\-]',s[1:]) and not re.fullmatch(r'\d{4}[-/]\d{1,2}[-/]\d{1,2}',s):
  cmd,src='calc',re.sub(r'^(?:请)?计算[ ：:]*','',s)
 else:return
 try:
  if not src:raise ValueError('请在命令后输入内容')
  if cmd=='calc':return calculate(src),'本机计算器 · 50 位有效数字'
  if cmd=='check':
   compile(src,'<input>','exec')
   return 'Python 语法检查通过。','本机语法检查 · 未执行代码'
  def number(x):return Decimal(x)
  obj=json.loads(src,parse_constant=reject,object_pairs_hook=unique,parse_float=number)
  # Preserve raw number lexemes and quoted strings. Validate first, then indent.
  parts=re.findall(r'"(?:\\.|[^"\\])*"|[{}\[\],:]|[^\s,{}\[\]:"]+',src)
  buf=[];depth=0
  for i,t in enumerate(parts):
   if t in ('{','['):
    buf.append(t);depth+=1
    if depth>80:raise ValueError('嵌套过深')
    if parts[i+1] not in ('}',']'):buf.append('\n'+'  '*depth)
   elif t in ('}',']'):
    depth-=1
    if parts[i-1] not in ('{','['):buf.append('\n'+'  '*depth)
    buf.append(t)
   elif t==',':buf.append(',\n'+'  '*depth)
   elif t==':':buf.append(': ')
   else:buf.append(t)
  pretty=''.join(buf)
  if len(pretty)>120000 or '```' in pretty:raise ValueError('超过格式化显示范围')
  if json.loads(pretty,parse_float=number)!=obj:raise ValueError('请核对输入')
  return '```json\n'+pretty+'\n```','本机 JSON 校验与排版'
 except (SyntaxError,ValueError,RecursionError,ArithmeticError) as e:
  if not m:return
  msg='除数不能为零' if isinstance(e,decimal.DivisionByZero) else str(e)[:160]
  return '无法完成检查。'+msg,'本机工具 · 未执行代码'
