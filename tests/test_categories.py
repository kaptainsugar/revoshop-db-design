"""
pytest cases for the /categories CRUD endpoints: GET all, GET by id,
POST, PUT, DELETE -- each with a happy path and at least one error case.
"""
from app.extensions import db
from app.models.product import Product


def _create_category(client, name="Apparel", description="Clothes"):
    resp = client.post(
        "/categories", json={"category_name": name, "description": description}
    )
    return resp.get_json()


# ---------------------------------------------------------------------------
# GET /categories
# ---------------------------------------------------------------------------


def test_list_categories_happy_path(client):
    _create_category(client, "Apparel")
    _create_category(client, "Electronics")

    resp = client.get("/categories")

    assert resp.status_code == 200
    names = {c["category_name"] for c in resp.get_json()}
    assert names == {"Apparel", "Electronics"}


def test_list_categories_empty_is_still_200_with_empty_list(client):
    resp = client.get("/categories")

    assert resp.status_code == 200
    assert resp.get_json() == []


# ---------------------------------------------------------------------------
# GET /categories/<id>
# ---------------------------------------------------------------------------


def test_get_category_happy_path_includes_products(client, app):
    category = _create_category(client, "Apparel")
    with app.app_context():
        product = Product(
            category_id=category["category_id"],
            product_name="Hoodie",
            sku="HOODIE-1",
            price=285000,
            stock_quantity=10,
        )
        db.session.add(product)
        db.session.commit()

    resp = client.get(f"/categories/{category['category_id']}")

    assert resp.status_code == 200
    body = resp.get_json()
    assert body["category_name"] == "Apparel"
    assert len(body["products"]) == 1
    assert body["products"][0]["sku"] == "HOODIE-1"


def test_get_category_not_found_returns_404_with_message(client):
    resp = client.get("/categories/999")

    assert resp.status_code == 404
    assert "not found" in resp.get_json()["error"]


# ---------------------------------------------------------------------------
# POST /categories
# ---------------------------------------------------------------------------


def test_create_category_happy_path(client):
    resp = client.post(
        "/categories",
        json={"category_name": "Footwear", "description": "Shoes and sandals"},
    )

    assert resp.status_code == 201
    body = resp.get_json()
    assert body["category_name"] == "Footwear"
    assert body["category_id"] is not None


def test_create_category_missing_name_returns_400(client):
    resp = client.post("/categories", json={"description": "no name given"})

    assert resp.status_code == 400
    assert "category_name" in resp.get_json()["error"]


def test_create_category_duplicate_name_returns_409(client):
    _create_category(client, "Apparel")

    resp = client.post("/categories", json={"category_name": "Apparel"})

    assert resp.status_code == 409
    assert "already exists" in resp.get_json()["error"]


# ---------------------------------------------------------------------------
# PUT /categories/<id>
# ---------------------------------------------------------------------------


def test_update_category_happy_path(client):
    category = _create_category(client, "Apparel", "Old description")

    resp = client.put(
        f"/categories/{category['category_id']}",
        json={"description": "New description"},
    )

    assert resp.status_code == 200
    body = resp.get_json()
    assert body["category_name"] == "Apparel"
    assert body["description"] == "New description"


def test_update_category_not_found_returns_404(client):
    resp = client.put("/categories/999", json={"category_name": "Anything"})

    assert resp.status_code == 404


def test_update_category_empty_body_returns_400(client):
    category = _create_category(client, "Apparel")

    resp = client.put(f"/categories/{category['category_id']}", json={})

    assert resp.status_code == 400


# ---------------------------------------------------------------------------
# DELETE /categories/<id>
# ---------------------------------------------------------------------------


def test_delete_category_happy_path(client):
    category = _create_category(client, "Apparel")

    resp = client.delete(f"/categories/{category['category_id']}")

    assert resp.status_code == 200
    assert client.get(f"/categories/{category['category_id']}").status_code == 404


def test_delete_category_not_found_returns_404(client):
    resp = client.delete("/categories/999")

    assert resp.status_code == 404


def test_delete_category_with_products_returns_409(client, app):
    category = _create_category(client, "Apparel")
    with app.app_context():
        product = Product(
            category_id=category["category_id"],
            product_name="Hoodie",
            sku="HOODIE-1",
            price=285000,
            stock_quantity=10,
        )
        db.session.add(product)
        db.session.commit()

    resp = client.delete(f"/categories/{category['category_id']}")

    assert resp.status_code == 409
    assert "cannot be deleted" in resp.get_json()["error"]
