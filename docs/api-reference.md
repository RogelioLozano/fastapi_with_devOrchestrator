# API Reference

Complete documentation of all available API endpoints.

## Root Endpoints

### GET /

Welcome message and API information

**Response:**
```json
{
  "message": "Welcome to the Technical Challenge API",
  "version": "1.0.0"
}
```

### GET /health

Health check endpoint

**Response:**
```json
{
  "status": "ok",
  "database": "connected"
}
```

## Items API (v1)

Manage items in the system.

### POST /api/v1/items/

Create a new item

**Request Body:**
```json
{
  "name": "Laptop",
  "price": 999.99,
  "is_offer": true
}
```

**Response (201 Created):**
```json
{
  "id": 1,
  "name": "Laptop",
  "price": 999.99,
  "is_offer": true
}
```

**Validation Rules:**

- `name` - Required, string
- `price` - Required, positive number
- `is_offer` - Optional, boolean (default: false)

### GET /api/v1/items/

List all items

**Query Parameters:**

- `skip` - Number of items to skip (default: 0)
- `limit` - Number of items to return (default: 10)

**Response (200 OK):**
```json
[
  {
    "id": 1,
    "name": "Laptop",
    "price": 999.99,
    "is_offer": true
  },
  {
    "id": 2,
    "name": "Mouse",
    "price": 29.99,
    "is_offer": false
  }
]
```

### GET /api/v1/items/{item_id}

Get a specific item by ID

**Path Parameters:**

- `item_id` - Item ID (integer)

**Response (200 OK):**
```json
{
  "id": 1,
  "name": "Laptop",
  "price": 999.99,
  "is_offer": true
}
```

**Error (404 Not Found):**
```json
{
  "detail": "Item not found"
}
```

### PUT /api/v1/items/{item_id}

Update an item

**Path Parameters:**

- `item_id` - Item ID (integer)

**Request Body:**
```json
{
  "name": "Gaming Laptop",
  "price": 1499.99,
  "is_offer": true
}
```

**Response (200 OK):**
```json
{
  "id": 1,
  "name": "Gaming Laptop",
  "price": 1499.99,
  "is_offer": true
}
```

### DELETE /api/v1/items/{item_id}

Delete an item

**Path Parameters:**

- `item_id` - Item ID (integer)

**Response (204 No Content):**

No response body on success

**Error (404 Not Found):**
```json
{
  "detail": "Item not found"
}
```

## Error Responses

All errors follow this format:

```json
{
  "detail": "Error description"
}
```

### HTTP Status Codes

| Status Code | Meaning |
|-------------|---------|
| 200 | OK - Request successful |
| 201 | Created - Resource created successfully |
| 204 | No Content - Request successful, no content to return |
| 400 | Bad Request - Invalid request data |
| 404 | Not Found - Resource not found |
| 422 | Unprocessable Entity - Validation error |
| 500 | Internal Server Error - Server error |

## Example Usage

### Create an Item

```bash
curl -X POST "http://localhost:8000/api/v1/items/" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Keyboard",
    "price": 79.99,
    "is_offer": false
  }'
```

### List All Items

```bash
curl "http://localhost:8000/api/v1/items/"
```

### Get a Specific Item

```bash
curl "http://localhost:8000/api/v1/items/1"
```

### Update an Item

```bash
curl -X PUT "http://localhost:8000/api/v1/items/1" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Mechanical Keyboard",
    "price": 149.99,
    "is_offer": true
  }'
```

### Delete an Item

```bash
curl -X DELETE "http://localhost:8000/api/v1/items/1"
```

## Interactive Testing

Test these endpoints interactively using Swagger UI:

[http://localhost:8000/docs](http://localhost:8000/docs)

Or with ReDoc:

[http://localhost:8000/redoc](http://localhost:8000/redoc)

## Authentication

This version of the API does not require authentication. All endpoints are publicly accessible.

## Rate Limiting

This version does not have rate limiting implemented. For production, consider adding rate limiting middleware.
