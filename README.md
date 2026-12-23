# Campus Opportunity Hub

Frontend: HTML, CSS, JavaScript. Backend: Flask (REST API, JSON). Tanpa database.

## Menjalankan (Windows PowerShell)

    cd backend
    python -m venv .venv
    .\.venv\Scripts\python -m pip install -r requirements.txt
    .\.venv\Scripts\python app.py

Buka http://127.0.0.1:5000

## Endpoint
- GET /api/opportunities?q=&category=
- GET /api/opportunities/{id}
- GET /api/categories
