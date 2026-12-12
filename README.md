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
