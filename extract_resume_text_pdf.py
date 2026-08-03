from pathlib import Path
import re
import zlib

pdf_path = Path('assets/Nandeeshgouda_Chavanagoudar_Resume.pdf')
raw = pdf_path.read_bytes()
text = raw.decode('latin-1', errors='ignore')

obj_pattern = re.compile(r'(\d+)\s+(\d+)\s+obj(.*?)endobj', re.S)
objects = [(int(m.group(1)), m.group(3)) for m in obj_pattern.finditer(text)]

print('Found objects:', len(objects))

extracted = []
for obj_num, obj_body in objects:
    if 'stream' not in obj_body:
        continue
    sm = re.search(r'stream\r?\n(.*?)\r?\nendstream', obj_body, re.S)
    if not sm:
        continue
    data = sm.group(1).encode('latin-1')
    try:
        d = zlib.decompress(data)
    except Exception:
        continue
    s = d.decode('latin-1', errors='ignore')
    if 'Tj' not in s and 'TJ' not in s:
        continue

    # extract text from (..) Tj
    for match in re.finditer(r'\(([^\\)]*)\)\s*Tj', s):
        extracted.append(match.group(1))

    # extract text from [ ... ] TJ
    for match in re.finditer(r'\[((?:[^\]]|\][^\]])*)\]\s*TJ', s):
        segment = match.group(1)
        for sub in re.finditer(r'\(([^\\)]*)\)', segment):
            extracted.append(sub.group(1))

    # extract hex strings from <...> Tj
    for match in re.finditer(r'<([0-9A-Fa-f\s]*)>\s*Tj', s):
        hex_data = match.group(1).replace(' ', '')
        if len(hex_data) % 2 == 0:
            try:
                extracted.append(bytes.fromhex(hex_data).decode('latin-1', errors='ignore'))
            except Exception:
                pass

    # also capture path-like text from strings with explicit escapes
    for match in re.finditer(r'\(([^)]*)\)', s):
        extracted.append(match.group(1))

print('Total raw text segments:', len(extracted))

# normalize and filter
cleaned = []
for seg in extracted:
    seg = seg.replace('\\n', ' ').replace('\\r', ' ')
    seg = seg.replace('\\(', '(').replace('\\)', ')')
    seg = re.sub(r'\s+', ' ', seg).strip()
    if seg and len(seg) > 0:
        cleaned.append(seg)

# dedupe while preserving order
seen = set()
unique = []
for seg in cleaned:
    if seg not in seen:
        seen.add(seg)
        unique.append(seg)

print('\n=== Extracted unique text segments ===')
for seg in unique[:200]:
    print(seg)

# raw keyword search
keywords = ['mailto:', 'https://', 'Nandeesh', 'Chavanagoudar', 'LinkedIn', 'gmail.com', 'Experience', 'Education', 'Skills', 'Projects', 'React', 'Python']
print('\n=== Raw PDF keywords ===')
for kw in keywords:
    for m in re.finditer(re.escape(kw), text, re.IGNORECASE):
        snippet = text[max(0, m.start()-80):min(len(text), m.end()+80)]
        print(f'{kw}:', snippet.replace('\n', ' '))
        break
