"""Seed the database with demo catalog and user data.

Idempotent: every row is looked up by its natural unique key (email, slug,
sku, or product_id+url) before insert, so re-running this script does not
duplicate data.
"""

import asyncio
import random
import secrets
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from passlib.context import CryptContext  # noqa: E402
from sqlalchemy import select  # noqa: E402
from sqlalchemy.ext.asyncio import AsyncSession  # noqa: E402

from app.core.db import async_session_maker, engine  # noqa: E402
from app.models import Category, Product, ProductImage, ProductVariant, User  # noqa: E402

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
RNG = random.Random(1234)

SHOE_SIZES = ["7", "8", "9", "10", "11", "12"]
APPAREL_SIZES = ["XS", "S", "M", "L", "XL"]
STOCK_LEVELS = [0, 0, 3, 5, 8, 12, 20, 35]

COLORS = [
    ("Black", "#111111"),
    ("White", "#F5F5F5"),
    ("Navy", "#1B2A4A"),
    ("Grey", "#8C8C8C"),
    ("Olive", "#5C5A3E"),
    ("Red", "#B3241C"),
    ("Beige", "#D8C9AE"),
    ("Tan", "#C2A878"),
]

CATEGORY_TREE = [
    (
        "men",
        "Men",
        [
            ("men-shoes", "Men's Shoes"),
            ("men-t-shirts", "Men's T-Shirts"),
            ("men-jackets", "Men's Jackets"),
        ],
    ),
    (
        "women",
        "Women",
        [
            ("women-shoes", "Women's Shoes"),
            ("women-dresses", "Women's Dresses"),
            ("women-jackets", "Women's Jackets"),
        ],
    ),
    (
        "kids",
        "Kids",
        [
            ("kids-shoes", "Kids' Shoes"),
            ("kids-t-shirts", "Kids' T-Shirts"),
        ],
    ),
]

PRODUCTS = [
    # Men's Shoes
    dict(
        slug="nike-air-zoom-pegasus-40",
        name="Nike Air Zoom Pegasus 40",
        brand="Nike",
        description="Responsive foam cushioning and a breathable engineered mesh upper built for daily training miles.",
        category="men-shoes",
        price_cents=12999,
        kind="shoe",
    ),
    dict(
        slug="adidas-ultraboost-light",
        name="Adidas Ultraboost Light",
        brand="Adidas",
        description="Lightweight Boost midsole returns energy with every stride, wrapped in a Primeknit upper.",
        category="men-shoes",
        price_cents=18999,
        kind="shoe",
    ),
    dict(
        slug="new-balance-990v6",
        name="New Balance 990v6",
        brand="New Balance",
        description="Made in the USA with a supportive ENCAP midsole and pigskin suede upper for everyday comfort.",
        category="men-shoes",
        price_cents=19999,
        kind="shoe",
    ),
    dict(
        slug="vans-old-skool",
        name="Vans Old Skool",
        brand="Vans",
        description="The classic side-stripe skate shoe with sturdy canvas and suede uppers and a durable waffle outsole.",
        category="men-shoes",
        price_cents=7499,
        kind="shoe",
    ),
    dict(
        slug="timberland-6-inch-premium-boot",
        name="Timberland 6-Inch Premium Boot",
        brand="Timberland",
        description="Waterproof full-grain leather boots with seam-sealed construction built for rugged everyday wear.",
        category="men-shoes",
        price_cents=21999,
        kind="shoe",
    ),
    # Men's T-Shirts
    dict(
        slug="champion-reverse-weave-tee",
        name="Champion Reverse Weave Tee",
        brand="Champion",
        description="Heavyweight cotton jersey with Champion's signature reverse weave construction to resist shrinking.",
        category="men-t-shirts",
        price_cents=3499,
        kind="apparel",
    ),
    dict(
        slug="uniqlo-supima-cotton-crew-tee",
        name="Uniqlo Supima Cotton Crew Tee",
        brand="Uniqlo",
        description="Ultra-soft Supima cotton with a clean crew neckline for everyday layering.",
        category="men-t-shirts",
        price_cents=1990,
        kind="apparel",
    ),
    dict(
        slug="levis-graphic-crewneck-tee",
        name="Levi's Graphic Crewneck Tee",
        brand="Levi's",
        description="Classic-fit tee with a vintage Levi's batwing logo print on soft ringspun cotton.",
        category="men-t-shirts",
        price_cents=2499,
        kind="apparel",
    ),
    dict(
        slug="carhartt-workwear-pocket-tee",
        name="Carhartt Workwear Pocket Tee",
        brand="Carhartt",
        description="Heavyweight jersey tee with a left chest pocket, built to hold up to job-site wear.",
        category="men-t-shirts",
        price_cents=2999,
        kind="apparel",
    ),
    dict(
        slug="hm-regular-fit-tee",
        name="H&M Regular Fit Tee",
        brand="H&M",
        description="Soft cotton jersey tee in a relaxed regular fit for everyday wear.",
        category="men-t-shirts",
        price_cents=1299,
        kind="apparel",
    ),
    # Men's Jackets
    dict(
        slug="the-north-face-nuptse-jacket",
        name="The North Face Nuptse Jacket",
        brand="The North Face",
        description="700-fill goose down puffer jacket with a quilted construction for reliable warmth in the cold.",
        category="men-jackets",
        price_cents=27999,
        kind="apparel",
    ),
    dict(
        slug="patagonia-better-sweater-fleece-jacket",
        name="Patagonia Better Sweater Fleece Jacket",
        brand="Patagonia",
        description="Made from recycled polyester fleece with a sweater-knit exterior for warmth without the bulk.",
        category="men-jackets",
        price_cents=15999,
        kind="apparel",
    ),
    dict(
        slug="carhartt-detroit-jacket",
        name="Carhartt Detroit Jacket",
        brand="Carhartt",
        description="Heavyweight cotton duck canvas with a blanket-lined interior for cold-weather protection.",
        category="men-jackets",
        price_cents=19999,
        kind="apparel",
    ),
    dict(
        slug="levis-trucker-jacket",
        name="Levi's Trucker Jacket",
        brand="Levi's",
        description="The original denim jacket in durable cotton with a classic button-front trucker fit.",
        category="men-jackets",
        price_cents=9999,
        kind="apparel",
    ),
    dict(
        slug="columbia-watertight-rain-jacket",
        name="Columbia Watertight Rain Jacket",
        brand="Columbia",
        description="Fully seam-sealed waterproof shell with an adjustable hood for wet-weather commuting.",
        category="men-jackets",
        price_cents=8999,
        kind="apparel",
    ),
    # Women's Shoes
    dict(
        slug="nike-air-force-1-07-women",
        name="Nike Air Force 1 '07",
        brand="Nike",
        description="The iconic basketball silhouette with crisp leather uppers and Nike Air cushioning.",
        category="women-shoes",
        price_cents=11499,
        kind="shoe",
    ),
    dict(
        slug="adidas-samba-og-women",
        name="Adidas Samba OG",
        brand="Adidas",
        description="Classic low-top soccer-inspired sneaker with a suede toe overlay and gum rubber outsole.",
        category="women-shoes",
        price_cents=10999,
        kind="shoe",
    ),
    dict(
        slug="converse-chuck-taylor-all-star-women",
        name="Converse Chuck Taylor All Star",
        brand="Converse",
        description="The timeless canvas high-top with a durable rubber toe cap and vulcanized sole.",
        category="women-shoes",
        price_cents=6499,
        kind="shoe",
    ),
    dict(
        slug="steve-madden-vala-heeled-sandal",
        name="Steve Madden Vala Heeled Sandal",
        brand="Steve Madden",
        description="Strappy block-heel sandal with an adjustable ankle strap for all-day comfort.",
        category="women-shoes",
        price_cents=8999,
        kind="shoe",
    ),
    dict(
        slug="new-balance-550-women",
        name="New Balance 550",
        brand="New Balance",
        description="Retro basketball-inspired sneaker with a premium leather upper and cushioned ABZORB midsole.",
        category="women-shoes",
        price_cents=11999,
        kind="shoe",
    ),
    # Women's Dresses
    dict(
        slug="zara-satin-midi-slip-dress",
        name="Zara Satin Midi Slip Dress",
        brand="Zara",
        description="Bias-cut satin midi dress with adjustable straps for a fluid, elegant drape.",
        category="women-dresses",
        price_cents=5999,
        kind="apparel",
    ),
    dict(
        slug="hm-floral-wrap-dress",
        name="H&M Floral Wrap Dress",
        brand="H&M",
        description="Lightweight viscose wrap dress with a floral print and tie-waist silhouette.",
        category="women-dresses",
        price_cents=3999,
        kind="apparel",
    ),
    dict(
        slug="mango-linen-blend-shirt-dress",
        name="Mango Linen-Blend Shirt Dress",
        brand="Mango",
        description="Breathable linen-blend shirt dress with a button-front placket and relaxed fit.",
        category="women-dresses",
        price_cents=6999,
        kind="apparel",
    ),
    dict(
        slug="other-stories-puff-sleeve-dress",
        name="& Other Stories Puff-Sleeve Dress",
        brand="& Other Stories",
        description="Tiered midi dress with statement puff sleeves in a soft crepe fabric.",
        category="women-dresses",
        price_cents=8999,
        kind="apparel",
    ),
    dict(
        slug="asos-ribbed-bodycon-dress",
        name="ASOS Ribbed Bodycon Dress",
        brand="ASOS",
        description="Stretch ribbed-knit bodycon dress that skims the body for a fitted silhouette.",
        category="women-dresses",
        price_cents=4499,
        kind="apparel",
    ),
    # Women's Jackets
    dict(
        slug="patagonia-torrentshell-3l-jacket",
        name="Patagonia Torrentshell 3L Jacket",
        brand="Patagonia",
        description="Fully waterproof 3-layer H2No shell built to keep you dry in heavy rain.",
        category="women-jackets",
        price_cents=17999,
        kind="apparel",
    ),
    dict(
        slug="the-north-face-osito-fleece-jacket",
        name="The North Face Osito Fleece Jacket",
        brand="The North Face",
        description="Plush recycled fleece jacket with a relaxed fit for cold-weather layering.",
        category="women-jackets",
        price_cents=12999,
        kind="apparel",
    ),
    dict(
        slug="zara-oversized-denim-jacket",
        name="Zara Oversized Denim Jacket",
        brand="Zara",
        description="Relaxed oversized fit in rigid cotton denim with a classic button front.",
        category="women-jackets",
        price_cents=6999,
        kind="apparel",
    ),
    dict(
        slug="levis-ex-boyfriend-trucker-jacket",
        name="Levi's Ex-Boyfriend Trucker Jacket",
        brand="Levi's",
        description="A relaxed, slightly oversized take on the classic Levi's trucker jacket.",
        category="women-jackets",
        price_cents=9999,
        kind="apparel",
    ),
    dict(
        slug="columbia-powder-lite-jacket",
        name="Columbia Powder Lite Jacket",
        brand="Columbia",
        description="Lightweight insulated puffer jacket that packs down small without sacrificing warmth.",
        category="women-jackets",
        price_cents=9499,
        kind="apparel",
    ),
    # Kids' Shoes
    dict(
        slug="nike-revolution-6-kids",
        name="Nike Revolution 6 Kids",
        brand="Nike",
        description="Soft foam cushioning and an easy slip-on fit make these ideal for active kids.",
        category="kids-shoes",
        price_cents=4499,
        kind="shoe",
    ),
    dict(
        slug="adidas-grand-court-kids",
        name="Adidas Grand Court Kids",
        brand="Adidas",
        description="Clean court-inspired sneaker with a hook-and-loop strap for easy on and off.",
        category="kids-shoes",
        price_cents=3999,
        kind="shoe",
    ),
    dict(
        slug="new-balance-574-kids",
        name="New Balance 574 Kids",
        brand="New Balance",
        description="Classic retro running silhouette scaled down with cushioned comfort for growing feet.",
        category="kids-shoes",
        price_cents=5499,
        kind="shoe",
    ),
    dict(
        slug="converse-chuck-taylor-all-star-kids",
        name="Converse Chuck Taylor All Star Kids",
        brand="Converse",
        description="The classic canvas high-top sized for kids, with the same durable rubber sole.",
        category="kids-shoes",
        price_cents=3999,
        kind="shoe",
    ),
    dict(
        slug="skechers-light-up-sneakers-kids",
        name="Skechers Light-Up Sneakers",
        brand="Skechers",
        description="Light-up sneakers with a hook-and-loop closure and a cushioned comfort insole.",
        category="kids-shoes",
        price_cents=4299,
        kind="shoe",
    ),
    # Kids' T-Shirts
    dict(
        slug="uniqlo-kids-crew-neck-tee",
        name="Uniqlo Kids Crew Neck Tee",
        brand="Uniqlo",
        description="Soft cotton jersey crew tee sized for kids, built for everyday play.",
        category="kids-t-shirts",
        price_cents=990,
        kind="apparel",
    ),
    dict(
        slug="hm-kids-printed-tee",
        name="H&M Kids Printed Tee",
        brand="H&M",
        description="Cotton jersey tee with a fun printed graphic on the front.",
        category="kids-t-shirts",
        price_cents=799,
        kind="apparel",
    ),
    dict(
        slug="carters-cotton-tee-2-pack",
        name="Carter's Cotton Tee 2-Pack",
        brand="Carter's",
        description="Two-pack of soft cotton tees designed for everyday comfort and easy washing.",
        category="kids-t-shirts",
        price_cents=1299,
        kind="apparel",
    ),
    dict(
        slug="gap-kids-logo-tee",
        name="Gap Kids Logo Tee",
        brand="Gap",
        description="Classic crewneck tee in soft cotton with a small logo graphic at the chest.",
        category="kids-t-shirts",
        price_cents=1099,
        kind="apparel",
    ),
    dict(
        slug="champion-kids-script-tee",
        name="Champion Kids Script Tee",
        brand="Champion",
        description="Cotton jersey tee with Champion's classic script logo across the chest.",
        category="kids-t-shirts",
        price_cents=1199,
        kind="apparel",
    ),
]


async def get_or_create(session: AsyncSession, model, defaults: dict | None = None, **lookup):
    result = await session.execute(select(model).filter_by(**lookup))
    instance = result.scalar_one_or_none()
    if instance is not None:
        return instance, False
    instance = model(**lookup, **(defaults or {}))
    session.add(instance)
    await session.flush()
    return instance, True


async def seed_users(session: AsyncSession) -> str | None:
    """Seed demo users. Returns the generated admin password if the admin
    user was newly created, or None if it already existed (existing
    passwords are never overwritten)."""
    admin_password = secrets.token_urlsafe(18)
    _, admin_created = await get_or_create(
        session,
        User,
        email="admin@demo.com",
        defaults={
            "hashed_password": pwd_context.hash(admin_password),
            "full_name": "Admin User",
            "is_admin": True,
        },
    )
    await get_or_create(
        session,
        User,
        email="demo@demo.com",
        defaults={
            "hashed_password": pwd_context.hash("demo1234"),
            "full_name": "Demo User",
            "is_admin": False,
        },
    )
    return admin_password if admin_created else None


async def seed_categories(session: AsyncSession) -> dict[str, Category]:
    subcategories: dict[str, Category] = {}
    for top_slug, top_name, subs in CATEGORY_TREE:
        top_category, _ = await get_or_create(
            session, Category, slug=top_slug, defaults={"name": top_name, "parent_id": None}
        )
        for sub_slug, sub_name in subs:
            sub_category, _ = await get_or_create(
                session,
                Category,
                slug=sub_slug,
                defaults={"name": sub_name, "parent_id": top_category.id},
            )
            subcategories[sub_slug] = sub_category
    return subcategories


async def seed_variants(session: AsyncSession, product: Product, kind: str) -> None:
    sizes_pool = SHOE_SIZES if kind == "shoe" else APPAREL_SIZES
    color_count = RNG.choice([1, 2, 3])
    size_count = {1: RNG.choice([3, 4, 5, 6]), 2: RNG.choice([2, 3]), 3: RNG.choice([1, 2])}[color_count]

    sizes = RNG.sample(sizes_pool, k=min(size_count, len(sizes_pool)))
    colors = RNG.sample(COLORS, k=color_count)

    for color_name, color_hex in colors:
        for size in sizes:
            sku = f"{product.slug}-{size}-{color_name}".upper().replace(" ", "-")
            await get_or_create(
                session,
                ProductVariant,
                sku=sku,
                defaults={
                    "product_id": product.id,
                    "size": size,
                    "color": color_name,
                    "color_hex": color_hex,
                    "stock_quantity": RNG.choice(STOCK_LEVELS),
                },
            )


async def seed_images(session: AsyncSession, product: Product) -> None:
    """Attach the catalog image and remove the old Picsum placeholders."""
    image_url = f"/products/{product.slug}.webp"
    image, _ = await get_or_create(
        session,
        ProductImage,
        product_id=product.id,
        url=image_url,
        defaults={"alt_text": f"{product.name} product photo", "position": 0},
    )
    image.alt_text = f"{product.name} product photo"
    image.position = 0

    result = await session.execute(
        select(ProductImage).where(ProductImage.product_id == product.id)
    )
    for existing_image in result.scalars():
        if existing_image.url.startswith("https://picsum.photos/"):
            await session.delete(existing_image)


async def seed_products(session: AsyncSession, categories: dict[str, Category]) -> None:
    for entry in PRODUCTS:
        product, _ = await get_or_create(
            session,
            Product,
            slug=entry["slug"],
            defaults={
                "category_id": categories[entry["category"]].id,
                "name": entry["name"],
                "description": entry["description"],
                "brand": entry["brand"],
                "price_cents": entry["price_cents"],
                "currency": "USD",
                "is_active": True,
            },
        )
        await seed_variants(session, product, entry["kind"])
        await seed_images(session, product)


async def main() -> None:
    async with async_session_maker() as session:
        admin_password = await seed_users(session)
        categories = await seed_categories(session)
        await seed_products(session, categories)
        await session.commit()

        user_count = (await session.execute(select(User))).scalars().all()
        product_count = (await session.execute(select(Product))).scalars().all()
        variant_count = (await session.execute(select(ProductVariant))).scalars().all()
        image_count = (await session.execute(select(ProductImage))).scalars().all()

    await engine.dispose()
    print(
        f"Seed complete: {len(user_count)} users, {len(product_count)} products, "
        f"{len(variant_count)} variants, {len(image_count)} images."
    )
    if admin_password:
        print(f"admin@demo.com password (save now, shown only once): {admin_password}")
    else:
        print("admin@demo.com already existed; password left unchanged.")


if __name__ == "__main__":
    asyncio.run(main())
