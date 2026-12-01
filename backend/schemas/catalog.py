from typing import Optional

from pydantic import BaseModel, ConfigDict


class CategoryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    slug: str
    name: str
    image_path: Optional[str] = None


class ProductOut(BaseModel):
    id: int
    name: str
    slug: str
    description: str
    category_slug: str
    category_name: str
    unit: str
    price_kobo: int  # whole kobo (100 kobo = 1 naira). The browser divides by 100 for display only.
    in_stock: bool
    image_path: Optional[str] = None
