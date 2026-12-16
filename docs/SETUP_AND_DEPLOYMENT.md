# Setup and Deployment

## Option A: Local Development (SQLite)
1. **Backend:**
   ```bash
   cd backend
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   alembic upgrade head
   python -m app.etl.run_all
   uvicorn app.main:app --reload --port 8000
   ```
2. **Frontend:**
   ```bash
   cd frontend
   npm install
   npm run dev
   ```
   Open `http://localhost:5173`.

## Option B: Docker Compose (PostgreSQL 16 + PostGIS 3.4)
```bash
docker compose up --build
```
- Backend API & Swagger: `http://localhost:8000/docs`
- Frontend: `http://localhost:5173`

## Automated Tests
```bash
cd backend && pytest -v
cd frontend && npm run build
```
