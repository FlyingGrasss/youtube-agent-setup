import os
from PIL import Image, ImageDraw, ImageFont
base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 1080, 1920
text = '@kesitler-dunyasi-1'
fonts = [r'C:\Windows\Fonts\segoeui.ttf', r'C:\Windows\Fonts\arial.ttf', r'C:\Windows\Fonts\calibri.ttf']
font_path = next((p for p in fonts if os.path.exists(p)), None)
font = ImageFont.truetype(font_path, 32) if font_path else ImageFont.load_default()
layer = Image.new('RGBA', (W, H), (0,0,0,0))
d = ImageDraw.Draw(layer)
x, y = 36, 36
d.text((x+1, y+2), text, font=font, fill=(0,0,0,170))
d.text((x, y), text, font=font, fill=(255,255,255,205))
p = os.path.join(base, '.harness', 'watermark_overlay.png')
layer.save(p)
print('saved', p, font_path, d.textbbox((0,0), text, font=font))
