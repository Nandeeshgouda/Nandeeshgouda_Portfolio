from pathlib import Path
import re
import zlib

pdf_path = Path('assets/Nandeeshgouda_Chavanagoudar_Resume.pdf')
if not pdf_path.exists():
    raise FileNotFoundError(pdf_path)

raw = pdf_path.read_bytes()
text = raw.decode('latin-1', errors='ignore')
obj_pattern = re.compile(r'(\d+)\s+(\d+)\s+obj(.*?)endobj', re.S)

segments = []
for match in obj_pattern.finditer(text):
    body = match.group(3)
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

    page_text = decompressed.decode('latin-1', errors='ignore')
    if 'Tj' not in page_text and 'TJ' not in page_text:
        continue

    for match_text in re.finditer(r'\(([^\\)]*)\)\s*Tj', page_text):
        segments.append(match_text.group(1))
    for match_text in re.finditer(r'\[([^\]]*)\]\s*TJ', page_text):
        array_text = match_text.group(1)
        for part in re.finditer(r'\(([^\\)]*)\)', array_text):
            segments.append(part.group(1))
    for match_text in re.finditer(r'<([0-9A-Fa-f\s]+)>\s*Tj', page_text):
        hex_data = re.sub(r'\s+', '', match_text.group(1))
        if len(hex_data) % 2 == 0:
            try:
                segments.append(bytes.fromhex(hex_data).decode('latin-1', errors='ignore'))
            except Exception:
                pass

cleaned = []
for part in segments:
    segment = part.replace('\r', ' ').replace('\n', ' ')
    segment = re.sub(r'\s+', ' ', segment).strip()
    if segment:
        cleaned.append(segment)

cleaned_text = ' '.join(cleaned)
cleaned_text = re.sub(r'\s+', ' ', cleaned_text)
cleaned_text = cleaned_text.strip()

output_path = Path('extracted_resume_text.txt')
output_path.write_text(cleaned_text, encoding='utf-8')
print(f'Extracted text written to {output_path}')
print(cleaned_text[:2400])
