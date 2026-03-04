# Contributing to Workflow Manager

Thanks for interested in contributing! Here's how to get involved.

## Development Process

1. **Fork the repository** on GitHub
2. **Clone your fork** locally
3. **Create a feature branch**: `git checkout -b feature/your-feature-name`
4. **Make changes** and commit with conventional commits
5. **Push to your fork**: `git push origin feature/your-feature-name`
6. **Create a Pull Request** against `develop` branch

## Conventional Commits

Follow this format for commit messages:

```
type(scope): short description

Longer description explaining the change...
```

### Commit Types
- `feat:` — New feature
- `fix:` — Bug fix
- `docs:` — Documentation updates
- `style:` — Formatting, missing semicolons, etc.
- `refactor:` — Code restructuring without feature changes
- `perf:` — Performance improvements
- `test:` — Adding or updating tests
- `chore:` — Dependency updates, tooling changes
- `ci:` — CI/CD pipeline changes

### Examples
```bash
git commit -m "feat(tasks): add bulk task assignment"
git commit -m "fix(auth): handle token refresh properly"
git commit -m "chore(deps): update fastapi to 0.110.1"
```

## Code Standards

### Python (Backend)
- **Type hints required** on all functions and class methods
- Use `Optional[Type]` for nullable values
- Pydantic for request/response validation
- SQLAlchemy async patterns for database queries
- Docstrings for complex logic
- Black formatter (`black .`)
- Ruff linter (`ruff check .`)
- MyPy for type checking (`mypy app/`)

```python
# Good
async def get_task(task_id: str, db: AsyncSession) -> Task:
    """Retrieve a task by ID."""
    result = await db.execute(select(Task).where(Task.id == task_id))
    return result.scalar_one_or_none()

# Bad
def get_task(task_id, db):
    result = db.execute(select(Task).where(Task.id == task_id))
    return result.scalar_one_or_none()
```

### TypeScript (Frontend)
- Strict mode (`strict: true` in tsconfig.json)
- Type all props and state
- Use interfaces for object shapes
- ESLint configuration enforced
- No `any` types unless absolutely necessary

```typescript
// Good
interface TaskProps {
  id: string
  title: string
  onComplete: (id: string) => void
}

const TaskCard: React.FC<TaskProps> = ({ id, title, onComplete }) => {
  return <button onClick={() => onComplete(id)}>{title}</button>
}

// Bad
const TaskCard = ({ id, title, onComplete }) => {
  return <button onClick={() => onComplete(id)}>{title}</button>
}
```

## Testing Requirements

- **Minimum 80% code coverage** for backend (`pytest --cov`)
- All new features must have corresponding tests
- Test files in `tests/` follow the same structure as source code
- Use descriptive test names: `test_list_tasks_with_phase_filter`

```python
@pytest.mark.asyncio
async def test_create_task_sets_creator_id(self, client, auth_headers):
    resp = await client.post(
        "/api/tasks",
        json={"title": "New Task", "project_id": "proj-1"},
        headers=auth_headers,
    )
    assert resp.status_code == 201
    assert resp.json()["creator_id"] == auth_headers["user_id"]
```

## PR Checklist

Before submitting a pull request:

- [ ] Code follows project style guide
- [ ] Tests added/updated and passing
- [ ] Coverage maintained at ≥ 80%
- [ ] Type hints present (Python & TypeScript)
- [ ] No hardcoded secrets or sensitive data
- [ ] Documentation updated if needed
- [ ] Commit messages follow Conventional Commits
- [ ] Branch rebased on latest `develop`

## Running All Checks Locally

```bash
# Backend checks
cd apps/backend
python -m pytest --cov=app
ruff check .
black --check .
mypy app/

# Frontend checks
cd apps/frontend
npm run lint
npm run type-check
npm test
```

Or using Makefile:
```bash
make test      # Run all tests
make lint      # Lint & type check
make format    # Auto-format code
```

## Need Help?

- **Questions?** Open a discussion or issue
- **Found a bug?** Create an issue with reproduction steps
- **Security vulnerability?** Email security@yourdomain.com (don't create public issue)

---

**Thank you for contributing!** 🎉
