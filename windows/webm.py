"""Small keyframe-only WebM writer. Pillow supplies the VP8 bitstream."""
import io, struct
from PIL import Image

def elem(code, data):
    if isinstance(data,int):
        data = data.to_bytes(max(1,(data.bit_length()+7)//8),'big')
    n = len(data)
    width = max(1, ((n+1).bit_length()+6)//7)
    return bytes.fromhex(code) + ((1<<(7*width))|n).to_bytes(width,'big') + data

def frames(path,w,h,fps):
    header = elem('1A45DFA3',elem('4286',1)+elem('42F7',1)+elem('42F2',4)+elem('42F3',8)
                  +elem('4282',b'webm')+elem('4287',2)+elem('4285',2))
    dimensions = elem('E0',elem('B0',w)+elem('BA',h))
    track = elem('AE',elem('D7',1)+elem('73C5',1)+elem('83',1)+elem('86',b'V_VP8')
                 +elem('23E383',round(1e9/fps))+dimensions)
    blocks = []
    try:
        while True:
            pixels = yield
            buf = io.BytesIO()
            Image.frombytes('RGB',(w,h),pixels).save(buf,'WEBP',quality=81,method=2)
            packet = buf.getvalue()
            if packet[12:16] != b'VP8 ': raise RuntimeError('VP8 编码失败')
            size = int.from_bytes(packet[16:20],'little')
            block = struct.pack('>BhB',129,round(len(blocks)*1000/fps),128)+packet[20:20+size]
            blocks.append(elem('A3',block))
    except GeneratorExit:
        info = elem('1549A966',elem('2AD7B1',1000000)+elem('4D80',b'Nivra')+elem('5741',b'Nivra')
                    +elem('4489',struct.pack('>d',len(blocks)*1000/fps)))
        cluster = elem('1F43B675',elem('E7',0)+b''.join(blocks))
        path.write_bytes(header+elem('18538067',info+elem('1654AE6B',track)+cluster))
