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
| POST   | `/users/register`     | database    | Create a `User` (`full_name`, `email`, `password`)    |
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
