"""Generate placeholder images and seed demo data for Art Gallery."""
import os
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"


def make_image(path: Path, size: tuple[int, int], color: tuple[int, int, int], label: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        return
    img = Image.new("RGB", size, color)
    draw = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("arial.ttf", 28)
    except OSError:
        font = ImageFont.load_default()
    bbox = draw.textbbox((0, 0), label, font=font)
    text_w = bbox[2] - bbox[0]
    text_h = bbox[3] - bbox[1]
    draw.text(
        ((size[0] - text_w) // 2, (size[1] - text_h) // 2),
        label,
        fill=(255, 255, 255),
        font=font,
    )
    img.save(path, quality=90)


def create_static_images() -> None:
    images = {
        STATIC_DIR / "logo.png": ((120, 100), (45, 52, 70), "AG"),
        STATIC_DIR / "images" / "offer.jpg": ((1200, 40), (208, 32, 56), "Special Offer"),
        STATIC_DIR / "images" / "banner" / "img_1.jpg": ((1400, 500), (30, 64, 124), "Art Gallery Banner 1"),
        STATIC_DIR / "images" / "banner" / "img_2.jpg": ((1400, 500), (64, 30, 124), "Art Gallery Banner 2"),
        STATIC_DIR / "images" / "banner" / "img_3.jpg": ((1400, 500), (24, 96, 96), "Art Gallery Banner 3"),
        STATIC_DIR / "images" / "art" / "moon.jpg": ((400, 300), (25, 35, 80), "Moonlight"),
        STATIC_DIR / "images" / "art" / "nature.jpg": ((400, 300), (34, 100, 50), "Nature"),
        STATIC_DIR / "images" / "art" / "alien.jpg": ((400, 300), (80, 40, 120), "Abstract"),
        STATIC_DIR / "images" / "art" / "aqua.jpg": ((400, 300), (20, 120, 140), "Aqua"),
        STATIC_DIR / "images" / "art" / "kitty.jpg": ((400, 300), (140, 90, 40), "Portrait"),
        STATIC_DIR / "images" / "art" / "marvel.jpg": ((400, 300), (160, 40, 40), "Handcraft"),
        STATIC_DIR / "images" / "artists" / "Amit-Bhar-Artist.jpg": ((212, 300), (70, 70, 90), "Amit Bhar"),
        STATIC_DIR / "images" / "artists" / "Jamini-Roy-web.jpg": ((212, 300), (90, 70, 70), "Jamini Roy"),
        STATIC_DIR / "images" / "artists" / "Laxma-212x300.jpg": ((212, 300), (70, 90, 70), "Laxma"),
        STATIC_DIR / "images" / "artists" / "NISHANT_DANGE-212X300.jpg": ((212, 300), (90, 90, 70), "Nishant"),
        STATIC_DIR / "images" / "artists" / "Om-Swami-212x300.jpg": ((212, 300), (70, 90, 90), "Om Swami"),
        STATIC_DIR / "images" / "artists" / "SH_RAZA-212X300.jpg": ((212, 300), (100, 70, 100), "S.H. Raza"),
        STATIC_DIR / "images" / "artists" / "SUDIP_ROY-212x300.jpg": ((212, 300), (90, 70, 100), "Sudip Roy"),
    }
    for path, (size, color, label) in images.items():
        make_image(path, size, color, label)
    print(f"Created {len(images)} static placeholder images.")


def seed_database() -> None:
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "Art_Gallery.settings")
    import django

    django.setup()

    from django.contrib.auth.models import User
    from django.core.files import File
    from app.models import Art

    if not User.objects.filter(username="admin").exists():
        User.objects.create_superuser("admin", "admin@artgallery.com", "admin123")
        print("Superuser created: admin / admin123")
    else:
        print("Superuser 'admin' already exists.")

    media_art = BASE_DIR / "media" / "art"
    media_art.mkdir(parents=True, exist_ok=True)

    sample_products = [
        ("Moonlit Canvas", 4999, 3499, "ph", "moon.jpg", (25, 35, 80), "A serene moonlit landscape photograph."),
        ("Forest Whisper", 5999, 4299, "ph", "nature.jpg", (34, 100, 50), "Lush green forest captured at golden hour."),
        ("Cosmic Dreams", 4499, 2999, "ar", "alien.jpg", (80, 40, 120), "Bold abstract piece with vivid colors."),
        ("Ocean Breeze", 3999, 2799, "pa", "aqua.jpg", (20, 120, 140), "Calming watercolor inspired by the sea."),
        ("Golden Portrait", 6999, 4999, "pa", "kitty.jpg", (140, 90, 40), "Warm-toned portrait painting on canvas."),
        ("Heroic Craft", 5499, 3899, "ar", "marvel.jpg", (160, 40, 40), "Handcrafted mixed-media wall art."),
        ("Stone Serenity", 8999, 6499, "sa", "aqua.jpg", (60, 60, 70), "Elegant marble-inspired sculpture."),
        ("Bronze Echo", 9999, 7499, "sa", "alien.jpg", (90, 70, 50), "Contemporary bronze sculpture with fluid lines."),
    ]

    created = 0
    for title, selling, discount, category, filename, color, description in sample_products:
        if Art.objects.filter(title=title).exists():
            continue
        img_path = media_art / filename
        if not img_path.exists():
            make_image(img_path, (600, 450), color, title)
        with open(img_path, "rb") as f:
            art = Art(
                title=title,
                selling_price=selling,
                discount_price=discount,
                discription=description,
                category=category,
            )
            art.art_image.save(filename, File(f), save=True)
        created += 1

    print(f"Added {created} art products ({Art.objects.count()} total in database).")


if __name__ == "__main__":
    create_static_images()
    seed_database()
    print("Demo data setup complete.")
