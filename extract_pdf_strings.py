from pathlib import Path
import re
import zlib

pdf_path = Path(r'C:/Users/Chetana/OneDrive/Desktop/WebDevN/Portfolio/assets/Nandeeshgouda_Chavanagoudar_Resume.pdf')
raw = pdf_path.read_bytes()

# Find all FlateDecode streams and try to decompress them.
streams = re.findall(rb'stream\r?\n(.*?)\r?\nendstream', raw, re.S)
print('Found', len(streams), 'streams')
print('---')

for idx, stream in enumerate(streams, 1):
    try:
        data = zlib.decompress(stream)
    except Exception:
        continue

    text_strings = re.findall(rb'\(([^\)]{2,})\)', data)
    hex_strings = re.findall(rb'<([0-9A-Fa-f\s]{4,})>', data)
    plain_ascii = re.findall(rb'[ -~]{6,}', data)

    if text_strings or hex_strings or plain_ascii:
        print(f'\n=== Stream {idx} decompressed ===')
        if text_strings:
            print('-- Parenthesized strings --')
            for t in text_strings[:20]:
                print(t.decode('latin-1', errors='replace'))
        if hex_strings:
            print('-- Hex strings --')
            for t in hex_strings[:20]:
                try:
                    decoded = bytes.fromhex(re.sub(rb'\s+', b'', t.decode('ascii'))).decode('latin-1', errors='replace')
                    print(decoded)
                except Exception:
                    print(t[:100])
        if plain_ascii:
            print('-- Plain ASCII runs --')
            for t in plain_ascii[:50]:
                try:
                    print(t.decode('latin-1'))
                except Exception:
                    pass

    if idx >= 10:
        break

matches = re.findall(rb'Nandeesh|Chavanagoudar|Resume|Education|Experience|Skills|Python|JavaScript|React', raw, re.IGNORECASE)
print('\nMatches in raw PDF bytes:', set(m.decode('latin-1', errors='ignore') for m in matches))
