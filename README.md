# 🚀 Workflow Manager

> A full-stack task management and workflow scheduling application built with React, FastAPI, PostgreSQL, and Redis.

**Version:** 1.0.0 | **Status:** Development

---

## 📋 Table of Contents

- [Features](#features)
- [Tech Stack](#tech-stack)
- [Getting Started](#getting-started)
- [Project Structure](#project-structure)
- [Development](#development)
- [Testing](#testing)
- [Deployment](#deployment)
- [Contributing](#contributing)

---

## ✨ Features

- 🔐 **User Authentication** — JWT-based auth with refresh tokens
- 📊 **Workflow Management** — Organize tasks in phases/columns
- 🎯 **Task Management** — Create, assign, track, and manage tasks
- 📅 **Calendar View** — Schedule tasks and view timeline
- 🔄 **Real-time Sync** — Socket.IO for live updates across users
- 👥 **Team Collaboration** — Comments, activity logs, team features
- 📈 **Analytics** — Burndown charts, completion rates, dashboards
- 🏗️ **Responsive UI** — Tailwind CSS + shadcn/ui components
- 🐳 **Docker Ready** — Complete containerized setup
- 🚀 **CI/CD** — GitHub Actions pipelines (lint, test, deploy)

---

## 🛠 Tech Stack

### Frontend
- **React 18** — UI framework
- **TypeScript** — Type safety
- **Vite 5** — Build tool
- **Tailwind CSS** — Styling
- **Zustand** — State management
- **React Query** — Data fetching
- **dnd-kit** — Drag & drop
- **Recharts** — Data visualization

### Backend
- **FastAPI 0.110** — Web framework
- **Python 3.12** — Runtime
- **SQLAlchemy 2.0** — ORM (async)
- **PostgreSQL 15** — Database
- **Redis 7** — Cache & sessions
- **python-socketio** — Real-time communication
- **Pydantic v2** — Data validation
- **pytest** — Testing framework

### DevOps
- **Docker** — Containerization
- **docker-compose** — Local orchestration
- **Nginx** — Reverse proxy
- **GitHub Actions** — CI/CD
- **PostgreSQL + Redis** — Data stores

---

## 🚀 Getting Started

### Prerequisites

- Docker & Docker Compose
- Git
- (Optional) Python 3.12, Node.js 20 for local development

### Quick Start

```bash
# 1. Clone the repository
git clone https://github.com/yourrepo/workflow-app.git
cd workflow-app

# 2. Copy environment variables
cp .env.example .env

# 3. Generate JWT secrets (macOS/Linux)
openssl rand -hex 32  # Copy to JWT_SECRET
openssl rand -hex 32  # Copy to JWT_REFRESH_SECRET

# 4. Start development environment
make dev

# 5. Run migrations
make migrate

# 6. Access the app
# Frontend: http://localhost:3000
# Backend API: http://localhost:3001
# API Docs: http://localhost:3001/api/docs
```

### Environment Setup

Create a `.env` file based on `.env.example`:

```bash
POSTGRES_DB=workflow_db
POSTGRES_USER=admin
POSTGRES_PASSWORD=your-password
JWT_SECRET=your-secret-key
JWT_REFRESH_SECRET=your-refresh-secret
DATABASE_URL=postgresql://admin:password@localhost:5432/workflow_db
REDIS_URL=redis://localhost:6379
```

---

## 📂 Project Structure

```
workflow-app/
├── .github/workflows/         # CI/CD pipelines
│   ├── ci.yml                # Test & Lint
│   ├── cd-staging.yml        # Auto-deploy to staging
│   └── cd-production.yml     # Deploy production (manual approval)
│
├── apps/
│   ├── frontend/             # React + TypeScript
│   │   ├── src/
│   │   │   ├── components/   # UI, Workflow, Kanban, Calendar
│   │   │   ├── pages/        # Login, Home, Dashboard
│   │   │   ├── stores/       # Zustand state management
│   │   │   ├── services/     # API client
│   │   │   └── types/        # TypeScript interfaces
│   │   ├── Dockerfile        # Multi-stage build
│   │   └── vite.config.ts    # Build config
│   │
│   └── backend/              # FastAPI
│       ├── app/
│       │   ├── models/       # SQLAlchemy ORM models
│       │   ├── schemas/      # Pydantic validation
│       │   ├── routers/      # API endpoints
│       │   ├── services/     # Business logic
│       │   ├── utils/        # Security, exceptions
│       │   ├── socket/       # WebSocket handlers
│       │   └── main.py       # FastAPI app
│       ├── alembic/          # Database migrations
│       ├── tests/            # pytest tests
│       ├── Dockerfile        # Production build
│       └── pyproject.toml    # Dependencies
│
├── docker-compose.yml        # Development
├── docker-compose.staging.yml
├── docker-compose.production.yml
├── nginx/
│   └── nginx.conf           # Reverse proxy
├── Makefile                 # Common commands
└── README.md
```

---

## 🔧 Development

### Install Local Dependencies

**Backend:**
```bash
cd apps/backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -e ".[dev]"
```

**Frontend:**
```bash
cd apps/frontend
npm install
```

### Available Commands

```bash
make dev              # Start dev environment
make dev-logs        # View backend logs
make test            # Run all tests
make lint            # Lint & type-check code
make format          # Auto-format code
make migrate         # Run database migrations
make db-shell        # Open PostgreSQL shell
make health          # Check API health
```

### Coding Standards

- **Python:** Type hints required, Pydantic for validation, ruff + black for formatting
- **TypeScript:** Strict mode, ESLint, proper interface definitions
- **Git:** Conventional commits (`feat:`, `fix:`, `chore:`, `ci:`)
- **Testing:** Minimum 80% coverage for backend

### Database Migrations

```bash
# Create a migration after model changes
make migrate-create name="add_new_table"

# Run all pending migrations
make migrate

# Rollback last migration
make migrate-down
```

---

## 🧪 Testing

### Run Tests

```bash
# All tests
make test

# With coverage report
make test-cov

# Watch mode (requires pytest-watch)
make test-watch

# Specific test file
docker compose exec backend pytest tests/integration/test_tasks_api.py -v

# With debugging
docker compose exec backend pytest tests/unit/test_task_service.py -vv -s
```

### Test Structure

- `tests/conftest.py` — Shared fixtures (database, auth, client)
- `tests/unit/` — Service layer tests
- `tests/integration/` — API endpoint tests
- `e2e/` — End-to-end tests with Playwright (TODO)

---

## 🚀 Deployment

### Staging Deployment

Push to `develop` branch triggers auto-deploy to staging:

```bash
git push origin develop
# Automatically runs CI → builds images → deploys to staging
```

### Production Deployment

1. Merge `develop` → `main` (creates PR)
2. Push to `main` triggers CD pipeline
3. Manual approval required in GitHub (Environment: `production`)
4. Database backup created automatically
5. Rolling deployment with zero downtime
6. Health checks before marking as success

### Production Secrets

Set these in GitHub Settings > Secrets:

```
PROD_HOST             # SSH hostname
PROD_USER             # SSH user
PROD_SSH_KEY          # Private SSH key
PROD_API_URL          # https://api.yourdomain.com
PROD_WS_URL           # wss://api.yourdomain.com
JWT_SECRET            # Production JWT secret
JWT_REFRESH_SECRET    # Production refresh secret
POSTGRES_PASSWORD     # Production DB password
SLACK_WEBHOOK_URL     # For notifications
CODECOV_TOKEN         # Coverage reporting
```

---

## 📊 API Endpoints

### Authentication
- `POST /api/auth/register` — Register new user
- `POST /api/auth/login` — Login and get tokens
- `GET /api/auth/me` — Get current user

### Tasks
- `GET /api/tasks?project_id=...` — List tasks with filters
- `POST /api/tasks` — Create task
- `GET /api/tasks/{id}` — Get task details
- `PUT /api/tasks/{id}` — Update task
- `DELETE /api/tasks/{id}` — Delete task
- `PATCH /api/tasks/{id}/move` — Move task to different phase

### Projects (TODO)
- `GET /api/projects` — List projects
- `POST /api/projects` — Create project
- `GET /api/projects/{id}` — Get project details

### Full API Docs
Visit `http://localhost:3001/api/docs` (Swagger UI)

---

## 🐛 Troubleshooting

### Database Connection Error
```bash
# Check database is running
docker compose ps

# Verify connection string in .env
# postgres://user:password@hostname:5432/dbname
```

### Port Already in Use
```bash
# Find process using port 3000/3001
lsof -i :3000
lsof -i :3001

# Kill the process
kill -9 <PID>
```

### Clear Everything & Start Fresh
```bash
make down
docker volume prune -f
docker compose build --no-cache
make dev
docker compose exec backend alembic upgrade head
```

---

## 📝 Contributing

1. **Create feature branch:** `git checkout -b feature/amazing-feature`
2. **Commit with conventional commits:** `git commit -m "feat: add amazing feature"`
3. **Push branch:** `git push origin feature/amazing-feature`
4. **Open Pull Request** against `develop` branch
5. **Wait for CI** to pass (tests, lint, coverage)
6. **Request review** from maintainers

### Code Review Checklist
- ✅ Tests pass (coverage ≥ 80%)
- ✅ Code formatted (black, eslint)
- ✅ Type hints present (Python, TypeScript)
- ✅ No security issues (no hardcoded secrets)
- ✅ Documentation updated if needed

---

## 📄 License

MIT License — See LICENSE file for details

---

## 🙋 Support

Need help? Open an issue or check the documentation at:
- API Docs: `http://localhost:3001/api/docs`
- GitHub Issues: https://github.com/yourrepo/workflow-app/issues

---

*Built with ❤️ by the Workflow Team*
