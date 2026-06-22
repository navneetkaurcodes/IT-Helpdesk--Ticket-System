# IT Helpdesk Ticketing System

A FastAPI + PostgreSQL backend for an IT helpdesk ticketing system. Employees can register, log in, raise support tickets, and search/filter/paginate through them — all behind JWT authentication.

Built as a capstone project to apply the FastAPI fundamentals: SQLAlchemy ORM, Pydantic schemas, JWT auth, password hashing, CRUD APIs, pagination, search/filter, file uploads, and Docker deployment.

## Features

- User registration & login with bcrypt password hashing
- JWT-based authentication and protected routes
- Role-based permissions (ticket owner or Admin can update/delete a ticket)
- Full ticket CRUD (create, view, update, delete)
- Pagination (`skip` / `limit`)
- Search tickets by title
- Filter tickets by priority and/or status
- File upload endpoint for supporting documents
- Dockerized for easy deployment

## Tech stack

- **FastAPI** — web framework
- **PostgreSQL** + **SQLAlchemy** — database & ORM
- **Pydantic** — request/response validation
- **python-jose** — JWT encoding/decoding
- **passlib (bcrypt)** — password hashing
- **Docker** — containerized deployment

## Project structure

```
.
├── main.py            # API routes
├── models.py          # SQLAlchemy models (User, Ticket)
├── schemas.py         # Pydantic request schemas
├── database.py        # DB engine/session setup
├── requirements.txt
├── Dockerfile
├── .env.example        # template for required environment variables
└── uploads/            # uploaded files land here (gitignored)
```

## Setup

### 1. Clone and install

```bash
git clone <your-repo-url>
cd <repo-folder>
pip install -r requirements.txt
```

### 2. Configure environment variables

Copy `.env.example` to `.env` and fill in your own values:

```bash
cp .env.example .env
```

```
DATABASE_URL=postgresql://postgres:YOUR_PASSWORD@localhost/helpdesk_db
SECRET_KEY=replace-this-with-a-long-random-secret
```

Generate a strong `SECRET_KEY` with:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

### 3. Create the database

Create a PostgreSQL database named `helpdesk_db` (tables are created automatically on first run).

### 4. Run the app

```bash
uvicorn main:app --reload
```

Visit `http://127.0.0.1:8000/docs` for interactive Swagger docs.

## Run with Docker

```bash
docker build -t ithelpdesk-app .
docker run -d -p 8000:8000 --env-file .env --name ticketsystem ithelpdesk-app
```

> Note: if Postgres is running on your host machine (not in Docker), set `DATABASE_URL` in `.env` to use `host.docker.internal` instead of `localhost`.

## API Endpoints

| Method | Endpoint | Auth required | Description |
|---|---|---|---|
| POST | `/register` | No | Register a new user |
| POST | `/login` | No | Log in and receive a JWT |
| GET | `/protected` | Yes | Example protected route |
| POST | `/create_ticket` | Yes | Create a new ticket |
| GET | `/view_tickets` | No | List all tickets |
| GET | `/view_tickets_pagination` | No | List tickets with `skip`/`limit` |
| PUT | `/update_ticket/{id}` | Yes (owner or Admin) | Update a ticket |
| DELETE | `/delete_ticket/{id}` | Yes (owner or Admin) | Delete a ticket |
| GET | `/search_ticket` | No | Search tickets by title |
| GET | `/filter_ticket` | No | Filter tickets by priority/status |
| POST | `/upload` | No | Upload a supporting file |

## Notes

- Passwords are hashed with bcrypt before being stored — plaintext passwords are never saved.
- JWT tokens are signed with a secret read from the environment, not hardcoded in source.
- `update_ticket` and `delete_ticket` check that the requester is either the ticket's owner or has the `Admin` role.
