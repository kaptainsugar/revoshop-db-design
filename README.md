# RevoShop Backend

RevoShop is a small e-commerce backend built as part of my RevoU Backend
Development module. It started as a PostgreSQL database design and grew
into a full Flask REST API with user accounts, products, categories, and
orders.

## Entity Relationship Diagram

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

`order_items` sits between orders and products (one order can hold many
products, and a product can show up in many orders). It has its own id
(`order_item_id`) and a unique constraint on `(order_id, product_id)` so
the same product can't be added twice to the same order.

## Project structure

```
app/
├── __init__.py          # creates the Flask app, registers all routes
├── config.py            # reads settings from .env
├── extensions.py         # db and migrate objects
├── models/               # one file per table (User, Product, Category, Order)
└── routes/
    ├── auth.py           # login
    ├── users.py          # register + get user
    ├── products.py       # product CRUD
    ├── categories.py     # category CRUD
    └── orders.py         # order CRUD
migrations/               # Flask-Migrate history
tests/                    # pytest tests for the Category endpoints
evidence/                 # screenshots used for grading
schema.sql / seed.sql     # original raw SQL database design
requirements.txt
.env.example
run.py
```

## Requirements

- Python 3.10+
- PostgreSQL (14 or newer) with pgAdmin, or the `psql` CLI
- Postman (for manual testing)

## Setting it up

```bash
git clone https://github.com/kaptainsugar/revoshop-db-design.git
cd revoshop-db-design

python -m venv venv
venv\Scripts\activate        # Mac/Linux: source venv/bin/activate
pip install -r requirements.txt

copy .env.example .env       # Mac/Linux: cp .env.example .env
```

Open `.env` and put in your own Postgres password:

```
SQLALCHEMY_DATABASE_URI=postgresql://postgres:YOUR_PASSWORD@localhost:5432/revoshop_db
```

Create an empty database called `revoshop_db` in pgAdmin, then apply the
migrations:

```bash
flask db upgrade
```

Start the server:

```bash
flask run
```

The API runs at `http://127.0.0.1:5000`.

## Endpoints

| Method | Path | What it does |
|---|---|---|
| POST | `/users` | Register a new user |
| GET | `/users/<id>` | Get a user by id |
| POST | `/auth/login` | Log in with email + password |
| GET | `/products` | List all products |
| GET | `/products/<id>` | Get one product |
| POST | `/products` | Create a product |
| PUT | `/products/<id>` | Update a product |
| DELETE | `/products/<id>` | Delete a product (blocked if it's in an active order) |
| GET | `/categories` | List all categories |
| GET | `/categories/<id>` | Get a category with its products |
| POST | `/categories` | Create a category |
| PUT | `/categories/<id>` | Update a category |
| DELETE | `/categories/<id>` | Delete a category (blocked if it still has products) |
| GET | `/orders?user_id=<id>` | List a user's orders |
| GET | `/orders/<id>` | Get one order with its items |
| POST | `/orders` | Place an order (`user_id` + a list of `{product_id, quantity}`) |
| PUT | `/orders/<id>` | Update an order's status |
| DELETE | `/orders/<id>` | Delete an order |

There's no login session/token in this module (that's optional/out of
scope for now), so `/orders` takes `user_id` directly as a parameter
instead of reading it from a logged-in session.

## What the API does

- Full CRUD for users, products, categories, and orders.
- Placing an order locks in the product's price at that moment and
  lowers its stock, so a later price change doesn't rewrite old orders.
- Input validation on every write (missing fields, bad types, foreign
  keys that don't exist, duplicate SKUs/emails/category names).
- A product can't be deleted while it's attached to an order that isn't
  cancelled. A category can't be deleted while it still has products.
  Both return a `409` with a clear error message instead of just failing.

## Testing

Automated tests cover the Category endpoints (happy path and error
cases for all five operations), run against an in-memory SQLite
database so they don't touch your local Postgres data:

```bash
pytest -v
```

Everything else was tested manually with Postman against the running
local server, and with pgAdmin to check the database state. Screenshots
are in `evidence/`.

## Tech stack

Flask, Flask-SQLAlchemy, Flask-Migrate, PostgreSQL, pgAdmin, pytest,
python-dotenv.

## Database setup (original schema)

If you just want the raw SQL schema without the Flask layer:

```bash
psql -U postgres -d revoshop_db -f schema.sql
psql -U postgres -d revoshop_db -f seed.sql
psql -U postgres -d revoshop_db -f queries.sql
```

`schema.sql` has the table definitions, `seed.sql` has sample data, and
`queries.sql` has some test queries against the relationships.
