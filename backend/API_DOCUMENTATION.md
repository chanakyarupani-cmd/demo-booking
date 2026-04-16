# Complete Backend API Documentation

## Table of Contents
1. [Setup](#setup)
2. [Authentication Endpoints](#authentication-endpoints)
3. [User Management Endpoints](#user-management-endpoints)
4. [Demo Request Endpoints](#demo-request-endpoints)
5. [Feature Request Endpoints](#feature-request-endpoints)
6. [Analytics Endpoints](#analytics-endpoints)
7. [Error Responses](#error-responses)

---

## Setup

### Installation & Running

```bash
# Install dependencies
npm install

# Setup environment
cp .env.example .env

# Setup Prisma
npm run prisma:generate
npm run prisma:migrate

# Start server
npm run dev
```

### Authentication
All endpoints (except `/api/users/register` and `/api/users/login`) require a JWT token:
```
Authorization: Bearer <your_jwt_token>
```

---

## Authentication Endpoints

### 1. Register
**POST** `/api/users/register`

**Request Body:**
```json
{
  "name": "John Doe",
  "email": "john@company.com",
  "password": "securePassword123",
  "role": "SALES",
  "department": "Sales Team"
}
```

**Response (201):**
```json
{
  "success": true,
  "message": "User registered successfully",
  "data": {
    "user": {
      "id": "user-123",
      "name": "John Doe",
      "email": "john@company.com",
      "role": "SALES",
      "department": "Sales Team",
      "isActive": true,
      "createdAt": "2026-04-12T10:00:00Z"
    },
    "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
  }
}
```

---

### 2. Login
**POST** `/api/users/login`

**Request Body:**
```json
{
  "email": "john@company.com",
  "password": "securePassword123"
}
```

**Response (200):**
```json
{
  "success": true,
  "message": "Login successful",
  "data": {
    "user": { ... },
    "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
  }
}
```

---

## User Management Endpoints

### 3. Get Current User
**GET** `/api/users/me`

**Headers:**
```
Authorization: Bearer <token>
```

**Response (200):**
```json
{
  "success": true,
  "message": "User retrieved successfully",
  "data": {
    "id": "user-123",
    "name": "John Doe",
    "email": "john@company.com",
    "role": "SALES",
    "department": "Sales Team",
    "isActive": true,
    "demoRequestsAsSales": [ ... ],
    "actionItems": [ ... ]
  }
}
```

---

### 4. Update User Profile
**PATCH** `/api/users/me`

**Request Body:**
```json
{
  "name": "Jane Doe",
  "department": "Senior Sales"
}
```

**Response (200):**
```json
{
  "success": true,
  "message": "Profile updated successfully",
  "data": { ... }
}
```

---

### 5. Change Password
**PATCH** `/api/users/me/change-password`

**Request Body:**
```json
{
  "currentPassword": "oldPassword123",
  "newPassword": "newPassword456"
}
```

**Response (200):**
```json
{
  "success": true,
  "message": "Password changed successfully"
}
```

---

### 6. Get All Users (Admin Only)
**GET** `/api/users?role=SALES&isActive=true&page=1&limit=10`

**Query Parameters:**
- `role` (optional): Filter by role (ADMIN, SALES, TECH, MANAGEMENT)
- `isActive` (optional): true/false
- `page` (optional, default: 1)
- `limit` (optional, default: 10)

**Response (200):**
```json
{
  "success": true,
  "message": "Users retrieved successfully",
  "data": [ ... ],
  "pagination": { ... }
}
```

---

### 7. Update User (Admin Only)
**PATCH** `/api/users/:id`

**Request Body:**
```json
{
  "name": "Updated Name",
  "role": "TECH",
  "department": "Technical Team",
  "isActive": true
}
```

**Response (200):**
```json
{
  "success": true,
  "message": "User updated successfully",
  "data": { ... }
}
```

---

### 8. Delete/Deactivate User (Admin Only)
**DELETE** `/api/users/:id`

**Response (200):**
```json
{
  "success": true,
  "message": "User deactivated successfully"
}
```

---

## Demo Request Endpoints

### 9. Create Demo Request
**POST** `/api/demos`

**Request Body:**
```json
{
  "productName": "FastTrade99",
  "companyName": "Acme Corp",
  "contactName": "John Prospect",
  "contactEmail": "john@prospect.com",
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
  "data": { ... }
}
```

---

### 10. Get All Demos
**GET** `/api/demos?status=SCHEDULED&productName=FastTrade99&page=1&limit=10`

**Response (200):**
```json
{
  "success": true,
  "message": "Demos retrieved successfully",
  "data": [ ... ],
  "pagination": { ... }
}
```

---

### 11. Get Single Demo
**GET** `/api/demos/:id`

**Response (200):**
```json
{
  "success": true,
  "message": "Demo retrieved successfully",
  "data": { ... }
}
```

---

### 12. Update Demo Status
**PATCH** `/api/demos/:id/status`

**Request Body:**
```json
{
  "status": "CONFIRMED"
}
```

**Response (200):**
```json
{
  "success": true,
  "message": "Demo status updated successfully",
  "data": { ... }
}
```

---

### 13. Add Post-Demo Notes
**POST** `/api/demos/:id/notes`

**Request Body:**
```json
{
  "painPoints": "Inventory management issues",
  "budgetSignals": "$50k-100k annual",
  "timeline": "3-month implementation",
  "generalNotes": "Very interested in API integration",
  "actionItems": [
    {
      "title": "Send documentation",
      "description": "Send API docs",
      "ownerId": "user-id",
      "priority": "HIGH",
      "deadline": "2026-04-20T17:00:00Z"
    }
  ]
}
```

**Response (201):**
```json
{
  "success": true,
  "message": "Notes and action items added successfully",
  "data": { ... }
}
```

---

### 14. Get Action Items
**GET** `/api/demos/:id/action-items?status=OPEN`

**Response (200):**
```json
{
  "success": true,
  "message": "Action items retrieved successfully",
  "data": [ ... ]
}
```

---

### 15. Update Action Item
**PATCH** `/api/demos/:id/action-items/:actionItemId`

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

## Feature Request Endpoints

### 16. Create Feature Request
**POST** `/api/feature-requests`

**Request Body:**
```json
{
  "title": "Export to Excel functionality",
  "description": "Add ability to export reports to Excel format",
  "productName": "FastTrade99",
  "companyName": "Acme Corp",
  "demoRequestId": "demo-id",
  "priority": "HIGH"
}
```

**Response (201):**
```json
{
  "success": true,
  "message": "Feature request created successfully",
  "data": { ... }
}
```

---

### 17. Get All Feature Requests
**GET** `/api/feature-requests?status=BACKLOG&priority=HIGH&page=1&limit=10`

**Query Parameters:**
- `status` (optional): BACKLOG, IN_PROGRESS, COMPLETED, REJECTED
- `priority` (optional): LOW, MEDIUM, HIGH, CRITICAL
- `productName` (optional)
- `assignedToId` (optional)
- `page`, `limit`

**Response (200):**
```json
{
  "success": true,
  "message": "Feature requests retrieved successfully",
  "data": [ ... ],
  "pagination": { ... }
}
```

---

### 18. Get Feature Requests by Product
**GET** `/api/feature-requests/product/FastTrade99?status=IN_PROGRESS&page=1&limit=10`

**Response (200):**
```json
{
  "success": true,
  "message": "Feature requests for FastTrade99 retrieved successfully",
  "data": [ ... ],
  "pagination": { ... }
}
```

---

### 19. Get Single Feature Request
**GET** `/api/feature-requests/:id`

**Response (200):**
```json
{
  "success": true,
  "message": "Feature request retrieved successfully",
  "data": { ... }
}
```

---

### 20. Update Feature Request
**PATCH** `/api/feature-requests/:id`

**Request Body:**
```json
{
  "title": "Updated title",
  "description": "Updated description",
  "status": "IN_PROGRESS",
  "priority": "CRITICAL",
  "assignedToId": "user-id"
}
```

**Response (200):**
```json
{
  "success": true,
  "message": "Feature request updated successfully",
  "data": { ... }
}
```

---

### 21. Assign Feature Request
**PATCH** `/api/feature-requests/:id/assign`

**Request Body:**
```json
{
  "assignedToId": "user-id"
}
```

**Response (200):**
```json
{
  "success": true,
  "message": "Feature request assigned successfully",
  "data": { ... }
}
```

---

### 22. Delete Feature Request (Admin Only)
**DELETE** `/api/feature-requests/:id`

**Response (200):**
```json
{
  "success": true,
  "message": "Feature request deleted successfully"
}
```

---

## Analytics Endpoints

### 23. Dashboard Overview
**GET** `/api/analytics/dashboard/overview?timeRange=month`

**Query Parameters:**
- `timeRange` (optional): week, month, quarter, year

**Response (200):**
```json
{
  "success": true,
  "message": "Dashboard overview retrieved successfully",
  "data": {
    "totalDemos": 42,
    "demosInPeriod": 15,
    "statusBreakdown": [
      { "status": "NEW", "count": 5 },
      { "status": "SCHEDULED", "count": 8 }
    ],
    "conversionRate": "28.57%",
    "activeUsers": 12,
    "openActionItems": 24,
    "timeRange": "month"
  }
}
```

---

### 24. Demo Analytics
**GET** `/api/analytics/demos?productName=FastTrade99&timeRange=month`

**Response (200):**
```json
{
  "success": true,
  "message": "Demo analytics retrieved successfully",
  "data": {
    "summary": {
      "totalDemos": 15,
      "completedDemos": 10,
      "convertedDemos": 5,
      "lostDemos": 2,
      "pendingDemos": 3,
      "conversionRate": "33.33%",
      "completionRate": "66.67%",
      "avgTimeToConversionDays": "8.50"
    },
    "demosByType": [
      { "type": "STANDARD", "count": 10 },
      { "type": "CUSTOM", "count": 3 }
    ],
    "timeRange": "month"
  }
}
```

---

### 25. Product Performance
**GET** `/api/analytics/products/performance`

**Response (200):**
```json
{
  "success": true,
  "message": "Product performance retrieved successfully",
  "data": [
    {
      "productName": "FastTrade99",
      "totalDemos": 20,
      "convertedDemos": 8,
      "completedDemos": 15,
      "conversionRate": "40.00%"
    },
    {
      "productName": "FastSales99",
      "totalDemos": 15,
      "convertedDemos": 4,
      "completedDemos": 12,
      "conversionRate": "26.67%"
    },
    {
      "productName": "FastHire99",
      "totalDemos": 7,
      "convertedDemos": 1,
      "completedDemos": 5,
      "conversionRate": "14.29%"
    }
  ]
}
```

---

### 26. Sales Rep Performance
**GET** `/api/analytics/sales-reps/performance?page=1&limit=10`

**Response (200):**
```json
{
  "success": true,
  "message": "Sales rep performance retrieved successfully",
  "data": [
    {
      "id": "rep-1",
      "name": "John Smith",
      "email": "john@company.com",
      "totalDemos": 12,
      "convertedDemos": 5,
      "completedDemos": 10,
      "conversionRate": "41.67%"
    }
  ],
  "pagination": { ... }
}
```

---

### 27. Company Activity
**GET** `/api/analytics/companies/activity?page=1&limit=10`

**Response (200):**
```json
{
  "success": true,
  "message": "Company activity retrieved successfully",
  "data": [
    {
      "companyId": "company-1",
      "companyName": "Acme Corp",
      "totalDemos": 5,
      "completedDemos": 4,
      "convertedDemos": 2,
      "conversionRate": "40.00%",
      "products": ["FastTrade99", "FastSales99"],
      "lastDemoDate": "2026-04-15T14:00:00Z"
    }
  ],
  "pagination": { ... }
}
```

---

### 28. Action Items Analytics
**GET** `/api/analytics/action-items`

**Response (200):**
```json
{
  "success": true,
  "message": "Action items analytics retrieved successfully",
  "data": {
    "summary": {
      "totalActionItems": 150,
      "overdueItems": 12,
      "dueThisWeek": 28
    },
    "byStatus": [
      { "status": "OPEN", "count": 75 },
      { "status": "IN_PROGRESS", "count": 35 },
      { "status": "COMPLETED", "count": 38 },
      { "status": "CANCELLED", "count": 2 }
    ],
    "byPriority": [
      { "priority": "LOW", "count": 30 },
      { "priority": "MEDIUM", "count": 70 },
      { "priority": "HIGH", "count": 35 },
      { "priority": "CRITICAL", "count": 15 }
    ],
    "topOwners": [
      {
        "id": "user-1",
        "name": "Jane Doe",
        "email": "jane@company.com",
        "openTasks": 18
      }
    ]
  }
}
```

---

### 29. Feature Requests Analytics
**GET** `/api/analytics/feature-requests`

**Response (200):**
```json
{
  "success": true,
  "message": "Feature requests analytics retrieved successfully",
  "data": {
    "summary": {
      "totalRequests": 85,
      "unassignedRequests": 12
    },
    "byStatus": [
      { "status": "BACKLOG", "count": 40 },
      { "status": "IN_PROGRESS", "count": 25 },
      { "status": "COMPLETED", "count": 18 },
      { "status": "REJECTED", "count": 2 }
    ],
    "byProduct": [
      { "product": "FastTrade99", "count": 35 },
      { "product": "FastSales99", "count": 32 },
      { "product": "FastHire99", "count": 18 }
    ],
    "byPriority": [
      { "priority": "LOW", "count": 20 },
      { "priority": "MEDIUM", "count": 40 },
      { "priority": "HIGH", "count": 20 },
      { "priority": "CRITICAL", "count": 5 }
    ]
  }
}
```

---

### 30. Timeline Analytics
**GET** `/api/analytics/timeline`

**Response (200):**
```json
{
  "success": true,
  "message": "Timeline analytics retrieved successfully",
  "data": {
    "period": "last_30_days",
    "dailyData": [
      {
        "date": "2026-03-15",
        "created": 2,
        "completed": 1,
        "converted": 0
      },
      {
        "date": "2026-03-16",
        "created": 3,
        "completed": 2,
        "converted": 1
      }
    ]
  }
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
  "message": "Access denied. Required role: ADMIN"
}
```

### 404 Not Found
```json
{
  "success": false,
  "message": "Resource not found"
}
```

### 409 Conflict
```json
{
  "success": false,
  "message": "Email already registered"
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
│   ├── userController.js
│   ├── demoController.js
│   ├── featureRequestController.js
│   └── analyticsController.js
├── middleware/
│   └── auth.js
├── routes/
│   ├── userRoutes.js
│   ├── demoRoutes.js
│   ├── featureRequestRoutes.js
│   └── analyticsRoutes.js
├── services/
│   └── meetingService.js
├── utils/
│   ├── errorHandler.js
│   └── jwtUtils.js
├── prisma/
│   └── schema.prisma
├── .env.example
├── package.json
├── server.js
└── README.md
```

---

## Key Features

✓ **Complete authentication** - Register, login, JWT tokens
✓ **User management** - CRUD operations, role-based access
✓ **Demo booking** - Full demo request lifecycle
✓ **Action items** - Task tracking and management
✓ **Feature requests** - Product improvement tracking
✓ **Comprehensive analytics** - 30+ data points and insights
✓ **Role-based access** - ADMIN, SALES, TECH, MANAGEMENT
✓ **Error handling** - Consistent error responses
✓ **Pagination** - All list endpoints support pagination

---

## Testing the API

Use **Postman** or **cURL** to test endpoints:

```bash
# Register
curl -X POST http://localhost:5000/api/users/register \
  -H "Content-Type: application/json" \
  -d '{"name":"John","email":"john@test.com","password":"pass123"}'

# Login
curl -X POST http://localhost:5000/api/users/login \
  -H "Content-Type: application/json" \
  -d '{"email":"john@test.com","password":"pass123"}'

# Create demo (use token from login)
curl -X POST http://localhost:5000/api/demos \
  -H "Authorization: Bearer <TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{...}'
```
