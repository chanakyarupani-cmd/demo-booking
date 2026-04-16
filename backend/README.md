# Backend API Documentation

## Setup Instructions

### 1. Install Dependencies
```bash
npm install
```

### 2. Setup Environment
Copy `.env.example` to `.env` and update the values:
```bash
cp .env.example .env
```

### 3. Setup Prisma
```bash
# Generate Prisma client
npm run prisma:generate

# Run migrations
npm run prisma:migrate
```

### 4. Start the Server
```bash
# Development mode (with hot reload)
npm run dev

# Production mode
npm start
```

---

## API Endpoints

### Base URL: `http://localhost:5000/api`

### Authentication
All endpoints (except `/health`) require a JWT token in the Authorization header:
```
Authorization: Bearer <your_jwt_token>
```

---

## Demo Request Endpoints

### 1. Create Demo Request
**POST** `/demos`

**Required Headers:**
```
Authorization: Bearer <token>
Content-Type: application/json
```

**Request Body:**
```json
{
  "productName": "FastTrade99",
  "companyName": "Acme Corp",
  "contactName": "John Doe",
  "contactEmail": "john@acme.com",
  "contactPhone": "+1-555-1234",
  "preferredDateTime": "2026-04-25T14:00:00Z",
  "demoType": "STANDARD"
}
```

**Response (201):**
```json
{
  "success": true,
  "message": "Demo request created successfully",
  "data": {
    "id": "clx1a2b3c4d5e6f7g8h9i0j1k",
    "productName": "FastTrade99",
    "status": "NEW",
    "contactName": "John Doe",
    "contactEmail": "john@acme.com",
    "preferredDateTime": "2026-04-25T14:00:00Z",
    "createdAt": "2026-04-12T10:00:00Z",
    "company": { ... },
    "salesRep": { ... },
    "techRep": null
  }
}
```

---

### 2. Get All Demos (with Filtering)
**GET** `/demos?status=SCHEDULED&productName=FastTrade99&page=1&limit=10`

**Query Parameters:**
- `status` (optional): Filter by demo status (NEW, SCHEDULED, CONFIRMED, COMPLETED, FOLLOWUP, CONVERTED, LOST)
- `productName` (optional): Filter by product
- `page` (optional, default: 1): Pagination page
- `limit` (optional, default: 10): Items per page

**Response (200):**
```json
{
  "success": true,
  "message": "Demos retrieved successfully",
  "data": [ ... ],
  "pagination": {
    "total": 42,
    "page": 1,
    "limit": 10,
    "pages": 5
  }
}
```

**Role-Based Filtering:**
- **SALES**: See only demos where they are assigned as `salesRep`
- **TECH**: See only demos where they are assigned as `techRep`
- **ADMIN/MANAGEMENT**: See all demos

---

### 3. Get Demo by ID
**GET** `/demos/:id`

**Response (200):**
```json
{
  "success": true,
  "message": "Demo retrieved successfully",
  "data": {
    "id": "clx1a2b3c4d5e6f7g8h9i0j1k",
    "productName": "FastTrade99",
    "contactName": "John Doe",
    "status": "SCHEDULED",
    "preferredDateTime": "2026-04-25T14:00:00Z",
    "meetingLink": "https://meet.google.com/clx1a2b3c4d5e6f7g8h9i0j1k-...",
    "notes": [ ... ],
    "actionItems": [ ... ],
    "featureRequests": [ ... ]
  }
}
```

---

### 4. Update Demo Status
**PATCH** `/demos/:id/status`

**Request Body:**
```json
{
  "status": "CONFIRMED"
}
```

**Valid Status Values:**
- NEW → SCHEDULED → CONFIRMED → COMPLETED → FOLLOWUP → CONVERTED/LOST

**Response (200):**
```json
{
  "success": true,
  "message": "Demo status updated successfully",
  "data": { ... }
}
```

**Note:** Auto-completion timestamp is set when status changes to COMPLETED, CONVERTED, or LOST.

---

### 5. Add Post-Demo Notes & Action Items
**POST** `/demos/:id/notes`

**Request Body:**
```json
{
  "painPoints": "Slow order processing, inventory management issues",
  "budgetSignals": "$50k-100k annually",
  "timeline": "3-month implementation",
  "generalNotes": "Client very interested in integration with QuickBooks",
  "actionItems": [
    {
      "title": "Send technical documentation",
      "description": "Send API docs and SDK",
      "ownerId": "user-id-123",
      "priority": "HIGH",
      "deadline": "2026-04-20T17:00:00Z"
    },
    {
      "title": "Schedule follow-up call",
      "ownerId": "user-id-456",
      "priority": "MEDIUM",
      "deadline": "2026-04-22T14:00:00Z"
    }
  ]
}
```

**Response (201):**
```json
{
  "success": true,
  "message": "Notes and action items added successfully",
  "data": {
    "note": {
      "id": "note-123",
      "demoRequestId": "demo-id",
      "painPoints": "Slow order processing...",
      "budgetSignals": "$50k-100k annually",
      "timeline": "3-month implementation",
      "generalNotes": "Client very interested..."
    },
    "actionItems": [
      {
        "id": "action-item-1",
        "title": "Send technical documentation",
        "priority": "HIGH",
        "status": "OPEN",
        "deadline": "2026-04-20T17:00:00Z",
        "owner": {
          "id": "user-id-123",
          "name": "Jane Smith",
          "email": "jane@company.com"
        }
      }
    ]
  }
}
```

---

### 6. Get Action Items for Demo
**GET** `/demos/:id/action-items?status=OPEN`

**Query Parameters:**
- `status` (optional): Filter by status (OPEN, IN_PROGRESS, COMPLETED, CANCELLED)

**Response (200):**
```json
{
  "success": true,
  "message": "Action items retrieved successfully",
  "data": [
    {
      "id": "action-item-1",
      "title": "Send technical documentation",
      "description": "Send API docs and SDK",
      "status": "OPEN",
      "priority": "HIGH",
      "deadline": "2026-04-20T17:00:00Z",
      "completedAt": null,
      "owner": {
        "id": "user-id-123",
        "name": "Jane Smith",
        "email": "jane@company.com"
      }
    }
  ]
}
```

---

### 7. Update Action Item
**PATCH** `/demos/:id/action-items/:actionItemId`

**Request Body:**
```json
{
  "status": "COMPLETED",
  "priority": "MEDIUM",
  "deadline": "2026-04-22T17:00:00Z"
}
```

**Response (200):**
```json
{
  "success": true,
  "message": "Action item updated successfully",
  "data": { ... }
}
```

---

## Error Responses

### 400 Bad Request
```json
{
  "success": false,
  "message": "Missing required fields"
}
```

### 401 Unauthorized
```json
{
  "success": false,
  "message": "No authentication token provided"
}
```

### 403 Forbidden
```json
{
  "success": false,
  "message": "Access denied. Required role: ADMIN or MANAGEMENT"
}
```

### 404 Not Found
```json
{
  "success": false,
  "message": "Demo request not found"
}
```

### 500 Internal Server Error
```json
{
  "success": false,
  "message": "Internal Server Error"
}
```

---

## Project Structure

```
backend/
├── controllers/
│   └── demoController.js        # Business logic for demo requests
├── middleware/
│   └── auth.js                  # JWT authentication & authorization
├── routes/
│   └── demoRoutes.js            # API route definitions
├── services/
│   └── meetingService.js        # Meeting link generation & email
├── utils/
│   ├── errorHandler.js          # Global error handling
│   └── jwtUtils.js              # JWT token utilities
├── .env.example                 # Environment variables template
├── package.json                 # Dependencies
└── server.js                    # Main server file
```

---

## Clean Code Architecture Highlights

✓ **Separation of Concerns**: Controllers, routes, middleware, and services are separated
✓ **Error Handling**: Centralized error handling with custom AppError class
✓ **Async/Await**: Using async error wrapper to avoid try-catch repetition
✓ **Role-Based Access Control**: Middleware for authentication and authorization
✓ **Prisma ORM**: Type-safe database queries
✓ **Environment Variables**: Secure configuration management
✓ **Consistent Response Format**: All endpoints follow standard response structure

---

## Next Steps

1. **User Authentication Routes** - Create login/register endpoints
2. **FeatureRequest Routes** - CRUD endpoints for feature requests
3. **Analytics Dashboard** - Aggregation queries for metrics
4. **Email Service** - Integration for sending notifications
5. **Meeting Integration** - Implement Google Meet / Zoom API integration
6. **Frontend Integration** - Build React/Next.js frontend
