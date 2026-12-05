"""Creates small synthetic test files (image, PDF, SVG, WAV) so the tests need no third-party media."""
import math, os, struct, sys, wave
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '__out__', 'fixtures')
os.makedirs(OUT, exist_ok=True)
from PIL import Image, ImageDraw
im = Image.new('RGB', (640, 420), '#dfe9f5'); d = ImageDraw.Draw(im)
for i in range(0, 640, 40): d.rectangle([i, 0, i + 19, 420], fill='#9cc0e6')
d.ellipse([220, 110, 420, 310], fill='#2f5d8c'); d.text((30, 30), 'fixture 123', fill='#111')
im.save(os.path.join(OUT, 'a.jpg'), quality=88); im.resize((160, 105)).save(os.path.join(OUT, 'a.png'))
pages = [im.copy(), Image.new('RGB', (640, 420), '#ffffff'), im.rotate(180)]
pages[0].save(os.path.join(OUT, 'a.pdf'), save_all=True, append_images=pages[1:])
open(os.path.join(OUT, 'a.svg'), 'w').write('<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64"><rect width="64" height="64" fill="#2f5d8c"/><circle cx="32" cy="32" r="18" fill="#fff"/></svg>')
with wave.open(os.path.join(OUT, 'a.wav'), 'w') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(22050)
    w.writeframes(b''.join(struct.pack('<h', int(8000 * math.sin(2 * math.pi * 440 * n / 22050))) for n in range(22050)))
print('fixtures in', OUT)
