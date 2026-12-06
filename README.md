# Marketplace App (Application A)

## Students
- **My student ID:** 73202
- **Partner's student ID:** 73171

## Description
A small online marketplace built with Flask. It lets users manage their own products (create, read, update, delete) and also displays products from a partner supplier application, retrieved through the partner's REST API. Local and external data are shown in two separate sections with clear source badges. If the partner API is unavailable, the local features keep working and a warning is shown.

## Links
- **My deployed app:** https://marketplace-app-m928.onrender.com
- **Partner's deployed app:** TODO
- **Partner's GitHub repository:** TODO (his repo for this assignment)
- **My GitHub repository:** https://github.com/bairus0308-star/marketplace-app

## Architecture

```mermaid
flowchart LR
    B[Browser] --> A[App A: Flask on Render]
    A --> DA[(Neon Postgres - App A)]
    A -- "GET /api/products (REST/JSON)" --> P[App B: Partner app]
    P --> DB[(Partner database)]
    P -- "GET /api/... (REST/JSON)" --> A
```

The browser talks only to its own backend. Each backend calls the other application's REST API. No application accesses the other's database.

## Tech stack
Python 3.11, Flask, Flask-SQLAlchemy, PostgreSQL (Neon) in production, SQLite locally, Requests, Gunicorn, hosted on Render.

## REST API

Base URL: `https://marketplace-app-m928.onrender.com`

The API returns **only this application's own products**.

### Product JSON
```json
{
  "id": 1,
  "name": "Mechanical Keyboard",
  "description": "75% layout",
  "price": 89.99,
  "currency": "EUR",
  "stock": 14
}
```

### List products
`GET /api/products` returns `200`
```json
[
  {"id": 1, "name": "Mechanical Keyboard", "description": "75% layout", "price": 89.99, "currency": "EUR", "stock": 14},
  {"id": 2, "name": "USB-C Hub", "description": "7-in-1", "price": 34.5, "currency": "EUR", "stock": 40}
]
```

### Get one product
`GET /api/products/1` returns `200` with the product, or `404`:
```json
{"error": "Product not found"}
```

### Create product
`POST /api/products`
```json
{"name": "Webcam", "description": "1080p", "price": 49.9, "currency": "EUR", "stock": 10}
```
Returns `201` with the created product, or `400` `{"error": "name and price are required"}`.

### Update product
`PUT /api/products/1` with any fields to change, e.g. `{"price": 79.99}`. Returns `200` with the updated product, or `404`.

### Delete product
`DELETE /api/products/1` returns `200` `{"message": "Deleted"}`, or `404`.

### External products (used by the web UI)
`GET /api/external-products` calls the partner's API from the backend.
```json
{"available": true, "products": [ ... ]}
```
If the partner is unreachable: `{"available": false, "products": []}`.

### Example with curl
```bash
curl https://marketplace-app-m928.onrender.com/api/products
curl -X POST https://marketplace-app-m928.onrender.com/api/products \
  -H "Content-Type: application/json" \
  -d '{"name":"Webcam","price":49.9,"stock":10}'
```

## Run locally
```bash
git clone https://github.com/bairus0308-star/marketplace-app.git
cd marketplace-app
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export PARTNER_API_URL=https://PARTNER-URL   # optional
python app.py
```
Open http://127.0.0.1:5000. Without `DATABASE_URL`, a local SQLite database is used.

### Environment variables
| Variable | Purpose |
|---|---|
| `DATABASE_URL` | Postgres connection string (production). Defaults to SQLite. |
| `PARTNER_API_URL` | Base URL of the partner application. |

## Screenshots

### Partner API unavailable (local products still work)
![Partner API down](screenshots/partner-down.png)

### Local and external products together
TODO: add after the partner's API is connected.
<!-- ![Local and external](screenshots/both.png) -->