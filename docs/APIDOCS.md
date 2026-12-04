# 68 System LMS API

This document describes the API that is currently implemented in the Django backend. It is intended for frontend and other 68-system clients.

## Base URL and conventions

Local development base URL:

```text
http://127.0.0.1:8000/api/v1
```

- Send and receive JSON (`Content-Type: application/json`).
- Paths end in `/`.
- Protected routes require `Authorization: Bearer <access-token>`.
- Times are ISO 8601 date-time strings, preferably with a UTC offset (for example `2026-12-04T16:30:00Z`).
- The API is versioned under `/api/v1/`. Preserve existing routes when adding features; introduce incompatible changes under a later version.

## Authentication

### Register an existing student or teacher profile

`POST /auth/signup/` — public

An administrator must first create a student or teacher profile. Signup uses that profile's unique ID and copies its role and full name to a user account. Signup does not log the user in; call the login endpoint after a successful registration.

Request:

```json
{
  "unique_id": "STD-1234567",
  "password": "a-password"
}
```

`unique_id` is trimmed and converted to uppercase before lookup. Successful response (`201 Created`):

```json
{
  "id": "user-uuid",
  "unique_id": "STD-1234567"
}
```

Common errors:

- `400 Bad Request` — missing/invalid input, unknown profile ID, or ID already registered.

### Log in

`POST /auth/login/` — public

Request:

```json
{
  "unique_id": "STD-1234567",
  "password": "a-password"
}
```

Successful response (`200 OK`):

```json
{
  "refresh": "<refresh-token>",
  "access": "<access-token>",
  "role": "Student",
  "id": "user-uuid",
  "unique_id": "STD-1234567",
  "full_name": "Example Student"
}
```

Use the access token in the Bearer header for protected API requests. Current token lifetimes are 30 minutes for access tokens and 7 days for refresh tokens.

Common errors:

- `400 Bad Request` — missing/invalid request fields.
- `401 Unauthorized` — unknown, inactive, or incorrect credentials.

### Refresh an access token

`POST /auth/token/refresh/` — public

Request:

```json
{
  "refresh": "<refresh-token>"
}
```

Successful response (`200 OK`):

```json
{
  "access": "<new-access-token>"
}
```

An invalid or expired refresh token is rejected with `401 Unauthorized`.

## Classes

### List the current user's classes

`GET /user/{user_id}/classes/` — access token required

The path's `user_id` must match the authenticated user's ID. Students receive classes associated with their student profile; teachers receive classes assigned to their teacher profile; admins receive all classes when requesting their own account ID.

Example:

```http
GET /api/v1/user/user-uuid/classes/
Authorization: Bearer <access-token>
```

Successful response (`200 OK`):

```json
{
  "classes": [
    {
      "id": "class-uuid",
      "title": "Class 1"
    }
  ]
}
```

An account with no classes receives an empty `classes` array.

### Create a class

`POST /user/{user_id}/classes/` — teacher access token required

Only the authenticated teacher can create a class for their own account. The class is created in the teacher's school and assigned to that teacher.

Request:

```json
{
  "title": "Class 2",
  "starts_at": "2026-12-04T16:30:00Z",
  "ends_at": "2026-12-04T17:30:00Z"
}
```

- `title`: required, at most 15 characters.
- `starts_at` and `ends_at`: required date-time values; the end must be later than the start.

Successful response (`201 Created`):

```json
{
  "id": "class-uuid",
  "title": "Class 2"
}
```

Common errors:

- `400 Bad Request` — fields are missing/invalid or the end is not after the start.
- `401 Unauthorized` — token is missing, invalid, or expired.
- `403 Forbidden` — the path belongs to another user, the account is not a teacher, or its teacher profile is missing.
- `404 Not Found` — the user ID in the path does not exist.

## Errors and permissions

DRF validation errors use a JSON object keyed by the invalid field, for example:

```json
{
  "ends_at": ["The end date and time must be after the start date and time."]
}
```

Authentication and permission failures typically use a `detail` field. Clients should check the HTTP status code and avoid assuming every error response has the same fields.

Login, signup, and refresh are public. All other API views inherit the default `IsAuthenticated` permission. A public endpoint must opt into `AllowAny` explicitly.

## CORS and cross-platform use

Development settings default to `CORS_ALLOW_ALL_ORIGINS = True`. This allows browser-based clients from any origin to make cross-origin requests; it does not bypass login, JWT authentication, or the per-user/role checks above. CORS controls browser access, not server-to-server access or database sharing.

The settings can be configured through environment variables:

| Variable | Development default | Purpose |
| --- | --- | --- |
| `DJANGO_DEBUG` | `true` | Set to `false` for deployment |
| `DJANGO_SECRET_KEY` | Local-only development key | Required when `DJANGO_DEBUG=false`; keep it secret |
| `DJANGO_ALLOWED_HOSTS` | `localhost,127.0.0.1` | Comma-separated Django hostnames |
| `CORS_ALLOW_ALL_ORIGINS` | `true` | Set to `false` to use an origin allowlist |
| `CORS_ALLOWED_ORIGINS` | empty | Comma-separated full origins, e.g. `https://app.example.com,https://library.example.com` |

For example, set `CORS_ALLOW_ALL_ORIGINS=false` and list the deployed browser origins in `CORS_ALLOWED_ORIGINS`. Never use the development secret or open-origin default as a production security policy. CORS is not a substitute for authorization.

## Backend layout and adding an API

The current backend is a Django monolith. API routes are mounted at `/api/v1/` by `backend/config/urls.py`, then included from `backend/apps/accounts/urls.py`.

For an endpoint in the existing accounts domain:

1. Define request validation and serialization in `backend/apps/accounts/serializers.py`.
2. Put reusable reads in `selectors.py` and business operations in `services.py`.
3. Keep the HTTP layer in `views.py`: check permissions, validate input, call a selector/service, and return a DRF `Response`.
4. Add a named route in `urls.py`; use a trailing slash and an explicit, stable route name.
5. Add request/permission/error coverage in `tests.py`.
6. Update this document with the method, path, authentication, request/response examples, and status codes.

For a new domain, create a Django app with its own `urls.py`, serializers, views, services/selectors, and tests, then include that URLconf beneath `/api/v1/` in `backend/config/urls.py`. Keep domain-specific logic in that app instead of growing the accounts module.

Run backend checks from the `backend/` directory:

```bash
python manage.py check
python manage.py test apps.accounts
```

## Implemented API routes

| Method | Path | Access | Purpose |
| --- | --- | --- | --- |
| `POST` | `/api/v1/auth/signup/` | Public | Register from a pre-created student/teacher profile |
| `POST` | `/api/v1/auth/login/` | Public | Obtain access and refresh tokens |
| `POST` | `/api/v1/auth/token/refresh/` | Public | Exchange a refresh token for an access token |
| `GET` | `/api/v1/user/{user_id}/classes/` | Authenticated, own account | List classes available to the user |
| `POST` | `/api/v1/user/{user_id}/classes/` | Teacher, own account | Create and assign a class |
