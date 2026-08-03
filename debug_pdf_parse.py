from pathlib import Path
import re
import zlib

pdf_path = Path('assets/Nandeeshgouda_Chavanagoudar_Resume.pdf')
raw = pdf_path.read_bytes()
text = raw.decode('latin-1', errors='ignore')

obj_pattern = re.compile(r'(\d+)\s+(\d+)\s+obj(.*?)endobj', re.S)
objects = [(int(m.group(1)), m.group(2)) for m in obj_pattern.finditer(text)]
print('Found objects:', len(objects))
for num, body in objects:
    if '/Contents' in body and 'stream' in body:
        print('---- Object', num, '----')
        m = re.search(r'stream\r?\n(.*?)\r?\nendstream', body, re.S)
        if not m:
            print('No stream match')
            continue
        data = m.group(1).encode('latin-1')
        try:
            d = zlib.decompress(data)
        except Exception as ex:
            print('Decompress failed:', ex)
            continue
        s = d.decode('latin-1', errors='ignore')
        print('decompressed len', len(s))
        print('contains Tj', 'Tj' in s, 'TJ' in s, 'Tf' in s)
        print('first 1000 chars:\n', s[:1000])
        print('--- Tj strings ---')
        print(re.findall(r'\(([^\)]*)\)\s*Tj', s)[:50])
        print('--- TJ segments ---')
        for mj in re.finditer(r'\[([^\]]*)\]\s*TJ', s):
            print(mj.group(1)[:200])
        print('--- hex strings ---')
        print(re.findall(r'<([0-9A-Fa-f ]+)>\s*Tj', s)[:50])

for match in re.finditer(r'/ToUnicode\s+(\d+)\s+0\s+R', text):
    print('ToUnicode ref object', match.group(1))
