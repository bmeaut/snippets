"""Turns the digital datasheets into 'scanned' image-only PDFs: 110 dpi grayscale,
slight rotation, paper noise and JPEG compression. No text layer."""
import pypdfium2 as pdfium, random, io, os, sys
from PIL import Image, ImageFilter
import numpy as np
random.seed(5); np.random.seed(5)
src, dst = sys.argv[1], sys.argv[2]
for name in sorted(os.listdir(src)):
    doc = pdfium.PdfDocument(os.path.join(src, name)); pages = []
    for p in doc:
        img = p.render(scale=110 / 72).to_pil().convert("L")
        img = img.rotate(random.uniform(-0.6, 0.6), resample=Image.BICUBIC, expand=False, fillcolor=255)
        a = np.asarray(img).astype(np.float32)
        a = a * 0.93 + 8 + np.random.normal(0, 7, a.shape)          # grey paper + sensor noise
        img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.45))
        buf = io.BytesIO(); img.save(buf, "JPEG", quality=55); buf.seek(0)
        pages.append(Image.open(buf).convert("L"))
    pages[0].save(os.path.join(dst, name), save_all=True, append_images=pages[1:], resolution=110)
    print(name, len(pages))
