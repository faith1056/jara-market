from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from ..database import get_db
from ..models import Category, Product
from ..schemas import CategoryOut, ProductOut

router = APIRouter(prefix="/api", tags=["catalog"])


def to_out(p: Product) -> ProductOut:
    return ProductOut(
        id=p.id,
        name=p.name,
        slug=p.slug,
        description=p.description or "",
        category_slug=p.category.slug,
        category_name=p.category.name,
        unit=p.unit.label,
        price_kobo=p.price_kobo,
        in_stock=p.stock_quantity > 0,
        image_path=p.image_path,
    )


def _like_escape(text: str) -> str:
    """Make % and _ typed by a customer match literally instead of acting as wildcards."""
    return text.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


@router.get("/health")
def health():
    return {"status": "ok"}


@router.get("/categories", response_model=list[CategoryOut])
def list_categories(db: Session = Depends(get_db)):
    return db.scalars(select(Category).order_by(Category.sort_order, Category.name)).all()


@router.get("/products", response_model=list[ProductOut])
def list_products(
    category: Optional[str] = Query(None, max_length=80),
    q: Optional[str] = Query(None, max_length=100),
    db: Session = Depends(get_db),
):
    stmt = (
        select(Product)
        .options(joinedload(Product.category), joinedload(Product.unit))
        .where(Product.is_active.is_(True))
        .order_by(Product.id)
    )
    if category:
        if db.scalar(select(Category.id).where(Category.slug == category)) is None:
            raise HTTPException(status_code=404, detail="Category not found")
        stmt = stmt.where(Product.category.has(Category.slug == category))
    if q and q.strip():
        stmt = stmt.where(Product.name.ilike(f"%{_like_escape(q.strip())}%", escape="\\"))
    return [to_out(p) for p in db.scalars(stmt).all()]


@router.get("/products/{slug}", response_model=ProductOut)
def get_product(slug: str, db: Session = Depends(get_db)):
    p = db.scalar(
        select(Product)
        .options(joinedload(Product.category), joinedload(Product.unit))
        .where(Product.slug == slug, Product.is_active.is_(True))
    )
    if p is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return to_out(p)
