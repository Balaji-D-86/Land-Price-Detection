"""
generate_placeholder_images.py
================================
Creates colourful placeholder images for LandListing records
that don't yet have an uploaded photo.

Run ONCE after seed_data:
    python generate_placeholder_images.py

Requirements:  pip install Pillow
"""
import os, sys
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'land_price.settings')

import django
django.setup()

from PIL import Image, ImageDraw
from predictor.models import LandListing

OUTPUT_DIR = os.path.join('media', 'land_images')
os.makedirs(OUTPUT_DIR, exist_ok=True)

COLOURS = {
    'residential':  (('#1a2535', '#2a3a55'), '#5B9BD5'),
    'commercial':   (('#1a1500', '#2a2000'), '#C9A84C'),
    'agricultural': (('#0d1a0d', '#1a2e1a'), '#4CAF50'),
    'industrial':   (('#1a0d0d', '#2e1a1a'), '#E57373'),
}
ICONS = {
    'residential':  '🏘️',
    'commercial':   '🏢',
    'agricultural': '🌾',
    'industrial':   '🏭',
}

def hex_rgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

def make_image(title, land_type, filename):
    (grad_start, grad_end), accent = COLOURS.get(land_type, (('#111', '#222'), '#888'))
    w, h = 600, 380
    img  = Image.new('RGB', (w, h))
    draw = ImageDraw.Draw(img)

    # Background gradient (manual horizontal bands)
    r1,g1,b1 = hex_rgb(grad_start)
    r2,g2,b2 = hex_rgb(grad_end)
    for y in range(h):
        t = y / h
        r = int(r1 + (r2-r1)*t); g_c = int(g1 + (g2-g1)*t); b = int(b1 + (b2-b1)*t)
        draw.line([(0,y),(w,y)], fill=(r,g_c,b))

    # Accent diagonal stripe
    ar, ag, ab = hex_rgb(accent)
    for x in range(-200, w+200, 40):
        draw.line([(x, 0),(x+150, h)], fill=(ar,ag,ab,15), width=1)

    # Centred text (type label)
    ar2, ag2, ab2 = hex_rgb(accent)
    label = land_type.upper()
    draw.text((w//2, h//2 - 20), label, fill=(ar2,ag2,ab2), anchor='mm')
    draw.text((w//2, h//2 + 25), title[:35], fill=(220,220,220), anchor='mm')

    # Bottom gold bar
    draw.rectangle([(0, h-6), (w, h)], fill=hex_rgb(accent))

    path = os.path.join(OUTPUT_DIR, filename)
    img.save(path, 'PNG')
    return os.path.join('land_images', filename)

def main():
    print("🎨 Generating placeholder images...\n")
    listings = LandListing.objects.all()
    if not listings.exists():
        print("❌ No listings found. Run: python manage.py seed_data"); sys.exit(1)

    for lst in listings:
        safe = lst.title.lower().replace(' ','_').replace('/','_').replace(',','')[:40]
        fname = f"{safe}_{lst.id}.png"
        rel   = make_image(lst.title, lst.land_type, fname)
        if not lst.image:
            lst.image = rel; lst.save()
            print(f"  ✓ {lst.title}")
        else:
            print(f"  – Skip (image exists): {lst.title}")

    print(f"\n✅ Done! Images saved in media/land_images/")

if __name__ == '__main__':
    main()
