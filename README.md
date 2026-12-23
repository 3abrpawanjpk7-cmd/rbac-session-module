\# RBAC \& Session Management Module



A modular, security-focused Role-Based Access Control (RBAC) and `HttpOnly` cookie session service built with \*\*FastAPI\*\*, \*\*Pydantic\*\*, and \*\*Redis\*\* (with an in-memory fallback for local development).



\## Features

\- \*\*HttpOnly cookie sessions\*\* with creation, rotation, and revocation

\- \*\*Deny-by-default RBAC\*\* middleware (`auth\_deps`)

\- \*\*Decoupled service layer\*\* (`session\_service`, `rbac\_service`)

\- \*\*Automated tests\*\* with `pytest` and `TestClient`



\## Endpoints

\- `POST /login` – Authenticate and issue a session cookie (`admin@example.com` or `viewer@example.com`, password: `secret`)

\- `GET /me` – View the active session payload

\- `POST /rotate` – Rotate the session ID and revoke the old one

\- `POST /logout` – Revoke the session and clear the cookie

\- `GET /reports` – Protected route accessible to `admin` and `viewer`

\- `DELETE /users/{user\_id}` – Admin-only route (`403 Forbidden` for `viewer`)



\## Run Locally

```bash

uvicorn src.main:app --reload

