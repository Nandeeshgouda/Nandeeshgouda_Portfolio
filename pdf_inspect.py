from pathlib import Path
import re

pdf_path = Path(r'C:/Users/Chetana/OneDrive/Desktop/WebDevN/Portfolio/assets/Nandeeshgouda_Chavanagoudar_Resume.pdf')
raw = pdf_path.read_bytes()
text = raw.decode('latin-1', errors='ignore')
print('--- PDF header ---')
print(text[:200])
print('---')

# Find ToUnicode CMaps
for match in re.finditer(r'(/ToUnicode\s+\d+\s+0\s+R)', text):
    print('ToUnicode ref:', match.group(1))

# Find font objects
for match in re.finditer(r'\d+\s+0\s+obj[\s\S]{0,500}?/FontName\s+/(\S+)[\s\S]{0,200}?/ToUnicode\s+(\d+)\s+0\s+R', text):
    print('Font object:', match.group(0)[:200].replace('\n',' '))

# Find text showing operators
print('\n--- Text show snippets ---')
for match in re.finditer(r'\(([^)]{1,50})\)\s*T[Jj]|<([0-9A-Fa-f ]{2,200})>\s*T[Jj]|\[([^\]]{1,200})\]\s*TJ', text):
    print(match.groups())
    break

# Find objects with 'stream' and 'Tj' operators
streams = re.findall(r'(\d+\s+0\s+obj[\s\S]{0,3000}?stream[\s\S]{0,3000}?endstream)', text)
print('\nFound', len(streams), 'stream objects')
for i, stream in enumerate(streams[:10], 1):
    if 'Tj' in stream or 'TJ' in stream or 'Tm' in stream:
        print(f'--- stream {i} contains text ops ---')
        snippet = stream[:1000].replace('\n', ' ')
        print(snippet)
        print('---')
