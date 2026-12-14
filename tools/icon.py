"""Generate the Snap Tap keycap at Windows shell icon sizes."""
from pathlib import Path
from PIL import Image, ImageDraw

out = Path(__file__).resolve().parents[1] / 'assets'
out.mkdir(exist_ok=True)
im = Image.new("RGBA", (1024, 1024))
d = ImageDraw.Draw(im)
d.rounded_rectangle((24, 40, 1000, 1000), 224, '#0B0D0B', '#343834', 16)
d.rounded_rectangle((48, 40, 976, 924), 204, '#191C19', '#434B43', 12)
for x in [166, 464]:
    d.polygon([(x,712), (x+224,252), (x+397,252), (x+173,712)], '#44D62C')
im = im.resize((512,512), Image.Resampling.LANCZOS)
im.save(out / 'snap.png')
im.save(out / 'snap.ico', sizes=[(i,i) for i in [16,20,24,32,40,48,64,96,128,256]])
