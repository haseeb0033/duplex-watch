"""Generated fictional forms, no external assets or records."""
import io
import numpy as np
from PIL import Image, ImageDraw


def sample(kind, seed):
    r = np.random.default_rng(seed)
    page = Image.new("RGB",(680,960),"white")
    d = ImageDraw.Draw(page)
    x,y = int(r.integers(70,300)),int(r.integers(200,780))
    if kind == "invoice":
        d.text((60,65),"SAMPLE   /   RECEIPT",fill="#193649",font_size=42)
        d.line((60,145,615,145),fill="#007975",width=6)
        for i in range(10):
            d.text((62,210+48*i),f"Stock {i+1:02}      PKR {120+i*33}",fill="#25465a",font_size=24)
    elif kind == "pencil":
        v = int(r.integers(229,248))
        d.line([(x,y),(x+18,y+20),(x+55,y-35)],fill=(v,v,v),width=3)
    elif kind == "stamp":
        d.ellipse((x,y,x+145,y+78),outline="#ca3740",width=3)
        d.text((x+22,y+23),"PAID",fill="#ca3740",font_size=30)
    elif kind == "edge":
        d.text((1,y),"7",fill="#424242",font_size=17)
    elif kind == "stripe":
        d.rectangle((0,0,9,959),fill="#555555")
    elif kind == "speckle":
        for _ in range(140):
            d.point((int(r.integers(680)),int(r.integers(960))),fill="black")
    elif kind != "blank":
        raise ValueError(kind)
    shade = np.linspace(0,r.uniform(2,73),680)
    grain = r.normal(0,r.uniform(.3,2.5),(960,680))
    return np.clip(np.asarray(page,dtype=float)+(grain-shade)[:,:,None],0,255).astype("uint8")


def demo():
    pages = [Image.fromarray(sample(kind, 10+i)) for i,kind in enumerate(
        ("invoice","blank","stamp","pencil","stripe","speckle"))]
    buf = io.BytesIO()
    pages[0].save(buf,format="PDF",save_all=True,append_images=pages[1:],quality=95)
    return buf.getvalue()
