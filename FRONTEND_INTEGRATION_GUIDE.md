# GalliSwad Frontend Integration Guide (MVP)

This document is the frontend handoff for the current backend implementation.
If frontend follows this exactly, API integration should work without reading backend source.

## 1) Base URL and Versioning

- Local base URL: `http://127.0.0.1:8000`
- API prefix: `/api/v1`
- Full API base: `http://127.0.0.1:8000/api/v1`
- Swagger docs: `http://127.0.0.1:8000/docs`
- Health check: `GET /health`

## 2) Authentication Model

### Vendor Auth (JWT)

- Register/login returns or enables JWT usage for vendor-only endpoints.
- Send token in header:
  - `Authorization: Bearer <access_token>`

Vendor-protected endpoints:

- `POST /api/v1/stalls`
- `POST /api/v1/uploads/stalls/{stall_id}`
- `GET /api/v1/vendors/me/dashboard`

### Customer/Anonymous Device Identity

For review endpoints, frontend must send device identifier header:

- `X-Device-Id: <stable-device-id>`

Used by backend for anti-spam and review ownership checks.

Required on:

- `POST /api/v1/reviews`
- `POST /api/v1/uploads/reviews/{review_id}`

## 3) Global API Behavior

### Content types

- JSON endpoints: `Content-Type: application/json`
- Upload endpoints: `multipart/form-data`

### Error format

Most errors use:

```json
{ "detail": "error message" }
```

### Common status codes

- `200` success
- `201` created
- `400` bad input or missing header
- `401` invalid/missing auth
- `403` forbidden
- `404` not found
- `409` conflict (duplicate register, duplicate review/day)
- `422` validation error
- `429` rate limit exceeded

## 4) Entity Notes for Frontend

### Stall

- `id` is UUID string
- `qr_code_url` is generated automatically on stall creation
- Ratings are denormalized and returned on stall/nearby/search
- `crowd_level` currently one of: `low`, `busy`, `peak`

### Review anti-spam rules (important)

- User must be within 50 meters of stall (based on provided lat/lon)
- One review per device per stall per day
- `X-Device-Id` is mandatory

Frontend UX recommendation:

- Ask geolocation permission before review submit
- Disable submit button while posting
- On `409`, show: "You already reviewed this stall today"
- On `400` geofence failure, show: "Move closer to the stall to review"

## 5) Endpoints and Contracts

## 5.1 Auth

### POST `/api/v1/auth/register`

Request:

```json
{
  "vendor_name": "Raju Chaat Wale",
  "phone_number": "+919900000001",
  "city": "Hyderabad",
  "password": "changeme123"
}
```

Validation:

- `vendor_name`: 2..120
- `phone_number`: 8..20
- `city`: 2..80
- `password`: 8..128

Response `201`:

```json
{
  "id": "<uuid>",
  "vendor_name": "Raju Chaat Wale",
  "phone_number": "+919900000001",
  "city": "Hyderabad",
  "is_active": true,
  "created_at": "2026-03-14T...Z",
  "updated_at": "2026-03-14T...Z"
}
```

### POST `/api/v1/auth/login`

Request:

```json
{
  "phone_number": "+919900000001",
  "password": "changeme123"
}
```

Response `200`:

```json
{
  "access_token": "<jwt>",
  "token_type": "bearer"
}
```

## 5.2 Vendors

### POST `/api/v1/vendors/register`

- Same request/response as `/auth/register`

### GET `/api/v1/vendors/{vendor_id}`

- Public vendor profile fetch

### GET `/api/v1/vendors/me/dashboard` (auth required)

Response:

```json
{
  "stall_count": 2,
  "review_count": 19,
  "average_rating": 4.2,
  "popular_dishes": ["Pani Puri", "Haleem"],
  "busy_now_count": 1
}
```

## 5.3 Stalls

### POST `/api/v1/stalls` (auth required)

Request:

```json
{
  "stall_name": "Raju Chaat Corner",
  "city": "Hyderabad",
  "description": "Popular evening chaat stall near Charminar",
  "famous_food_items": ["Pani Puri", "Dahi Puri"],
  "price_range": "budget",
  "opening_hours": "5:00 PM - 11:00 PM",
  "latitude": 17.3616,
  "longitude": 78.4747,
  "food_category": "chaat",
  "photo_urls": []
}
```

Validation:

- `stall_name`: 2..150
- `city`: 2..80
- `description`: 10..2000
- `price_range`: 3..20
- `opening_hours`: 3..120
- `food_category`: 2..80

Response `201`:

- Full `StallRead` object including `qr_code_url`, ratings, photos, and crowd.

### GET `/api/v1/stalls/{stall_id}`

Response shape (`StallRead`):

```json
{
  "id": "<uuid>",
  "vendor_id": "<uuid>",
  "stall_name": "Raju Chaat Corner",
  "city": "Hyderabad",
  "description": "...",
  "famous_food_items": ["Pani Puri"],
  "price_range": "budget",
  "opening_hours": "5 PM - 11 PM",
  "latitude": 17.3616,
  "longitude": 78.4747,
  "food_category": "chaat",
  "qr_code_url": "/media/qr/<stall-id>.png",
  "average_rating": 4.5,
  "review_count": 10,
  "hygiene_score": 4.0,
  "is_active": true,
  "photos": [
    {
      "id": "<uuid>",
      "file_path": "/media/stalls/...jpg",
      "content_type": "image/jpeg",
      "width": 1200,
      "height": 900,
      "size_bytes": 132811
    }
  ],
  "popular_dishes": ["Pani Puri"],
  "crowd_level": "busy",
  "created_at": "2026-03-14T...Z",
  "updated_at": "2026-03-14T...Z"
}
```

### GET `/api/v1/stalls/nearby`

Query params:

- `latitude` (required)
- `longitude` (required)
- `radius` (optional, default 2000, min 50, max 10000 meters)
- `city` (optional)
- `food_category` (optional)
- `min_rating` (optional, 0..5)
- `price_range` (optional)

Response: array of `NearbyStallRead`

```json
[
  {
    "id": "<uuid>",
    "stall_name": "Raju Chaat Corner",
    "city": "Hyderabad",
    "food_category": "chaat",
    "price_range": "budget",
    "average_rating": 4.5,
    "review_count": 10,
    "distance_meters": 92.11
  }
]
```

### GET `/api/v1/stalls/search`

Query params:

- `query_text` (optional)
- `city` (optional)
- `food_category` (optional)
- `min_rating` (optional 0..5)
- `max_distance` (optional 50..10000; if set, `latitude` and `longitude` required)
- `price_range` (optional)
- `latitude` (optional unless distance used)
- `longitude` (optional unless distance used)

Response: same as nearby array

### POST `/api/v1/stalls/suggestions`

Public endpoint for community stall suggestions.

Request:

```json
{
  "stall_name": "New Chai Point",
  "vendor_name": "Unknown",
  "city": "Hyderabad",
  "description": "Near metro gate",
  "famous_food_items": ["Irani Chai"],
  "price_range": "budget",
  "opening_hours": "6 AM - 10 PM",
  "latitude": 17.43,
  "longitude": 78.39,
  "food_category": "chai"
}
```

Response `201`:

```json
{ "id": "<uuid>", "status": "pending" }
```

### GET `/api/v1/stalls/{stall_id}/popular-foods`

Response:

```json
[
  { "name": "Pani Puri", "mention_count": 14 },
  { "name": "Dahi Puri", "mention_count": 8 }
]
```

## 5.4 Reviews

### POST `/api/v1/reviews`

Headers:

- `X-Device-Id` required

Request:

```json
{
  "stall_id": "<uuid>",
  "rating": 5,
  "text_review": "Amazing taste",
  "mentioned_food_item": "Pani Puri",
  "latitude": 17.3617,
  "longitude": 78.4748,
  "hygiene_vote": 4
}
```

Validation:

- `rating`: 1..5
- `hygiene_vote`: 1..5 optional
- `text_review`: max 1500
- `mentioned_food_item`: max 120

Response `201`:

- `ReviewRead` object including `trust_score_snapshot`, `visit_verified`, `created_at`.

### GET `/api/v1/stalls/{stall_id}/reviews`

Query params:

- `page` default 1
- `page_size` default 20, max 100

Response:

```json
{
  "page": 1,
  "page_size": 20,
  "total": 42,
  "items": [
    {
      "id": "<uuid>",
      "stall_id": "<uuid>",
      "rating": 5,
      "text_review": "Amazing",
      "mentioned_food_item": "Pani Puri",
      "latitude": 17.36,
      "longitude": 78.47,
      "review_date": "2026-03-14",
      "visit_verified": true,
      "hygiene_vote": 4,
      "trust_score_snapshot": 1.0,
      "created_at": "2026-03-14T...Z",
      "photos": []
    }
  ]
}
```

## 5.5 Uploads

### POST `/api/v1/uploads/stalls/{stall_id}` (auth required)

- `multipart/form-data`
- field name: `files` (repeat for multiple files)

Response `201`:

```json
[
  {
    "id": "<uuid>",
    "file_path": "/media/stalls/<stall-id>/<file>.jpg",
    "content_type": "image/jpeg",
    "width": 1200,
    "height": 900,
    "size_bytes": 132811
  }
]
```

### POST `/api/v1/uploads/reviews/{review_id}`

Headers:

- `X-Device-Id` required

Rules:

- Only same device that created review can upload photos for that review.

Response: same `UploadResponse[]`

## 5.6 Trails

### GET `/api/v1/trails`

Optional query:

- `city`

Response:

```json
[
  {
    "id": "<uuid>",
    "title": "Hyderabad Night Food Trail",
    "city": "Hyderabad",
    "description": "...",
    "is_published": true
  }
]
```

### GET `/api/v1/trails/{trail_id}`

Response:

```json
{
  "id": "<uuid>",
  "title": "Hyderabad Night Food Trail",
  "city": "Hyderabad",
  "description": "...",
  "is_published": true,
  "stalls": [
    {
      "stop_order": 1,
      "stall": {
        "id": "<uuid>",
        "vendor_id": "<uuid>",
        "stall_name": "Raju Chaat Corner",
        "city": "Hyderabad",
        "description": "...",
        "famous_food_items": ["Pani Puri"],
        "price_range": "budget",
        "opening_hours": "5 PM - 11 PM",
        "latitude": 17.3616,
        "longitude": 78.4747,
        "food_category": "chaat",
        "qr_code_url": "/media/qr/<stall-id>.png",
        "average_rating": 4.5,
        "review_count": 10,
        "hygiene_score": 4.0,
        "is_active": true,
        "created_at": "2026-03-14T...Z",
        "updated_at": "2026-03-14T...Z"
      }
    }
  ]
}
```

## 6) Frontend Flows to Implement

## 6.1 Vendor onboarding flow

1. Register vendor (`/auth/register` or `/vendors/register`)
2. Login (`/auth/login`)
3. Store JWT securely (memory + refresh strategy on app layer)
4. Create stall (`/stalls`)
5. Upload stall photos (`/uploads/stalls/{stall_id}`)
6. Read dashboard (`/vendors/me/dashboard`)

## 6.2 Customer review flow

1. Open stall details (`/stalls/{stall_id}`)
2. Fetch reviews (`/stalls/{stall_id}/reviews`)
3. Capture geolocation
4. Generate/read stable device ID
5. Submit review (`/reviews`, with `X-Device-Id`)
6. Optional photo upload (`/uploads/reviews/{review_id}`, with same header)

## 6.3 Discovery flow

1. Capture user lat/lon
2. Call nearby (`/stalls/nearby`)
3. Use search filters (`/stalls/search`) for category/rating/city/price/distance
4. For each card, show rating/review count/distance

## 7) Frontend Validation Mirror (must match backend)

Mirror these checks client-side for better UX:

- Registration/login field lengths
- Stall create field lengths
- Review rating range 1..5
- Hygiene vote range 1..5
- Nearby/search distance parameter bounds (50..10000)
- Require `latitude + longitude` when `max_distance` is used in search

## 8) Known MVP Constraints

- No refresh-token flow yet; only access token.
- Device identity is provided by frontend and hashed server-side.
- `price_range` and `food_category` are strings; backend does not enforce strict enums yet.
- QR base URL in env may differ between local and production, so frontend should always use `qr_code_url` received from API.

## 9) Seed Data for Frontend Testing

After running seed script, test credentials:

- Vendor phone: `+919900000001`
- Password: `changeme123`

Contains:

- 1 vendor
- 2 stalls (Hyderabad)
- 1 review
- 1 published trail

## 10) Quick API Smoke Test Sequence (for frontend dev)

1. `GET /health`
2. `POST /api/v1/auth/login` with seed credentials
3. `GET /api/v1/stalls/nearby?latitude=17.3616&longitude=78.4747&radius=2000`
4. `GET /api/v1/trails`
5. `GET /api/v1/stalls/{stall_id}` using any ID from nearby response

---

If frontend strictly follows this guide, it can build MVP screens without backend code access.
