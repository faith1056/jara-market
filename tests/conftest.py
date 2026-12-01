from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.database import Base, get_db
from backend.main import app
from backend.models import Category, Product, Unit


@pytest.fixture()
def db_session():
    """A fresh, empty in-memory database for every test. Tests never touch your real data."""
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    with sessionmaker(bind=engine, expire_on_commit=False)() as db:
        yield db
    engine.dispose()


@pytest.fixture()
def client(db_session):
    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture()
def catalog(db_session):
    veg = Category(slug="veg", name="Vegetables", sort_order=2)
    grains = Category(slug="grains", name="Grains and cereals", sort_order=1)
    kg = Unit(label="kg")
    bunch = Unit(label="bunch")
    db_session.add_all([veg, grains, kg, bunch])
    db_session.flush()

    def make(name, slug, cat, unit, kobo, stock, active=True):
        return Product(name=name, slug=slug, category_id=cat.id, unit_id=unit.id,
                       price_kobo=kobo, stock_quantity=Decimal(stock), is_active=active)

    db_session.add_all([
        make("Tomatoes", "tomatoes", veg, kg, 180000, 10),
        make("Rice (local, white)", "rice", grains, kg, 220000, 5),
        make("Fresh peppers", "peppers", veg, kg, 120000, 0),
        make("Ugu", "ugu", veg, bunch, 50000, 3),
        make("Discontinued item", "old", veg, kg, 100000, 9, active=False),
    ])
    db_session.commit()
