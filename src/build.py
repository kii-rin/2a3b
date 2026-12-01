# Builds index.html: inlines the fonts, the tuned piano and the MIDI songs into template.html,
# so the page is one file that works offline.
#   python3 src/build.py           index.html (the website; loads the studio piano from piano-hq/ to export)
#   python3 src/build.py studio    2a3b-studio.html (about 60 MB, the studio piano inside: offline, full quality)
import base64, json, pathlib, sys
root = pathlib.Path(__file__).parent.parent
studio = sys.argv[1:] == ['studio']
b64 = lambda p: base64.b64encode(p.read_bytes()).decode()
folder = lambda name, ext: json.dumps({f.stem: b64(f) for f in sorted((root / name).glob(ext))}, separators=(',', ':'))
page = (root / 'src/template.html').read_text()
page = page.replace('{{STIX_REGULAR}}', b64(root / 'fonts/stix-two-text-latin-400-normal.woff2'))
page = page.replace('{{STIX_ITALIC}}', b64(root / 'fonts/stix-two-text-latin-400-italic.woff2'))
page = page.replace('{{NOTO_REGULAR}}', b64(root / 'fonts/noto-sans-latin-400-normal.woff2'))
page = page.replace('{{PIANO}}', folder('piano', '*.mp3'))
# the studio piano as plain data at the end of the page, one block per note: read only when exporting
studio_blocks = ''.join(f'<script type="application/octet-stream" data-studio="{f.stem}">{b64(f)}</script>\n'
                        for f in sorted((root / 'piano-hq').glob('*.flac'))) if studio else ''
page = page.replace('{{STUDIO_PIANO}}', studio_blocks)
page = page.replace('{{MIDI_SONGS}}', folder('songs', '*.mid'))
page = page.replace('{{MP4_MUXER}}', (root / 'vendor/mp4-muxer.js').read_text())
assert '{{' not in page
out = root / ('2a3b-studio.html' if studio else 'index.html')
out.write_text(page)
print(out.name, round(len(page) / 1024), 'KB')
