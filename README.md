# Parallel Clone API

A high-performance backend implementation for the Find-All pipeline, built with FastAPI and powered by Pydantic AI agents.

## 🚀 Architecture

The project follows a modular and tiered architecture for clear separation of concerns:

- **API Layer (FastAPI)**: Handles request routing, validation, and serialization. Located in `src/app/api/`.
- **Resource Layer**: Implements core business logic and orchestrates agents and DAOs. Located in `src/app/resources/`.
- **Agent Layer (Pydantic AI)**: Specialized AI agents for ingestion, candidate generation, and deep research. Located in `src/app/agents/`.
- **Data Access Layer (DAOs)**: Typed database interactions using SQLModel. Located in `src/app/daos/`.
- **Models**: SQLModel definitions for database tables and Pydantic models for API schemas. Located in `src/app/models/` and `src/app/api/models/`.

### Tech Stack
- **Go-to Language**: Python 3.12
- **Web Framework**: FastAPI
- **Dependency Management**: Poetry
- **AI Framework**: Pydantic AI
- **Database ORM**: SQLModel (SQLAlchemy-based)
- **Logging & Tracing**: Pydantic Logfire

---

## 📂 Project Structure

```text
.
├── src/app/
│   ├── api/                # FastAPI Routers and API Models
│   │   ├── routers/        # Endpoint definitions (e.g. findall.py)
│   │   └── models/         # Pydantic request/response schemas
│   ├── agents/             # Pydantic AI Agents
│   ├── resources/          # Business logic orchestration
│   ├── daos/               # Data Access Objects
│   ├── models/             # SQLModel database tables
│   ├── utils/              # Database and helper utilities
│   ├── main.py             # FastAPI App entry point
│   ├── settings.py         # Configuration management
│   └── dependencies.py     # DI providers for FastAPI
├── pyproject.toml          # Poetry configuration
├── Makefile                # Task automation (run, etc.)
└── .env.example            # Template for environment variables
```

---

## 🛠 Setup Guidelines

### Prerequisites
- Python 3.12+
- Poetry

### Installation

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd parallel-clone
   ```

2. **Install dependencies**:
   ```bash
   poetry install
   ```

### Configuration

Create a `.env` file in the root directory and populate it with your API keys and database credentials. Use `.env.example` as a template.

```bash
cp .env.example .env
# Edit .env with your credentials
```

---

## 🏃 Running the Application

### Local Development (with hot-reloading)
You can run the application locally using the `Makefile` or manually:

**Using Makefile**:
```bash
make run
```

**Manual Command**:
```bash
poetry run uvicorn src.app.main:app --host 0.0.0.0 --port 8000 --reload
```

### Production Deployment
For a production environment, you should run Uvicorn without the `--reload` flag and consider using multiple worker processes to handle concurrent requests. Ensure your `.env` has `RUNTIME_ENVIRONMENT="PROD"` or set it in your environment.

```bash
export RUNTIME_ENVIRONMENT="PROD"
poetry run uvicorn src.app.main:app --host 0.0.0.0 --port 8000 --workers 4
```
*(Adjust the `--workers` value based on your server's available CPU cores)*

---

## 🗄️ Database Migrations

This project uses the [Supabase CLI](https://supabase.com/docs/guides/cli) for managing database schema and migrations. Migrations are stored in the `supabase/migrations/` directory.

### Local Development
To start a local Supabase instance (which automatically applies all local migrations):
```bash
# Make sure Docker is running, then execute:
npx supabase start
```

### Deploy to Production
To apply your migrations to a remote or production Supabase project:

1. **Login to Supabase CLI**:
   ```bash
   npx supabase login
   ```
2. **Link your project**:
   ```bash
   npx supabase link --project-ref <your-project-ref>
   ```
3. **Push migrations**:
   ```bash
   npx supabase db push
   ```

---

## 📡 API Endpoints

### Health Check
`GET /health`
- Returns application status.

### Find-All Pipeline

#### 1. Ingest Query
`POST /findall/ingest`
- **Request Body**: `{"query": "..."}`
- **Description**: Triggers the initial query parsing and creates a request record.

#### 2. Initialize Pipeline
`POST /findall/initialize`
- **Request Body**: `{"request_id": "..."}`
- **Description**: Starts the candidate generation process for a given request.

#### 3. Extend Results
`POST /findall/extend`
- **Request Body**: `{"request_id": "...", "additional_count": 5}`
- **Description**: Extends the match limit and continues searching for new candidates.
