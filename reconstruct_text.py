from pathlib import Path
import re
import zlib

pdf_path = Path('assets/Nandeeshgouda_Chavanagoudar_Resume.pdf')
raw = pdf_path.read_bytes()
text = raw.decode('latin-1', errors='ignore')
obj_pattern = re.compile(r'(\d+)\s+(\d+)\s+obj(.*?)endobj', re.S)

for m in obj_pattern.finditer(text):
    obj_num = int(m.group(1))
    body = m.group(3)
    if obj_num != 56:
        continue
    stream_match = re.search(r'stream\r?\n(.*?)\r?\nendstream', body, re.S)
    if not stream_match:
        continue
    data = stream_match.group(1).encode('latin-1')
    try:
        d = zlib.decompress(data)
    except Exception as e:
        print('decompress failed', e)
        continue
    s = d.decode('latin-1', errors='ignore')
    # print raw if needed
    tokens = []
    # Handle TJ arrays and Tj strings in order
    pattern = re.compile(r'\[([^\]]*)\]\s*TJ|\(([^\\)]*)\)\s*Tj')
    pos = 0
    for match in pattern.finditer(s):
        if match.group(1) is not None:
            arr = match.group(1)
            segs = [sub.group(1) for sub in re.finditer(r'\(([^\\)]*)\)', arr)]
            tokens.append(('TJ', segs))
        else:
            tokens.append(('Tj', match.group(2)))
    # Also include some punctuation separators if present
    out = []
    for typ, seg in tokens:
        if typ == 'Tj':
            out.append(seg)
        else:
            out.extend(seg)
    text_out = ' '.join([t.replace('\n', ' ') for t in out])
    text_out = re.sub(r'\s+', ' ', text_out)
    print(text_out[:10000])
    break
