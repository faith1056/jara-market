def names(response):
    return [p["name"] for p in response.json()]


def test_products_exclude_inactive(client, catalog):
    r = client.get("/api/products")
    assert r.status_code == 200
    assert "Discontinued item" not in names(r)
    assert len(r.json()) == 4


def test_price_is_whole_kobo_and_unit_is_shown(client, catalog):
    p = client.get("/api/products/rice").json()
    assert p["price_kobo"] == 220000
    assert isinstance(p["price_kobo"], int)
    assert p["unit"] == "kg"


def test_out_of_stock_is_flagged(client, catalog):
    assert client.get("/api/products/peppers").json()["in_stock"] is False
    assert client.get("/api/products/tomatoes").json()["in_stock"] is True


def test_search_ignores_case(client, catalog):
    assert names(client.get("/api/products", params={"q": "RIC"})) == ["Rice (local, white)"]


def test_search_with_no_match_returns_empty_list(client, catalog):
    r = client.get("/api/products", params={"q": "zzz"})
    assert r.status_code == 200
    assert r.json() == []


def test_percent_sign_in_search_is_not_a_wildcard(client, catalog):
    assert client.get("/api/products", params={"q": "%"}).json() == []


def test_filter_by_category(client, catalog):
    assert sorted(names(client.get("/api/products", params={"category": "veg"}))) == ["Fresh peppers", "Tomatoes", "Ugu"]


def test_unknown_category_returns_404(client, catalog):
    assert client.get("/api/products", params={"category": "nope"}).status_code == 404


def test_category_and_search_combine(client, catalog):
    r = client.get("/api/products", params={"category": "veg", "q": "ugu"})
    assert names(r) == ["Ugu"]


def test_missing_and_inactive_product_return_404(client, catalog):
    assert client.get("/api/products/does-not-exist").status_code == 404
    assert client.get("/api/products/old").status_code == 404


def test_categories_follow_sort_order(client, catalog):
    slugs = [c["slug"] for c in client.get("/api/categories").json()]
    assert slugs == ["grains", "veg"]


def test_exact_stock_numbers_are_not_exposed(client, catalog):
    assert "stock_quantity" not in client.get("/api/products/rice").json()
