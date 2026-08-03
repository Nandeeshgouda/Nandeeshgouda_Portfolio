from pathlib import Path
import re
import zlib

pdf_path = Path('assets/Nandeeshgouda_Chavanagoudar_Resume.pdf')
raw = pdf_path.read_bytes()
text = raw.decode('latin-1', errors='ignore')
obj_pattern = re.compile(r'(\d+)\s+(\d+)\s+obj(.*?)endobj', re.S)
objects = [(int(m.group(1)), m.group(3)) for m in obj_pattern.finditer(text)]

for obj_num, body in objects:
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
    if 'Tj' not in s and 'TJ' not in s and 'Tf' not in s:
        continue
    print(f'--- OBJ {obj_num} ---')
    # Print visible text segments from arrays and Tj
    for match in re.finditer(r'\(([^\\)]*)\)\s*Tj', s):
        print('Tj:', match.group(1))
    for match in re.finditer(r'\[([^\]]*)\]\s*TJ', s):
        arr = match.group(1)
        segs = [sub.group(1) for sub in re.finditer(r'\(([^\\)]*)\)', arr)]
        print('TJ:', segs)
    for match in re.finditer(r'<([0-9A-Fa-f\s]+)>\s*Tj', s):
        hex_data = re.sub(r'\s+', '', match.group(1))
        if len(hex_data) %2 == 0:
            try:
                decoded = bytes.fromhex(hex_data).decode('latin-1', errors='ignore')
                print('HEX:', decoded)
            except Exception:
                pass
    # Also list any raw strings within parentheses maybe visible text
    if obj_num == 56:
        print('-- raw parenthesized strings --')
        for match in re.finditer(r'\(([^\\)]*)\)', s):
            print(repr(match.group(1)))
    print()