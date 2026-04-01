# Contributing to DataForge

We love contributions! This document provides guidelines and instructions for contributing to DataForge.

## Code of Conduct

Be respectful, inclusive, and professional. We're building something great together.

## How to Contribute

### Reporting Bugs

Found a bug? Please open an issue with:

1. **Title**: Clear, descriptive title
2. **Description**: What you were trying to do
3. **Expected Behavior**: What should have happened
4. **Actual Behavior**: What actually happened
5. **Steps to Reproduce**: Minimal reproducible example
6. **Environment**: Python version, OS, Docker version, etc.

```
Title: CSV upload fails with files > 100MB

Description:
When uploading a CSV file larger than 100MB, the API returns a 500 error.

Steps to Reproduce:
1. Create a 101MB CSV file
2. Go to http://localhost:5173
3. Click "Upload Dataset"
4. Select the file and submit
5. See error

Expected: File uploads successfully
Actual: Error 500 - Internal Server Error

Environment:
- Python 3.11
- Docker Desktop 4.20
- Windows 11
```

### Feature Requests

Have an idea? Open an issue describing:

1. **Problem**: What pain point does this solve?
2. **Solution**: How would you solve it?
3. **Alternatives**: Other solutions you've considered
4. **Impact**: Who benefits? Why is it important?

### Pull Requests

We welcome PRs! Here's the process:

#### 1. Fork & Branch

```bash
git clone https://github.com/yourusername/DataForge.git
cd DataForge
git checkout -b feature/your-feature-name
```

#### 2. Make Changes

Follow our code standards:

**Python**:

```bash
# Format with black
black backend/

# Lint with flake8
flake8 backend/

# Type check
mypy backend/
```

**JavaScript/React**:

```bash
# Format with prettier
npm run format

# Lint with eslint
npm run lint
```

#### 3. Test Your Changes

```bash
# Python
pytest backend/tests/ -v --cov

# JavaScript
npm run test:unit

# Integration
make test
```

#### 4. Commit with Meaningful Messages

```
git add .
git commit -m "feat: Add SMOTE oversampling recommendation for bias detection

- Detect class imbalance > 70% in sensitive columns
- Suggest SMOTE when sample size permits
- Add validation to prevent false positives"
```

**Commit Format**:

```
<type>: <subject message>

<body - detailed explanation>

<footer - issue reference>
```

Types: `feat`, `fix`, `docs`, `style`, `refactor`, `test`, `chore`

#### 5. Push & Create Pull Request

```bash
git push origin feature/your-feature-name
```

Then open a PR on GitHub with:

1. **Title**: Clear description
2. **Description**: What does this PR do?
3. **Testing**: How did you test?
4. **Screenshots**: If UI changes (optional)
5. **Checklist**:
   - [ ] Tests pass
   - [ ] Code follows style guide
   - [ ] Documentation updated
   - [ ] No breaking changes (or documented)

### Code Review Process

- All PRs require at least 1 approval
- CI pipeline must pass (tests, linting, build)
- Address feedback constructively
- Re-request review after changes

---

## Development Setup

```bash
# Install dependencies
make install

# Start development environment
make dev

# Run tests with coverage
make test

# Format and lint
make format
make lint
```

## Project Structure

```
DataForge/
├── frontend/          # React UI (Vite)
│   ├── src/
│   ├── components/
│   └── pages/
│
├── backend/           # FastAPI application
│   ├── main.py
│   ├── routers/       # API endpoints
│   ├── services/      # Business logic
│   ├── integrations/  # External connectors
│   └── tests/
│
├── dataforge_analytics/  # Core analysis package
│   ├── analyzer.py
│   ├── profiler.py
│   ├── bias_detector.py
│   └── generators/
│
├── cli/               # Command-line interface
│   ├── dataforge_cli.py
│   └── setup.py
│
└── docs/              # Documentation
```

## Architecture Guidelines

### Backend Structure

- **routers/**: One module per logical endpoint group
- **services/**: Stateless business logic, easy to test
- **integrations/**: External API connectors
- **models/**: Pydantic models for request/response validation

### Frontend Structure

- **components/**: Reusable UI components
- **pages/**: Page-level components (route targets)
- **hooks/**: Custom React hooks
- **services/**: API client functions
- **types/**: TypeScript type definitions

### Analytics Package

- **Core Classes**: Well-defined responsibilities
- **No Side Effects**: Pure functions where possible
- **Testability**: Dependency injection, mockable

---

## Documentation

- Update [README.md](README.md) for user-facing changes
- Update [docs/architecture.md](docs/architecture.md) for technical changes
- Add inline comments for complex logic
- Keep docstrings current and comprehensive

---

## Testing Standards

### Python

- Minimum 70% coverage required
- Write tests for all public methods
- Use pytest with fixtures for reusable setups

```python
@pytest.fixture
def sample_csv(tmp_path):
    """Create sample CSV for testing."""
    df = pd.DataFrame({"col1": [1, 2, 3], "col2": ["a", "b", "c"]})
    path = tmp_path / "sample.csv"
    df.to_csv(path, index=False)
    return path

def test_profiler_with_sample_data(sample_csv):
    profiler = DataProfiler()
    profile = profiler.profile(sample_csv)
    assert profile["row_count"] == 3
```

### JavaScript

- Test React components with React Testing Library
- Mock external API calls
- Aim for 70%+ coverage

```javascript
import { render, screen } from "@testing-library/react";
import UploadForm from "./UploadForm";

test("displays upload button", () => {
  render(<UploadForm />);
  const button = screen.getByRole("button", { name: /upload/i });
  expect(button).toBeInTheDocument();
});
```

---

## Performance Guidelines

- Profile code before optimizing
- Use caching thoughtfully (Redis)
- Keep API responses < 10MB
- Database queries should complete in < 100ms
- Frontend should feel responsive (< 200ms UI updates)

---

## Security

- Never commit secrets (API keys, passwords)
- Use environment variables for sensitive data
- Sanitize user inputs before database queries
- Validate file uploads (type, size, content)
- Keep dependencies updated (`pip list --outdated`)

---

## Asking for Help

- **Questions?** Start a [GitHub Discussion](https://github.com/yourusername/DataForge/discussions)
- **Chat**: Contact us on Slack or email
- **Office Hours**: Weekly Zoom calls (check Discord for schedule)

---

## Recognition

Contributors will be recognized in:

- [CONTRIBUTORS.md](CONTRIBUTORS.md) file
- GitHub contributor graph
- Release notes ("Thanks to @username for...")

---

## License

By contributing, you agree that your contributions will be licensed under the project's MIT License.

---

**Thank you for helping make DataForge better! 🙏**
