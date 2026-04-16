# Quick Start Guide - Python Backend

## 30 Seconds to Running Backend

### Step 1: Setup (2 minutes)
```bash
# Navigate to backend
cd backend

# Create & activate virtual environment
python -m venv venv
source venv/bin/activate  # macOS/Linux OR venv\Scripts\activate (Windows)

# Install dependencies
pip install -r requirements.txt
```

### Step 2: Database (1 minute)
```bash
# Copy .env.example to .env and update DATABASE_URL (if needed)
cp .env.example .env

# Setup Prisma
prisma generate
prisma migrate dev --name init
```

### Step 3: Run Server (0 seconds - automatic!)
```bash
# Development mode with auto-reload
uvicorn main:app --reload --port 5000
```

🎉 **Server running on http://localhost:5000**

---

## First API Call

### 1. Register User
```bash
curl -X POST http://localhost:5000/users/register \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John Doe",
    "email": "john@company.com",
    "password": "password123",
    "role": "SALES"
  }'
```

### 2. Login
```bash
curl -X POST http://localhost:5000/users/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john@company.com",
    "password": "password123"
  }'
```

Copy the `token` from response.

### 3. Create Demo Request
```bash
curl -X POST http://localhost:5000/demos \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -H "Content-Type: application/json" \
  -d '{
    "product_name": "FastTrade99",
    "company_name": "Acme Corp",
    "contact_name": "Jane Smith",
    "contact_email": "jane@acmecorp.com",
    "preferred_datetime": "2026-04-25T14:00:00Z",
    "demo_type": "STANDARD"
  }'
```

---

## Available Endpoints

### Users (7 endpoints)
- `POST /users/register` - Register
- `POST /users/login` - Login
- `GET /users/me` - Current user
- `PATCH /users/me` - Update profile
- `PATCH /users/me/change-password` - Change password
- `GET /users` - List users (admin)
- `PATCH /users/{id}` - Update user (admin)

### Demos (7 endpoints)
- `POST /demos` - Create demo
- `GET /demos` - List demos
- `GET /demos/{id}` - Get demo
- `PATCH /demos/{id}/status` - Update status
- `POST /demos/{id}/notes` - Add notes
- `GET /demos/{id}/action-items` - Get action items
- `PATCH /demos/{id}/action-items/{itemId}` - Update action item

### Feature Requests (7 endpoints)
- `POST /feature-requests` - Create
- `GET /feature-requests` - List
- `GET /feature-requests/product/{name}` - By product
- `GET /feature-requests/{id}` - Get single
- `PATCH /feature-requests/{id}` - Update
- `PATCH /feature-requests/{id}/assign` - Assign
- `DELETE /feature-requests/{id}` - Delete

### Analytics (8 endpoints)
- `GET /analytics/dashboard/overview` - Dashboard
- `GET /analytics/demos` - Demo analytics
- `GET /analytics/products/performance` - Product metrics
- `GET /analytics/sales-reps/performance` - Sales metrics
- `GET /analytics/companies/activity` - Company activity
- `GET /analytics/action-items` - Action items
- `GET /analytics/feature-requests` - Feature requests
- `GET /analytics/timeline` - Timeline trends

---

## Interactive API Docs

When server is running, visit:
- **Swagger UI:** http://localhost:5000/docs
- **ReDoc:** http://localhost:5000/redoc

You can test all endpoints directly from the browser!

---

## Troubleshooting

### Module Not Found Error
```bash
# Reinstall dependencies
pip install -r requirements.txt
```

### Database Connection Error
1. Verify PostgreSQL is running
2. Update `DATABASE_URL` in `.env`
3. Check username/password

### Prisma Migration Error
```bash
# Regenerate Prisma client
prisma generate

# Or reset database (WARNING: deletes all data!)
prisma migrate reset
```

### Port Already in Use
```bash
# Use different port
uvicorn main:app --reload --port 5001
```

---

## Environment Variables

Key settings in `.env`:

```env
PORT=5000
ENVIRONMENT=development
DATABASE_URL=postgresql://user:password@localhost:5432/demo_booking_platform
JWT_SECRET=your-secret-key
JWT_EXPIRE=7d
FRONTEND_URL=http://localhost:3000
```

---

## File Structure

```
backend/
├── main.py              ← Server entry point
├── config.py            ← Settings
├── requirements.txt     ← Dependencies
├── .env                 ← Environment (create from .env.example)
├── controllers/         ← Business logic
├── routes/             ← API endpoints
├── middleware/         ← Auth & middleware
├── services/           ← External services
├── utils/              ← Helpers
└── prisma/             ← Database schema
```

---

## Production Deployment

```bash
# Run with multiple workers
uvicorn main:app --host 0.0.0.0 --port 5000 --workers 4

# Or use Gunicorn
gunicorn -w 4 -k uvicorn.workers.UvicornWorker main:app --bind 0.0.0.0:5000
```

---

## Next: Frontend

Once backend is running, build the Next.js frontend in `../frontend/`

```bash
# Still coming next!
```

---

## Commands Cheat Sheet

```bash
# Activate virtual environment
source venv/bin/activate

# Install packages
pip install -r requirements.txt

# Prisma commands
prisma generate        # Generate client
prisma migrate dev     # Create migration
prisma studio        # View database GUI

# Run server
uvicorn main:app --reload --port 5000

# Deactivate environment
deactivate
```

---

**Questions?** Check [PYTHON_README.md](./PYTHON_README.md) or [API_DOCUMENTATION.md](./API_DOCUMENTATION.md)
