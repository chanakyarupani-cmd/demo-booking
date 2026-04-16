# Backend - FastAPI (Python)

Complete backend API for the Product Demo Booking & Tracking Platform built with FastAPI and Prisma ORM.

## Setup Instructions

### 1. Prerequisites
- Python 3.9 or higher
- PostgreSQL database
- pip (Python package manager)

### 2. Create Virtual Environment
```bash
# On Windows
python -m venv venv
venv\Scripts\activate

# On macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Setup Environment
```bash
# Copy example environment file
cp .env.example .env

# Edit .env with your database credentials and settings
# Edit the DATABASE_URL especially - it should point to your PostgreSQL database
```

### 5. Setup Prisma
```bash
# Generate Prisma client
prisma generate

# Create database and run migrations
prisma migrate dev --name init

# (Optional) View database with Prisma Studio
prisma studio
```

### 6. Run the Server

**Development mode (with auto-reload):**
```bash
uvicorn main:app --reload --port 5000
```

**Production mode:**
```bash
uvicorn main:app --host 0.0.0.0 --port 5000 --workers 4
```

The server will start on `http://localhost:5000`

---

## Project Structure

```
backend/
├── controllers/
│   ├── userController.py           # User management logic
│   ├── demoController.py           # Demo booking logic
│   ├── featureRequestController.py # Feature request logic
│   └── analyticsController.py      # Analytics & reporting
├── routes/
│   ├── userRoutes.py               # User endpoints
│   ├── demoRoutes.py               # Demo endpoints
│   ├── featureRequestRoutes.py     # Feature request endpoints
│   └── analyticsRoutes.py          # Analytics endpoints
├── middleware/
│   └── auth.py                     # JWT authentication & authorization
├── services/
│   └── meetingService.py           # Meeting link generation
├── utils/
│   ├── errorHandler.py             # Error handling
│   └── jwtUtils.py                 # JWT utilities
├── prisma/
│   └── schema.prisma               # Database schema
├── config.py                       # Configuration settings
├── main.py                         # FastAPI application entry point
├── .env.example                    # Environment variables template
├── requirements.txt                # Python dependencies
└── README.md                       # This file
```

---

## Dependencies

| Package | Purpose |
|---------|---------|
| **fastapi** | Web framework |
| **uvicorn** | ASGI server |
| **prisma** | ORM for database |
| **python-dotenv** | Environment variables |
| **PyJWT** | JWT token handling |
| **bcrypt** | Password hashing |
| **pydantic** | Data validation |
| **python-jose** | JWT implementation |

---

## API Endpoints

All endpoints are documented in [API_DOCUMENTATION.md](./API_DOCUMENTATION.md)

### Authentication Endpoints
- `POST /users/register` - Register new user
- `POST /users/login` - Login user
- `GET /users/me` - Get current user
- `PATCH /users/me` - Update profile
- `PATCH /users/me/change-password` - Change password

### Demo Management
- `POST /demos` - Create demo request
- `GET /demos` - Get all demos
- `GET /demos/{id}` - Get demo details
- `PATCH /demos/{id}/status` - Update status
- `POST /demos/{id}/notes` - Add notes & action items

### Feature Requests
- `POST /feature-requests` - Create request
- `GET /feature-requests` - List requests
- `PATCH /feature-requests/{id}` - Update request
- `DELETE /feature-requests/{id}` - Delete request

### Analytics
- `GET /analytics/dashboard/overview` - Dashboard metrics
- `GET /analytics/demos` - Demo analytics
- `GET /analytics/products/performance` - Product performance
- `GET /analytics/sales-reps/performance` - Sales metrics
- And more...

---

## Authentication

JWT tokens are used for authentication. Include the token in all protected endpoints:

```
Authorization: Bearer <your_jwt_token>
```

**Default token expiration:** 7 days (configurable in .env)

---

## Database

Using **PostgreSQL** with **Prisma ORM**.

### Connection String Format
```
postgresql://username:password@localhost:5432/database_name
```

### Create User & Database (if needed)
```sql
-- Connect to PostgreSQL
psql -U postgres

-- Create database
CREATE DATABASE demo_booking_platform;

-- Create user (if it doesn't exist)
CREATE USER demo_user WITH PASSWORD 'secure_password';

-- Grant privileges
ALTER ROLE demo_user CREATEDB;
GRANT ALL PRIVILEGES ON DATABASE demo_booking_platform TO demo_user;

-- Connect to the new database
\c demo_booking_platform

-- Grant schema privileges
GRANT ALL ON SCHEMA public TO demo_user;
```

---

## Environment Variables

Key variables in `.env`:

```env
# Server
PORT=5000
ENVIRONMENT=development

# Database
DATABASE_URL=postgresql://user:password@localhost:5432/demo_booking_database

# JWT
JWT_SECRET=your-secret-key-change-in-production
JWT_EXPIRE=7d

# URLs
API_BASE_URL=http://localhost:5000
FRONTEND_URL=http://localhost:3000

# Meeting Services (optional)
MEETING_PROVIDER=google_meet
GOOGLE_MEET_API_KEY=your-api-key
ZOOM_API_KEY=your-api-key
```

---

## Development

### Adding a New Endpoint

1. Create controller function in `controllers/`
2. Create request/response models (Pydantic BaseModel)
3. Add route in `routes/`
4. Include router in `main.py`

Example:

**Controller (`controllers/myController.py`):**
```python
async def get_my_data(user_id: str) -> dict:
    data = await prisma.mymodel.find_unique(where={"id": user_id})
    return {"success": True, "data": data}
```

**Route (`routes/myRoutes.py`):**
```python
@router.get("/{id}")
async def get_data(id: str, user: dict = Depends(authenticate)):
    return await myController.get_my_data(id)
```

---

## Error Handling

All errors return consistent JSON format:

```json
{
  "success": false,
  "message": "Error description",
  "stack": "Stack trace (development only)"
}
```

Common status codes:
- **200** - OK
- **201** - Created
- **400** - Bad Request
- **401** - Unauthorized
- **403** - Forbidden
- **404** - Not Found
- **500** - Internal Server Error

---

## Testing

Use **Postman** or **curl** to test endpoints:

```bash
# Health check
curl http://localhost:5000/health

# Register
curl -X POST http://localhost:5000/users/register \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John Doe",
    "email": "john@test.com",
    "password": "password123"
  }'

# Login
curl -X POST http://localhost:5000/users/login \
  -H "Content-Type: application/json" \
  -d '{"email": "john@test.com", "password": "password123"}'
```

---

## Troubleshooting

### Database Connection Error
- Verify PostgreSQL is running
- Check DATABASE_URL in .env
- Ensure database exists and user has permissions

### Prisma Migration Error
```bash
# Reset database (development only - deletes all data!)
prisma migrate reset

# Push schema without migration
prisma db push
```

### Module Not Found
```bash
# Reinstall dependencies
pip install -r requirements.txt

# Regenerate Prisma client
prisma generate
```

---

## Deployment

### Production Checklist
- [ ] Set `ENVIRONMENT=production` in .env
- [ ] Update `JWT_SECRET` to a strong random value
- [ ] Use PostgreSQL with strong credentials
- [ ] Enable HTTPS (use reverse proxy like Nginx)
- [ ] Set `FRONTEND_URL` to actual domain
- [ ] Run with multiple workers: `uvicorn main:app --workers 4`

### Docker Deployment (Optional)
```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "5000"]
```

---

## Support & Documentation

See [API_DOCUMENTATION.md](./API_DOCUMENTATION.md) for complete API reference and examples.

---

**Stack**: FastAPI • Python 3.9+ • PostgreSQL • Prisma ORM • JWT Auth
