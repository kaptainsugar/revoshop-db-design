# RevoShop Database Design

Skema database PostgreSQL untuk RevoShop (platform e-commerce). Mencakup data user, kategori produk, produk, pesanan, dan item-item di dalam pesanan.

## ERD

```mermaid
erDiagram
    USERS {
        int user_id PK
        string full_name
        string email UK
        string password_hash
        timestamp created_at
    }
    CATEGORIES {
        int category_id PK
        string category_name UK
        text description
        timestamp created_at
    }
    PRODUCTS {
        int product_id PK
        int category_id FK
        string product_name
        string sku UK
        numeric price
        int stock_quantity
        timestamp created_at
    }
    ORDERS {
        int order_id PK
        int user_id FK
        string order_status
        numeric total_amount
        timestamp ordered_at
    }
    ORDER_ITEMS {
        int order_item_id PK
        int order_id FK
        int product_id FK
        int quantity
        numeric unit_price
    }

    USERS ||--o{ ORDERS : places
    CATEGORIES ||--o{ PRODUCTS : groups
    ORDERS ||--o{ ORDER_ITEMS : contains
    PRODUCTS ||--o{ ORDER_ITEMS : "appears in"
```

`order_items` is the many-to-many join between `orders` and `products`
(one order can contain many products; a product can appear in many orders),
with its own surrogate key `order_item_id` plus a `UNIQUE (order_id, product_id)`
constraint so the same product can't be duplicated within one order.

## Struktur Repository

- `schema.sql` = Definisi seluruh tabel (`users`, `categories`, `products`, `orders`, `order_items`), tipe data, Primary Key, dan Foreign Key.
- `seed.sql` = Data sampel awal untuk mengisi seluruh tabel.
- `queries.sql` = Kumpulan query untuk menguji data dan relasi antar tabel.
- `.gitignore` = Daftar file/folder yang diabaikan oleh Git.

## Prasyarat

- **PostgreSQL** (versi 14 atau lebih baru)
- **pgAdmin 4** (atau `psql` CLI)

## Cara Setup & Menjalankan Database Secara Lokal

### 1. Clone Repository
```bash
git clone https://github.com/kaptainsugar/revoshop-db-design.git
cd revoshop-db-design
```
### 2. Buat Database di pgAdmin
Buka pgAdmin → klik kanan **Databases** → **Create** → **Database** → beri nama `revoshop_db`

### 3. Jalankan Schema & Seed Data
```bash
psql -U postgres -d revoshop_db -f schema.sql
psql -U postgres -d revoshop_db -f seed.sql
```

### 4. Jalankan Query Pengujian
```bash
psql -U postgres -d revoshop_db -f queries.sql
```

---

# Checkpoint 2 — Flask & SQLAlchemy Layer

Module 1 · Backend Development — Checkpoint 2 of 3. Builds on the schema
above with a Flask application layer: SQLAlchemy models for every table,
Flask-Migrate migration history, and two sets of routes (hardcoded
warm-up routes, and DB-backed User routes).

## What this checkpoint covers

- A minimal Flask app with **hardcoded** product routes (warm-up, no DB).
- SQLAlchemy connected to `revoshop_db`, with every table from the ERD
  above represented as a model (`app/models/`).
- Register (POST) / retrieve (GET) routes for `User`, backed by the
  real database.
- A migration that adds a `role` column to `User` **after** the initial
  migration (not baked into it), demonstrating `flask db migrate` →
  `flask db upgrade`.
- `order_items` modeled as a many-to-many **association table** via
  `db.Table()` — same table as above (`order_item_id` PK,
  `UNIQUE(order_id, product_id)`), just expressed in SQLAlchemy.

Full CRUD for every module is **not** in scope here — that's Checkpoint 3.

> **Superseded in Checkpoint 3:** `app/routes/products_demo.py` (the
> hardcoded warm-up routes mentioned below) was removed and replaced by
> the real, database-backed `app/routes/products.py` — see the
> Checkpoint 3 section further down.

> Note on naming: the Checkpoint 2 brief describes the user-identifying
> field as `username`. Since Checkpoint 1 already defined this table with
> `full_name`, that's the field kept in the model and routes below, rather
> than introducing a second, redundant name column.

## Project structure (added in this checkpoint)

```
app/
├── __init__.py          # app factory, blueprint registration
├── config.py            # Config class, reads SQLALCHEMY_DATABASE_URI from .env
├── extensions.py        # db, migrate instances (avoids circular imports)
├── models/
│   ├── associations.py  # order_items db.Table()
│   ├── category.py
│   ├── product.py
│   ├── user.py
│   └── order.py
└── routes/
    ├── products_demo.py  # GET /products, GET /products/<id> (hardcoded)
    └── users.py          # POST /users/register, GET /users/<id> (DB-backed)
migrations/                # Flask-Migrate / Alembic history
seed.py                     # Python version of seed.sql, with fixes applied + M2M demo
evidence/                   # local test evidence for this checkpoint's submission
requirements.txt
.env.example
run.py
```

## Setup & run locally

```bash
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env
# edit .env if your Postgres user/password/host/db name differ

# create the database (once), e.g. via pgAdmin or:
# createdb revoshop_db

# apply all migrations (creates users, categories, products, orders, order_items
# AND the role column, in the same two-step history described below)
export FLASK_APP=run.py           # Windows (PowerShell): $env:FLASK_APP="run.py"
flask db upgrade

# optional: load sample data (same catalog as seed.sql, with fixes applied)
python seed.py

# run the app
flask run
```

The API is then available at `http://127.0.0.1:5000`.

## Endpoints

| Method | Path                  | Source      | Description                                       |
|--------|-----------------------|-------------|-----------------------------------------------------|
| GET    | `/products`           | hardcoded   | List all hardcoded products as JSON                  |
| GET    | `/products/<id>`      | hardcoded   | Get one hardcoded product by id, or 404               |
| POST   | `/users/register`     | database    | Create a `User` (`full_name`, `email`, `password`) — *path changed to `POST /users` in Checkpoint 3, see below* |
| GET    | `/users/<id>`         | database    | Get a `User` by id, or 404 if not found               |

## Migrations

Two migrations make up the history for this checkpoint:

1. **Initial schema** — creates `users`, `categories`, `products`, `orders`,
   and `order_items`, matching `schema.sql` column-for-column.
2. **Add `role` column to `User`** — generated and applied *after* the
   initial migration, with `server_default='customer'` so existing rows
   are not broken. Verified in `evidence/screenshot_db_users_schema.png`.

To reproduce the same two-step history from scratch:

```bash
flask db init
flask db migrate -m "Initial schema matching Checkpoint 1: users, categories, products, orders, order_items"
flask db upgrade
# ... add the role column to app/models/user.py ...
flask db migrate -m "Add role column to User"
flask db upgrade
```

## Local demo evidence (`evidence/`)

Since this checkpoint stays local (deployment is Checkpoint 3), the
`evidence/` folder contains the local verification the brief asks for:

- `screenshot_products_api.png` — `GET /products` and `GET /products/<id>`
  returning hardcoded JSON via `jsonify()`, including the not-found case.
- `screenshot_users_api.png` — `POST /users/register` creating a user,
  `GET /users/<id>` retrieving it, the not-found case, and the duplicate-email
  `409` case.
- `screenshot_db_users_schema.png` — `psql \d users`, showing the `role`
  column with its default, after the second migration.
- `screenshot_db_order_items.png` — `order_items` table structure and data,
  showing orders linked to multiple products (many-to-many).
- Matching raw text output: `products_demo.txt`, `users_routes.txt`,
  `pgadmin_users_schema.txt`, `pgadmin_order_items_schema.txt`,
  `pgadmin_order_items_data.txt`.

> These are terminal/`psql`-based (rendered as images), not literal
> Postman/pgAdmin GUI screenshots — the underlying requests, responses, and
> database state are real and reproducible with the commands above. If your
> mentor wants a literal Postman/pgAdmin screenshot, re-run the same `curl`
> calls in Postman and open these same tables in pgAdmin; both will show the
> identical data captured here.

---

# Checkpoint 3 — Full API + Quality Assurance

Module 1 · Backend Development — Checkpoint 3 of 3 (final). Completes the
Flask layer from Checkpoint 2 into a full REST API with every CRUD module,
login, validation, a delete-safety guard, automated tests, and config
fully moved into `.env`.

## What this checkpoint adds

- **Auth** — `POST /auth/login`, checking email/password against the
  stored hash (no session/token auth in this module — see note below).
- **Products** — real, database-backed CRUD (`app/routes/products.py`),
  replacing the Checkpoint 2 hardcoded demo routes entirely. Includes
  validation and a delete guard: a product can't be deleted while it's
  attached to any order that isn't `cancelled`.
- **Categories** — full CRUD (`app/routes/categories.py`), including a
  delete guard (can't delete a category that still has products).
- **Orders** — full CRUD (`app/routes/orders.py`): placing an order prices
  each line item at the product's *current* price, decrements stock,
  and computes `total_amount` server-side; `GET /orders` lists only the
  given user's orders; `GET /orders/<id>` returns the order with its
  line items and full product details; `PUT /orders/<id>` updates status.
- **Tests** — `tests/` has a full pytest suite for the Category endpoints
  (happy path + error cases for all 5 operations), run against an
  in-memory SQLite DB so it never touches your real local Postgres data.
- **Config** — `FLASK_DEBUG` moved out of `run.py` into `.env`, alongside
  the database URL and secret key that were already env-driven since
  Checkpoint 2.

> **Note on "logged-in user":** this module doesn't cover session/token
> auth (JWT is optional/exploratory only). `POST /orders` and `GET /orders`
> take `user_id` in the request body/query params instead, the same
> pattern already used for every other POST/PUT endpoint.

## Project structure (added in this checkpoint)

```
app/
└── routes/
    ├── auth.py        # POST /auth/login
    ├── categories.py  # full CRUD + delete guard
    ├── orders.py      # full CRUD, pricing + stock logic
    ├── products.py     # full CRUD + delete guard (replaces products_demo.py)
    └── users.py        # POST /users (brief's exact path, was /users/register)
tests/
├── conftest.py        # app/client fixtures, in-memory SQLite per test
└── test_categories.py # 13 cases: happy path + error cases, all 5 operations
```

## Setup & run locally

Same steps as Checkpoint 2 (see above) — `pip install -r requirements.txt`,
copy `.env.example` to `.env`, `flask db upgrade`, `flask run`. Nothing new
to install beyond `pytest`, which is now in `requirements.txt`.

Run the test suite with:

```bash
pytest -v
```

## Endpoints (Checkpoint 3 — full set)

| Method | Path                | Description                                            |
|--------|---------------------|----------------------------------------------------------|
| POST   | `/users`            | Register a new user                                       |
| POST   | `/auth/login`       | Log in (email + password)                                  |
| GET    | `/users/<id>`       | Get a user by id                                            |
| POST   | `/products`         | Create a product                                             |
| GET    | `/products`         | List all products                                              |
| GET    | `/products/<id>`    | Get a product by id                                              |
| PUT    | `/products/<id>`    | Update a product                                                   |
| DELETE | `/products/<id>`    | Delete a product (blocked if it has active orders)                  |
| POST   | `/categories`       | Create a category                                                     |
| GET    | `/categories`       | List all categories                                                     |
| GET    | `/categories/<id>`  | Get a category, with its products                                        |
| PUT    | `/categories/<id>`  | Update a category                                                          |
| DELETE | `/categories/<id>`  | Delete a category (blocked if it still has products)                       |
| POST   | `/orders`           | Place a new order (`user_id` + `items: [{product_id, quantity}]`)            |
| GET    | `/orders?user_id=`  | List all orders for that user                                                 |
| GET    | `/orders/<id>`      | View an order with its line items and product details                          |
| PUT    | `/orders/<id>`      | Update order status (`pending`/`paid`/`shipped`/`completed`/`cancelled`)         |
| DELETE | `/orders/<id>`      | Delete an order                                                                   |

## Features implemented

- Full CRUD for products, categories, and orders.
- The many-to-many relationship between orders and products, through
  `order_items`, including per-line `quantity` and the `unit_price`
  captured at order time (so later price changes don't rewrite history).
- Data validation on every write endpoint (required fields, type checks,
  foreign-key existence, uniqueness).
- Error handling with try/except-equivalent guards returning meaningful
  JSON errors and the correct HTTP status code (400/404/409) rather than
  letting exceptions bubble up as a raw 500.
- The deletion guard: a product can't be deleted while linked to an
  active (non-cancelled) order; a category can't be deleted while it
  still has products.

## Technologies used

Flask, SQLAlchemy (Flask-SQLAlchemy), Flask-Migrate, PostgreSQL, pgAdmin,
pytest, python-dotenv.

## Postman + pgAdmin evidence for this checkpoint

> ⚠️ **To-do for you, not Claude:** your Checkpoint 2 mentor feedback
> specifically asked for *real* Postman/pgAdmin screenshots this time,
> not script-rendered ones. Once you've run `flask run` locally against
> your real Postgres DB, capture and drop into `evidence/`:
> - Postman requests for GET, POST, PUT, and DELETE (pick one module,
>   e.g. Products, and show all four against your running local server).
> - A pgAdmin screenshot of the local tables after a few of those
>   requests, so the data visibly matches what Postman shows.
