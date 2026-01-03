# QUICK START - Manual Setup

## 1. Install Python
Download from: https://www.python.org/downloads/windows/
✅ Check "Add Python to PATH"

## 2. Install Dependencies
```bash
cd backend
pip install fastapi uvicorn sqlalchemy psycopg2-binary python-jose python-dotenv pydantic-settings
```

## 3. Create .env file
```bash
cd backend
copy .env.example .env
```

## 4. Start Server
```bash
cd backend
python main.py
```

## 5. Test
Open: http://localhost:8000/api/docs

## For Championship Demo (No Local Setup Needed):
Deploy directly to production:
1. Push code to GitHub
2. Deploy backend to Render
3. Deploy frontend to Vercel
4. Use production URLs for demo