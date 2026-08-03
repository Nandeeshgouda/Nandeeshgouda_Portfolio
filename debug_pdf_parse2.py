from pathlib import Path
import re
import zlib

pdf_path = Path('assets/Nandeeshgouda_Chavanagoudar_Resume.pdf')
raw = pdf_path.read_bytes()
text = raw.decode('latin-1', errors='ignore')
obj_pattern = re.compile(r'(\d+)\s+(\d+)\s+obj(.*?)endobj', re.S)
objects = [(int(m.group(1)), m.group(3)) for m in obj_pattern.finditer(text)]

for num, body in objects:
    if 'stream' not in body or 'Tj' not in body and 'TJ' not in body:
        continue
    sm = re.search(r'stream\r?\n(.*?)\r?\nendstream', body, re.S)
    if not sm:
        continue
    data = sm.group(1).encode('latin-1')
    try:
        d = zlib.decompress(data)
    except Exception as e:
        continue
    s = d.decode('latin-1', errors='ignore')
    print(f'--- object {num} --- len={len(s)} contains Tj={"Tj" in s} TJ={"TJ" in s}')
    segments = []
    for match in re.finditer(r'\(([^\\)]*)\)\s*Tj', s):
        segments.append(('Tj', match.group(1)))
    for match in re.finditer(r'\[([^\]]*)\]\s*TJ', s):
        arr = match.group(1)
        for sub in re.finditer(r'\(([^\\)]*)\)', arr):
            segments.append(('TJ', sub.group(1)))
    for typ, seg in segments:
        if seg.strip():
            print(typ, repr(seg))
    print('--- raw excerpt ---')
    print(s[:2000])
    print()