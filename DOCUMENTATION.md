# MOC-SCAN Admin Panel — Backend Documentation

## Table of Contents
1. [Project Overview](#1-project-overview)
2. [Tech Stack](#2-tech-stack)
3. [Project Structure](#3-project-structure)
4. [Environment Variables](#4-environment-variables)
5. [Getting Started](#5-getting-started)
6. [Architecture](#6-architecture)
7. [Middleware](#7-middleware)
8. [Database Collections](#8-database-collections)
9. [API Reference](#9-api-reference)
   - [Auth](#auth)
   - [Admin](#admin)
   - [Operator](#operator)
   - [Tasks](#tasks)
   - [Dashboard](#dashboard)
   - [Booklets](#booklets)
   - [Reports](#reports)
10. [Permission System](#10-permission-system)
11. [Role-Based Access Control (RBAC)](#11-role-based-access-control-rbac)
12. [Helper Utilities](#12-helper-utilities)
13. [Error Handling](#13-error-handling)

---

## 1. Project Overview

MOC-SCAN Admin Panel Backend is a **FastAPI** REST API that powers a document-scanning administration system. It manages admins, operators, scanning tasks, booklets, and reporting/analytics. The system supports a two-tier admin hierarchy (SuperAdmin → Admin) and a separate operator tier that performs the actual scanning work.

---

## 2. Tech Stack

| Layer | Technology |
|---|---|
| Framework | FastAPI 0.135.3 |
| ASGI Server | Uvicorn 0.44.0 |
| Database | MongoDB (via Motor 3.7.1 async driver) |
| Auth | PyJWT 2.12.1 (HS256) |
| Password Hashing | bcrypt 5.0.0 |
| Config Management | pydantic-settings 2.13.1 |
| Data Validation | Pydantic 2.12.5 |

---

## 3. Project Structure

```
.
├── main.py                         # App entry point, middleware registration
├── requirements.txt
├── .env                            # Environment variables (not committed)
│
├── core/
│   ├── config.py                   # Settings loaded from .env
│   ├── database.py                 # MongoDB client + collection references
│   └── routes.py                   # Central router aggregator
│
├── auth/
│   ├── authRoute.py
│   └── views/
│       ├── adminLogin.py           # POST /admin/login
│       ├── adminRegister.py        # POST /admin/registerAdmin
│       ├── createToken.py          # JWT creation utility
│       ├── checkToken.py           # Token header extractor (Depends)
│       └── tokenAuthentation.py   # Auth middleware (JWT validation + RBAC)
│
├── admin/
│   ├── adminRoute.py
│   └── views/
│       ├── allAdmin.py             # GET  /admin/getall
│       ├── getId.py                # GET  /admin/getid/{id}
│       ├── editAdmin.py            # PUT  /admin/edit/{id}
│       └── deleteAdmin.py          # DELETE /admin/delete/{id}
│
├── operators/
│   ├── operatorRoute.py
│   └── views/
│       ├── createoperator.py       # POST /operator/createoperator
│       ├── getAlloperator.py        # GET  /operator/getAllOperator
│       ├── getOperatorById.py      # GET  /operator/get/{id}
│       ├── editOperator.py         # PUT  /operator/edit/{id}
│       └── deleteOperator.py       # DELETE /operator/delete/{id}
│
├── task/
│   ├── taskRoute.py
│   └── views/
│       ├── taskCreate.py           # POST /tasks/create/{operatorId}
│       ├── getOperatorTasks.py     # GET  /tasks/getAllTasks
│       ├── getTaskById.py          # GET  /tasks/get/{task_id}
│       ├── editTask.py             # PUT  /tasks/edit/{task_id}
│       └── deleteTask.py           # DELETE /tasks/delete/{task_id}
│
├── dashboard/
│   ├── routeDashboard.py
│   └── views/
│       └── totalDetails.py         # GET /dashboard/totalDetails
│
├── booklets/
│   ├── bookletRoute.py
│   └── views/
│       └── getBookletData.py       # GET /booklet/getBookletData
│
├── reports/
│   ├── reportsRoute.py
│   └── views/
│       └── reportAndAnalysis.py    # GET /reports/reportAndAnalysis
│
├── helping_function/
│   ├── allowedHostMiddleware.py    # Host whitelist middleware
│   └── serilization.py            # Recursive MongoDB document serializer
│
└── uploads/
    └── genreImage/                 # Static file upload directory
```

---

## 4. Environment Variables

Create a `.env` file in the project root with the following keys:

```env
CONNECTION_STRING=mongodb+srv://<user>:<password>@<cluster>.mongodb.net/
DB_NAME=<your_database_name>
SUGAR_VALUE=<your_jwt_secret_key>
```

| Variable | Description |
|---|---|
| `CONNECTION_STRING` | MongoDB connection URI |
| `DB_NAME` | Target MongoDB database name |
| `SUGAR_VALUE` | Secret key used to sign/verify JWT tokens |

---

## 5. Getting Started

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Create .env file with required variables (see above)

# 3. Run the development server
uvicorn main:app --reload

# 4. Access interactive API docs
# Swagger UI  → http://localhost:8000/docs
# ReDoc       → http://localhost:8000/redoc
```

---

## 6. Architecture

```
Client Request
      │
      ▼
AllowedHostsMiddleware      ← validates Host header
      │
      ▼
CORSMiddleware              ← handles cross-origin headers
      │
      ▼
AccessTokenAuthenticatorMiddleware  ← JWT decode + RBAC check
      │
      ▼
FastAPI Router (api_router)
      │
      ├── /admin/*
      ├── /operator/*
      ├── /tasks/*
      ├── /dashboard/*
      ├── /booklet/*
      └── /reports/*
```

All routers are registered in `core/routes.py` and mounted on the main `FastAPI` app in `main.py`.

---

## 7. Middleware

### 7.1 AccessTokenAuthenticatorMiddleware

**File:** `auth/views/tokenAuthentation.py`

Runs on every request except OPTIONS and the following excluded paths:

| Excluded Path | Reason |
|---|---|
| `/admin/login` | Public login endpoint |
| `/admin/register` | Public registration endpoint |
| `/docs`, `/redoc`, `/openapi.json` | Swagger UI |
| `/thumbnails`, `/genreIcon` | Static assets |

**Flow:**
1. Extracts JWT from `Authorization: Bearer <token>` header or `token` header.
2. Decodes and verifies the token using `SUGAR_VALUE`.
3. Looks up the user in `admin_collection` to confirm they still exist.
4. Attaches `request.state.userId`, `request.state.role`, `request.state.permissions`.
5. Enforces SuperAdmin-only paths (edit/delete/get admin by ID, register admin).
6. Checks that the HTTP method is in the user's `permissions` list.

**Error Responses:**

| Condition | Status | Message |
|---|---|---|
| No token | 401 | `Token not present` |
| Expired token | 401 | `Token has expired` |
| Invalid token | 401 | `Invalid token` |
| User not found in DB | 401 | `no user found` |
| Insufficient role | 403 | `Access denied.` |
| Insufficient method permission | 403 | `You do not have permission` |

### 7.2 AllowedHostsMiddleware

**File:** `helping_function/allowedHostMiddleware.py`

Validates the `Host` header against a whitelist. Currently configured with `["*"]` (allow all). Returns `400` if the host is not allowed.

### 7.3 CORSMiddleware

Configured in `main.py`. Allows the following origins:

- `http://localhost:3000`
- `http://localhost:5173`
- `http://localhost:5174`
- `https://kxzqv3lc-5173.inc1.devtunnels.ms`
- `*` (wildcard)

All methods and headers are allowed with credentials support.

---

## 8. Database Collections

**File:** `core/database.py`

| Collection Variable | MongoDB Collection | Purpose |
|---|---|---|
| `admin_collection` | `admins` | Admin user accounts |
| `operators_collection` | `operators` | Operator accounts |
| `task_collection` | `tasks` | Scanning tasks |
| `document_collection` | `document` | Uploaded scan documents |

### Collection Schemas

#### admins
```json
{
  "_id": "ObjectId",
  "name": "string (lowercase)",
  "email": "string (lowercase)",
  "password": "string (bcrypt hash)",
  "role": "string (e.g. Admin, SuperAdmin)",
  "permissions": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
  "status": "success"
}
```

#### operators
```json
{
  "_id": "ObjectId",
  "name": "string",
  "email": "string",
  "password": "string (bcrypt hash)",
  "assignedadmin": "string (admin name)",
  "createdBy": "ObjectId (admin _id)",
  "tasks": ["ObjectId"],
  "createdAt": "datetime",
  "updatedAt": "datetime"
}
```

#### tasks
```json
{
  "_id": "ObjectId",
  "operator_id": "ObjectId",
  "description": "string",
  "page": "int",
  "formate": "pdf | jpg | png | bmp | tiff | multi-tiff",
  "save": "local | cloud",
  "type": "single_page | double_page",
  "bookletCode": "string",
  "taskName": "string",
  "deadline": "datetime | null",
  "status": "pending | in_progress | completed",
  "resolution": "string | null",
  "dpi": "int | null",
  "crop": "bool | null",
  "deskew": "bool | null",
  "colorMode": "string | null",
  "bitSize": "string | null",
  "createdAt": "datetime",
  "updatedAt": "datetime"
}
```

#### document
```json
{
  "_id": "ObjectId",
  "taskId": "ObjectId",
  "fileUrl": "string"
}
```

---

## 9. API Reference

> All endpoints except `/admin/login` and `/admin/registerAdmin` require a valid JWT token in the `Authorization: Bearer <token>` or `token` header.

---

### Auth

**Base prefix:** `/admin` | **Tag:** `Auth`

#### POST `/admin/registerAdmin`
Registers a new admin account. Restricted to SuperAdmin role (enforced by middleware).

**Request Body:**
```json
{
  "name": "string",
  "email": "string",
  "password": "string",
  "role": "string",
  "permissions": ["all" | "read" | "write" | "delete" | "read & edit" | "read & delete"]
}
```

**Permission mapping:**

| Label | HTTP Methods |
|---|---|
| `all` | GET, POST, PUT, DELETE |
| `read` | GET |
| `write` | POST, PUT |
| `delete` | DELETE |
| `read & edit` | GET, POST, PUT |
| `read & delete` | GET, DELETE |

`OPTIONS` is always added automatically.

**Responses:**

| Status | Body |
|---|---|
| 200 | `{ "msg": "Registered successfully", "status": true }` |
| 400 | `{ "msg": "Email already registered...", "status": false }` |
| 400 | `{ "msg": "please add <field> field" }` |
| 500 | `{ "msg": "something went wrong....", "err": "..." }` |

---

#### POST `/admin/login`
Authenticates an admin and returns a JWT token.

**Request Body:**
```json
{
  "email": "admin@gmail.com",
  "password": "Admin12345"
}
```

**Responses:**

| Status | Body |
|---|---|
| 200 | `{ "msg": "logged in", "status": true, "token": "...", "email": "...", "name": "..." }` |
| 400 | `{ "msg": "email not found", "status": false }` |
| 400 | `{ "msg": "password is wrong", "status": false }` |

**JWT Payload:**
```json
{
  "_id": "string",
  "email": "string",
  "role": "string",
  "permissions": ["GET", "POST", ...],
  "iat": 1234567890,
  "exp": 1234567890
}
```

Default expiry: **1 day (1440 minutes)**.

---

### Admin

**Base prefix:** `/admin` | **Tag:** `Admin`

> All admin management endpoints (except `getall`) are restricted to **SuperAdmin** role.

#### GET `/admin/getall`
Returns a paginated list of admins. SuperAdmin sees all non-superadmin admins; Admin sees only their own record.

**Query Parameters:**

| Param | Type | Default | Description |
|---|---|---|---|
| `start` | int | 0 | Page index (0-based) |
| `limit` | int | 10 | Records per page |
| `searched` | string | `""` | Search by name or email |
| `sort_by` | string | null | Sort field |

**Response (200):**
```json
{
  "AdminList": [
    {
      "_id": "string",
      "name": "string",
      "email": "string",
      "role": "string",
      "permissions": ["Read", "Write", ...]
    }
  ],
  "start": 0,
  "limit": 10,
  "totalData": 25,
  "totalPages": 3
}
```

Passwords are excluded from the response. Permissions are returned as human-readable labels.

---

#### GET `/admin/getid/{id}`
Returns a single admin by ID. SuperAdmin only.

**Path Parameter:** `id` — MongoDB ObjectId string

**Response (200):**
```json
{
  "_id": "string",
  "name": "string",
  "email": "string",
  "role": "string",
  "permissions": ["Read", "Read & Edit", ...],
  "hasOptions": true
}
```

---

#### PUT `/admin/edit/{id}`
Updates an admin's name, role, permissions, or password. SuperAdmin only.

**Path Parameter:** `id` — MongoDB ObjectId string

**Request Body (all fields optional):**
```json
{
  "name": "string",
  "role": "string",
  "permissions": ["all", "read", ...],
  "password": "string (min 6 chars)"
}
```

**Responses:**

| Status | Body |
|---|---|
| 200 | `{ "msg": "Admin updated successfully", "status": true }` |
| 200 | `{ "msg": "No changes provided", "status": true }` |
| 400 | `{ "msg": "Invalid admin ID" }` |
| 404 | `{ "msg": "Admin not found" }` |

---

#### DELETE `/admin/delete/{id}`
Deletes an admin by ID. SuperAdmin only. Cannot delete a SuperAdmin account.

**Path Parameter:** `id` — MongoDB ObjectId string

**Responses:**

| Status | Body |
|---|---|
| 200 | `{ "msg": "Admin deleted successfully" }` |
| 400 | `{ "msg": "Cannot delete an Superadmin account" }` |
| 404 | `{ "msg": "Admin not found" }` |

---

### Operator

**Base prefix:** `/operator` | **Tag:** `Operator`

#### POST `/operator/createoperator`
Creates a new operator account.

**Request Body:**
```json
{
  "name": "string",
  "email": "string",
  "password": "string (min 6 chars)",
  "assignedadmin": "string (admin name)"
}
```

**Responses:**

| Status | Body |
|---|---|
| 200 | `{ "msg": "operator created successfully" }` |
| 400 | `{ "msg": "operator with this email already exists" }` |
| 422 | `{ "msg": "Invalid email address" }` |

The `createdBy` field is automatically set from the authenticated user's ID (`request.state.userId`).

---

#### GET `/operator/getAllOperator`
Returns a paginated list of operators with creator info and task count.

- **SuperAdmin** sees all operators.
- **Admin** sees only operators they created or that are assigned to them.

**Query Parameters:**

| Param | Type | Default | Max |
|---|---|---|---|
| `page` | int | 1 | — |
| `limit` | int | 10 | 100 |

**Response (200):**
```json
{
  "data": [
    {
      "_id": "string",
      "name": "string",
      "email": "string",
      "assignedadmin": "string",
      "createdAt": "ISO datetime",
      "updatedAt": "ISO datetime",
      "createdBy": "admin name",
      "taskCount": 5
    }
  ],
  "pagination": {
    "total": 50,
    "page": 1,
    "limit": 10,
    "totalPages": 5
  }
}
```

---

#### GET `/operator/get/{id}`
Returns a single operator by ID (password excluded).

**Response (200):**
```json
{
  "data": { ...operator fields... },
  "status": true
}
```

---

#### PUT `/operator/edit/{id}`
Updates an operator. Email cannot be changed.

**Request Body (all fields optional):**
```json
{
  "name": "string",
  "email": "string (not allowed — returns 400)",
  "password": "string (min 6 chars)",
  "assignedadmin": "string"
}
```

---

#### DELETE `/operator/delete/{id}`
Deletes an operator by ID.

**Responses:**

| Status | Body |
|---|---|
| 200 | `{ "msg": "Operator deleted successfully", "status": true }` |
| 404 | `{ "msg": "Operator not found" }` |

---

### Tasks

**Base prefix:** `/tasks` | **Tag:** `Tasks`

#### POST `/tasks/create/{operatorId}`
Creates one or more scanning tasks for a specific operator.

**Path Parameter:** `operatorId` — MongoDB ObjectId string

**Request Body:**
```json
{
  "tasks": [
    {
      "description": "string",
      "page": 1,
      "formate": "pdf | jpg | png | bmp | tiff | multi-tiff",
      "save": "local | cloud",
      "type": "single_page | double_page",
      "booklet_code": "string",
      "task_name": "string",
      "deadline": "ISO datetime | null",
      "resolution": "string | null",
      "dpi": 300,
      "crop": true,
      "deskew": false,
      "color_mode": "string | null",
      "bit_size": "string | null"
    }
  ]
}
```

**Response (200):**
```json
{
  "msg": "tasks created successfully",
  "task_ids": ["string", ...],
  "count": 3
}
```

Tasks are inserted into `task_collection` and their IDs are pushed into the operator's `tasks` array.

---

#### GET `/tasks/getAllTasks`
Returns a paginated list of tasks with operator name joined.

- **SuperAdmin** sees all tasks.
- **Admin** sees only tasks belonging to their operators.

**Query Parameters:** `page` (default 1), `limit` (default 10, max 100)

**Response (200):**
```json
{
  "data": [
    {
      "_id": "string",
      "description": "string",
      "status": "pending | in_progress | completed",
      "operator": "operator name",
      ...
    }
  ],
  "pagination": { "total": 100, "page": 1, "limit": 10, "totalPages": 10 },
  "status": true
}
```

---

#### GET `/tasks/get/{task_id}`
Returns a single task by ID with operator name joined.

**Response (200):**
```json
{
  "data": { ...task fields..., "operator": "operator name" },
  "status": true
}
```

---

#### PUT `/tasks/edit/{task_id}`
Updates a task. All fields are optional.

**Request Body (all optional):**
```json
{
  "description": "string",
  "page": 1,
  "formate": "pdf",
  "save": "cloud",
  "type": "single_page",
  "booklet_code": "string",
  "task_name": "string",
  "deadline": "ISO datetime",
  "resolution": "string",
  "dpi": 300,
  "crop": true,
  "deskew": false,
  "color_mode": "string",
  "bit_size": "string"
}
```

---

#### DELETE `/tasks/delete/{task_id}`
Deletes a task and removes its ID from the operator's `tasks` array.

**Responses:**

| Status | Body |
|---|---|
| 200 | `{ "msg": "Task deleted successfully", "status": true }` |
| 404 | `{ "msg": "Task not found" }` |

---

### Dashboard

**Base prefix:** `/dashboard` | **Tag:** `Dashboard`

#### GET `/dashboard/totalDetails`
Returns summary counts for the dashboard.

- **SuperAdmin** sees global counts (all operators, all tasks, all admins).
- **Admin** sees counts scoped to their operators.

**Response (200):**
```json
{
  "data": {
    "total_operators": 10,
    "total_tasks": 150,
    "total_admins": 5,
    "pending_tasks": 40,
    "completed_tasks": 90,
    "in_progress_tasks": 20,
    "latest_tasks": [
      { "_id": "string", "status": "pending" }
    ]
  }
}
```

`total_admins` always excludes SuperAdmin accounts.

---

### Booklets

**Base prefix:** `/booklet` | **Tag:** `booklets`

#### GET `/booklet/getBookletData`
Returns paginated task data enriched with operator name, admin name, and uploaded file URL from the `document` collection.

**Query Parameters:** `page` (default 1), `limit` (default 10, max 100)

**Response (200):**
```json
{
  "data": [
    {
      "_id": "string",
      "bookletCode": "string",
      "taskName": "string",
      "description": "string",
      "page": 1,
      "formate": "pdf",
      "save": "local",
      "type": "single_page",
      "deadline": "ISO datetime",
      "status": "pending",
      "operator": "operator name",
      "admin": "admin name",
      "fileUrl": "string | null"
    }
  ],
  "pagination": { "total": 50, "page": 1, "limit": 10, "totalPages": 5 },
  "status": true
}
```

---

### Reports

**Base prefix:** `/reports` | **Tag:** `Reports`

#### GET `/reports/reportAndAnalysis`
Returns a comprehensive analytics report. Scoped by role.

**Response (200):**
```json
{
  "data": {
    "task_report": {
      "summary": {
        "total": 150,
        "pending": 40,
        "in_progress": 20,
        "completed": 90,
        "overdue": 5
      },
      "per_operator": [
        {
          "operator": "operator name",
          "total": 30,
          "completed": 20,
          "pending": 5,
          "in_progress": 5,
          "completion_rate": 66.67
        }
      ]
    },
    "operator_report": {
      "summary": {
        "total_operators": 10,
        "active_operators": 8,
        "idle_operators": 2
      },
      "operators": [
        {
          "name": "string",
          "email": "string",
          "assignedadmin": "string",
          "total_tasks": 15,
          "completed": 10,
          "pending": 3,
          "in_progress": 2,
          "is_idle": false,
          "completion_rate": 66.67
        }
      ]
    },
    "booklet_report": {
      "booklets": [
        {
          "_id": "booklet code",
          "total_pages": 50,
          "total_tasks": 10,
          "formats": ["pdf", "jpg"],
          "uploaded": 8,
          "not_uploaded": 2
        }
      ],
      "format_breakdown": [{ "_id": "pdf", "count": 80 }],
      "save_breakdown": [{ "_id": "local", "count": 100 }]
    },
    "admin_report": [
      {
        "name": "string",
        "email": "string",
        "role": "Admin",
        "total_operators": 5,
        "total_tasks": 50,
        "completed_tasks": 30,
        "pending_tasks": 20
      }
    ]
  },
  "status": true
}
```

> `admin_report` is only included when the requester has the **SuperAdmin** role.

> `overdue` counts tasks with a `deadline` in the past that are still `pending` or `in_progress`.

---

## 10. Permission System

Permissions are stored in the `admins` collection as HTTP method strings and mapped to/from human-readable labels.

### Storage Format (in DB)
```json
["GET", "POST", "PUT", "DELETE", "OPTIONS"]
```

### Human-Readable Labels

| Label | HTTP Methods |
|---|---|
| All | GET, POST, PUT, DELETE |
| Read & Edit | GET, POST, PUT |
| Read & Delete | GET, DELETE |
| Write | POST, PUT |
| Delete | DELETE |
| Read | GET |

`OPTIONS` is always added automatically and is not shown as a label.

### How Permissions Are Enforced

The `AccessTokenAuthenticatorMiddleware` checks `request.method.upper() in request.state.permissions` on every protected request. If the method is not in the list, a `403` is returned.

---

## 11. Role-Based Access Control (RBAC)

| Role | Capabilities |
|---|---|
| **SuperAdmin** | Full access to all endpoints including admin management (create, edit, delete, list all admins). Sees global data across all admins/operators. |
| **Admin** | Can manage their own operators and tasks. Sees only data scoped to operators they created or are assigned to. Cannot access admin management endpoints (except viewing their own profile). |

### SuperAdmin-Only Paths
- `DELETE /admin/delete/{id}`
- `PUT /admin/edit/{id}`
- `GET /admin/getid/{id}`
- `POST /admin/registerAdmin`

---

## 12. Helper Utilities

### serialize_document
**File:** `helping_function/serilization.py`

Recursively converts a MongoDB document (dict, list, or nested) into a JSON-serializable format:
- `ObjectId` → `str`
- `datetime` → ISO 8601 string
- All other types are returned as-is.

Used across all endpoints that return MongoDB documents.

### checkToken
**File:** `auth/views/checkToken.py`

A FastAPI dependency that extracts the `token` header value. Used with `Depends(checkToken)` on all protected route handlers to ensure the token header is present (actual validation is done by the middleware).

### createToken
**File:** `auth/views/createToken.py`

Creates a signed JWT token from an admin document.

```python
create_token(user_doc, expires_minutes=None)
```

- Default expiry: `TOKEN_EXPIRE_MINUTES` from settings, or **1440 minutes (1 day)**.
- Algorithm: `HS256`
- Claims: `_id`, `email`, `role`, `permissions`, `iat`, `exp`

---

## 13. Error Handling

All endpoints follow a consistent error response format:

```json
{ "msg": "Human-readable message", "status": false }
```

or for server errors:

```json
{ "msg": "Something went wrong", "error": "exception detail" }
```

### Common HTTP Status Codes

| Code | Meaning |
|---|---|
| 200 | Success |
| 400 | Bad request / validation error |
| 401 | Unauthorized (missing/invalid/expired token) |
| 403 | Forbidden (insufficient role or permissions) |
| 404 | Resource not found |
| 422 | Unprocessable entity (e.g. invalid email format) |
| 500 | Internal server error |
