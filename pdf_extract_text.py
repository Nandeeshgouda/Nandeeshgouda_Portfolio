from pathlib import Path
import re
import zlib

pdf_path = Path(r'C:/Users/Chetana/OneDrive/Desktop/WebDevN/Portfolio/assets/Nandeeshgouda_Chavanagoudar_Resume.pdf')
raw = pdf_path.read_bytes()

# Normalize line endings for easier regex.
raw_text = raw.decode('latin-1', errors='ignore')

# Find objects.
obj_pattern = re.compile(r'(\d+)\s+(\d+)\s+obj(.*?)endobj', re.S)
objects = {int(num): body for num, gen, body in obj_pattern.findall(raw_text)}
print(f'Found {len(objects)} objects')

# Find ToUnicode mappings.
font_to_tounicode = {}
for obj_num, obj_body in objects.items():
    if '/Font' in obj_body and '/ToUnicode' in obj_body:
        m = re.search(r'/ToUnicode\s+(\d+)\s+0\s+R', obj_body)
        name_match = re.search(r'/Name\s+/(\S+)', obj_body)
        if m and name_match:
            font_to_tounicode[name_match.group(1)] = int(m.group(1))
            print(f'Font {name_match.group(1)} -> ToUnicode {m.group(1)}')

# Parse ToUnicode CMaps from referenced objects.
ctmps = {}
for font_name, tounicode_obj in font_to_tounicode.items():
    body = objects.get(tounicode_obj, '')
    stream_match = re.search(r'stream\r?\n(.*)\r?\nendstream', body, re.S)
    if not stream_match:
        continue
    stream = stream_match.group(1).encode('latin-1')
    try:
        data = zlib.decompress(stream)
    except Exception:
        data = stream
    data = data.decode('latin-1', errors='ignore')
    cmap = {}
    # simple bfchar maps
    for m in re.finditer(r'beginbfchar\s*(.*?)endbfchar', data, re.S):
        for line in m.group(1).splitlines():
            parts = line.strip().split()
            if len(parts) == 2:
                src = parts[0].strip('<>')
                dst = parts[1].strip('<>')
                try:
                    src_bytes = bytes.fromhex(src)
                    dst_bytes = bytes.fromhex(dst)
                    cmap[src_bytes] = dst_bytes.decode('utf-16-be', errors='ignore')
                except Exception:
                    pass
    # simple bfrange maps
    for m in re.finditer(r'beginbfrange\s*(.*?)endbfrange', data, re.S):
        for line in m.group(1).splitlines():
            parts = line.strip().split()
            if len(parts) == 3:
                src_start = parts[0].strip('<>')
                src_end = parts[1].strip('<>')
                dst = parts[2].strip('<>')
                try:
                    src_start_b = int(src_start, 16)
                    src_end_b = int(src_end, 16)
                    if dst.startswith('<') and dst.endswith('>'):
                        dst_b = bytes.fromhex(dst)
                        for code in range(src_start_b, src_end_b + 1):
                            cmap[bytes([code])] = dst_b.decode('utf-16-be', errors='ignore')
                except Exception:
                    pass
    ctmps[font_name] = cmap
    print(f'Loaded cmap for {font_name}, entries={len(cmap)}')

# Extract content streams from page objects.
text_output = []
for obj_num, body in objects.items():
    if '/Contents' in body and 'stream' in body:
        stream_match = re.search(r'stream\r?\n(.*)\r?\nendstream', body, re.S)
        if not stream_match:
            continue
        stream = stream_match.group(1).encode('latin-1')
        try:
            data = zlib.decompress(stream)
        except Exception:
            data = stream
        data_text = data.decode('latin-1', errors='ignore')
        # find Tj and TJ text
        for match in re.finditer(r'\(([^\)]*)\)\s*Tj', data_text):
            text_output.append(match.group(1))
        for match in re.finditer(r'\[((?:[^\]]|\][^\]])*)\]\s*TJ', data_text):
            inner = match.group(1)
            for part in re.finditer(r'\(([^\)]*)\)', inner):
                text_output.append(part.group(1))
        # find hex text
        for match in re.finditer(r'<([0-9A-Fa-f ]+)>\s*Tj', data_text):
            s = match.group(1).replace(' ', '')
            try:
                raw_bytes = bytes.fromhex(s)
                text_output.append(raw_bytes.decode('latin-1', errors='ignore'))
            except Exception:
                pass

print('\n=== Extracted text pieces ===')
for piece in text_output[:200]:
    print(piece)
print('\nTotal text pieces:', len(text_output))
