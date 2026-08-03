from pathlib import Path
import re
import zlib

pdf_path = Path('assets/Nandeeshgouda_Chavanagoudar_Resume.pdf')
raw = pdf_path.read_bytes()
text = raw.decode('latin-1', errors='ignore')

print('PDF size:', len(raw))
print('Head:', text[:100])

# Search raw for keywords and surrounding text
keywords = ['Nandeesh', 'Chavanagoudar', 'Resume', 'Education', 'Experience', 'Skills', 'Python', 'JavaScript', 'React', 'email', '@']
for kw in keywords:
    for m in re.finditer(re.escape(kw), text, re.IGNORECASE):
        start = max(0, m.start() - 80)
        end = min(len(text), m.end() + 80)
        print('\n=== RAW keyword', kw, '===')
        snippet = text[start:end]
        print(snippet.replace('\n', ' '))
        break

# Decompress all streams and search for text operators and keywords
obj_pattern = re.compile(r'(\d+)\s+(\d+)\s+obj(.*?)endobj', re.S)
obj_count = 0
stream_objs = 0
for m in obj_pattern.finditer(text):
    obj_count += 1
    obj_num = m.group(1)
    obj_body = m.group(3)
    if 'stream' not in obj_body:
        continue
    stream_objs += 1
    sm = re.search(r'stream\r?\n(.*?)\r?\nendstream', obj_body, re.S)
    if not sm:
        continue
    data = sm.group(1).encode('latin-1')
    try:
        decompressed = zlib.decompress(data)
    except Exception as e:
        continue
    try:
        s = decompressed.decode('latin-1', errors='ignore')
    except Exception:
        s = str(decompressed)

    if 'Tj' in s or 'TJ' in s or 'ToUnicode' in obj_body or any(kw.lower() in s.lower() for kw in keywords):
        print(f'\n--- Stream object {obj_num} ---')
        print('contains Tj:', 'Tj' in s, 'TJ' in s, 'obj contains ToUnicode:', 'ToUnicode' in obj_body)
        print('decompressed length', len(s))
        for kw in keywords:
            if re.search(re.escape(kw), s, re.IGNORECASE):
                print('found keyword', kw)
        print('first 600 chars:')
        print(s[:600])
        print('--- end ---')

print('\nTotal objects', obj_count, 'stream objects', stream_objs)
