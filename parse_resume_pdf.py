from pathlib import Path
import re
import zlib

pdf_path = Path('assets/Nandeeshgouda_Chavanagoudar_Resume.pdf')
raw = pdf_path.read_bytes()
text = raw.decode('latin-1', errors='ignore')

obj_pattern = re.compile(r'(\d+)\s+(\d+)\s+obj(.*?)endobj', re.S)

outputs = []
for m in obj_pattern.finditer(text):
    obj_num = int(m.group(1))
    body = m.group(3)
    if 'stream' not in body:
        continue
    stream_match = re.search(r'stream\r?\n(.*?)\r?\nendstream', body, re.S)
    if not stream_match:
        continue
    data = stream_match.group(1).encode('latin-1')
    try:
        decompressed = zlib.decompress(data)
    except Exception:
        continue
    s = decompressed.decode('latin-1', errors='ignore')
    if 'Tj' not in s and 'TJ' not in s:
        continue
    parts = []
    # Track text blocks; add newline after ET tokens
    tokens = re.split(r'(ET|BT)', s)
    for token in tokens:
        if token == 'ET':
            parts.append('\n')
            continue
        if token == 'BT':
            continue
        for match in re.finditer(r'\(([^\\)]*)\)', token):
            parts.append(match.group(1))
        for match in re.finditer(r'<([0-9A-Fa-f\s]+)>\s*Tj', token):
            hex_data = re.sub(r'\s+', '', match.group(1))
            if len(hex_data) % 2 == 0:
                try:
                    parts.append(bytes.fromhex(hex_data).decode('latin-1', errors='ignore'))
                except Exception:
                    pass
        for match in re.finditer(r'\[([^\]]*)\]\s*TJ', token):
            arr = match.group(1)
            for sub in re.finditer(r'\(([^\\)]*)\)', arr):
                parts.append(sub.group(1))
    if parts:
        outputs.append((obj_num, ''.join(parts)))

for obj_num, text_out in outputs:
    print(f'--- OBJECT {obj_num} ---')
    print(text_out)
    print('---')
