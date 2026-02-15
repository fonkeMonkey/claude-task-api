# Contributing to Task API

Welcome to the Task API project! This guide will help you understand the codebase and start contributing.

## Table of Contents

- [Architecture Overview](#architecture-overview)
- [Environment Setup](#environment-setup)
- [Running Tests](#running-tests)
- [Development Workflow](#development-workflow)
- [Code Style Guidelines](#code-style-guidelines)
- [Prioritized Improvements](#prioritized-improvements)
- [Getting Help](#getting-help)

---

## Architecture Overview

### 🏗️ Project Structure

```
task-api/
├── main.py                 # Application entry point
├── config.py              # Configuration variables
├── database/              # Data persistence layer
│   └── task_db.py        # Database operations (CRUD)
├── routes/               # HTTP endpoints
│   └── task_routes.py   # API route definitions
├── tests/               # Test suite
│   ├── test_api.py     # API endpoint tests
│   └── test_tags.py    # Tag feature tests
├── data/               # JSON file storage (gitignored)
│   └── tasks.json     # Task data
├── requirements.txt   # Python dependencies
└── README.md         # Project documentation
```

### 📐 Architecture Pattern: 3-Tier Design

The application follows a **layered architecture** to separate concerns:

```
┌─────────────────────────────────────┐
│   Presentation Layer (main.py)      │  ← Flask app setup
└─────────────────────────────────────┘
              ↓
┌─────────────────────────────────────┐
│   Routing Layer (routes/)           │  ← HTTP endpoints, validation
└─────────────────────────────────────┘
              ↓
┌─────────────────────────────────────┐
│   Data Layer (database/)            │  ← CRUD operations, file I/O
└─────────────────────────────────────┘
```

### 📁 File Responsibilities

#### `main.py`
- Flask application initialization
- Blueprint registration
- Server startup

```python
app = Flask(__name__)
app.register_blueprint(task_routes.bp)
```

#### `config.py`
- Centralized configuration
- Environment variable support
- Default values

```python
DB_FILE = os.getenv('DB_FILE', 'data/tasks.json')
PORT = int(os.getenv('PORT', 5001))
```

#### `database/task_db.py`
- All database operations
- File locking for concurrency
- Atomic write operations
- Data validation at storage level

**Key Functions:**
- `get_all()` - Retrieve all tasks
- `create(title, tags)` - Create new task
- `update(id, **kwargs)` - Update existing task
- `delete(id)` - Remove task
- `get_by_tags(tags)` - Filter by tags

#### `routes/task_routes.py`
- HTTP endpoint definitions
- Request validation
- Error handling
- HTTP status code management

**Available Endpoints:**
- `GET /tasks` - List all tasks (with optional tag filtering)
- `GET /tasks/<id>` - Get single task
- `POST /tasks` - Create new task
- `PATCH /tasks/<id>` - Update task
- `DELETE /tasks/<id>` - Delete task
- `GET /health` - Health check

### 🔒 Key Design Decisions

1. **File Locking**: Uses `fcntl` to prevent race conditions during concurrent writes
2. **Atomic Writes**: Writes to temp file first, then atomically moves to final location
3. **Custom Exceptions**: `DatabaseError` and `ValidationError` for clear error handling
4. **Input Validation**: All inputs validated before processing
5. **Proper HTTP Status Codes**: REST best practices (200, 201, 400, 404, 503, etc.)

---

## Environment Setup

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- git

### Step-by-Step Setup

#### 1. Clone the Repository

```bash
git clone <repository-url>
cd task-api
```

#### 2. Create Virtual Environment

```bash
# Create virtual environment
python3 -m venv venv

# Activate it
# On macOS/Linux:
source venv/bin/activate

# On Windows:
venv\Scripts\activate
```

You should see `(venv)` in your terminal prompt.

#### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

**Dependencies:**
- `Flask==3.0.0` - Web framework
- `pytest==7.4.3` - Testing framework
- `requests==2.32.5` - HTTP library (for testing)

#### 4. Verify Installation

```bash
# Check Python version
python --version

# Check installed packages
pip list
```

#### 5. Run the Application

```bash
python main.py
```

You should see:
```
* Running on http://127.0.0.1:5001
```

#### 6. Test the API

In another terminal:

```bash
# Create a task
curl -X POST http://localhost:5001/tasks \
  -H "Content-Type: application/json" \
  -d '{"title": "My first task"}'

# Get all tasks
curl http://localhost:5001/tasks
```

---

## Running Tests

### Run All Tests

```bash
# Activate virtual environment first
source venv/bin/activate

# Run all tests
pytest

# Run with verbose output
pytest -v

# Run with coverage report
pytest --cov=. --cov-report=html
```

### Run Specific Test Files

```bash
# Run only API tests
pytest tests/test_api.py

# Run only tag tests
pytest tests/test_tags.py
```

### Run Specific Test Classes or Methods

```bash
# Run specific test class
pytest tests/test_api.py::TestCreateTask

# Run specific test method
pytest tests/test_api.py::TestCreateTask::test_create_task_success
```

### Understanding Test Output

```
tests/test_api.py::TestCreateTask::test_create_task_success PASSED [ 10%]
```

- ✅ `PASSED` - Test succeeded
- ❌ `FAILED` - Test failed (shows error details)
- ⚠️ `SKIPPED` - Test was skipped

### Test Organization

- **`test_api.py`** (22 tests)
  - CRUD operations
  - Error handling
  - End-to-end workflows
  - Database layer tests

- **`test_tags.py`** (16 tests)
  - Tag creation and validation
  - Tag filtering
  - Tag persistence

### Writing New Tests

Follow the **Test-Driven Development (TDD)** approach:

1. **Write a failing test first**
   ```python
   def test_new_feature(self, client, temp_db):
       """Test description"""
       response = client.post('/tasks', json={'title': 'Test'})
       assert response.status_code == 201
   ```

2. **Run the test to confirm it fails**
   ```bash
   pytest tests/test_api.py::test_new_feature
   ```

3. **Implement the feature**
   - Add code to make the test pass

4. **Run tests again to confirm they pass**

5. **Refactor if needed**

### Crash Simulator

For comprehensive edge case testing:

```bash
# Start the server first
python main.py

# In another terminal, run the crash simulator
python crash_simulator.py
```

This tests 18 different crash scenarios including:
- File system failures
- Invalid inputs
- Race conditions
- Network issues

---

## Development Workflow

### Making Changes

1. **Create a feature branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Make your changes**
   - Edit the relevant files
   - Follow the code style guidelines

3. **Write/update tests**
   - Ensure your changes are covered by tests
   - All tests should pass

4. **Test your changes**
   ```bash
   pytest -v
   ```

5. **Commit your changes**
   ```bash
   git add .
   git commit -m "Add feature: description

   - Detailed change 1
   - Detailed change 2

   Co-Authored-By: Your Name <your.email@example.com>"
   ```

6. **Push and create a pull request**
   ```bash
   git push origin feature/your-feature-name
   ```

### Commit Message Guidelines

Follow this format:

```
<type>: <short summary>

<detailed description>
- Change 1
- Change 2

Co-Authored-By: Your Name <your.email@example.com>
```

**Types:**
- `feat:` - New feature
- `fix:` - Bug fix
- `refactor:` - Code refactoring
- `test:` - Adding tests
- `docs:` - Documentation changes
- `chore:` - Maintenance tasks

### Before Submitting a Pull Request

- [ ] All tests pass (`pytest -v`)
- [ ] Code follows style guidelines
- [ ] New features have tests
- [ ] Documentation is updated
- [ ] No debug code or console.logs
- [ ] Commit messages are clear

---

## Code Style Guidelines

### Python Style

Follow **PEP 8** guidelines:

```python
# Good
def create_task(title, tags=None):
    """Create a new task with optional tags."""
    if tags is None:
        tags = []
    return {"title": title, "tags": tags}

# Bad
def CreateTask(Title,tags):
  return {"title":Title,"tags":tags}
```

### Key Style Rules

1. **Indentation**: 4 spaces (not tabs)
2. **Line Length**: Max 100 characters
3. **Naming**:
   - Functions/variables: `snake_case`
   - Classes: `PascalCase`
   - Constants: `UPPER_CASE`
4. **Docstrings**: Add docstrings to all functions
5. **Type Hints**: Use when helpful (not required)

### Error Handling

Always handle errors gracefully:

```python
# Good
try:
    task = task_db.get(task_id)
    if not task:
        return jsonify({"error": "Task not found"}), 404
    return jsonify(task), 200
except DatabaseError as e:
    return handle_database_error(e)

# Bad
task = task_db.get(task_id)
return jsonify(task), 200  # No error handling
```

### Validation

Validate inputs before processing:

```python
# Good
def validate_title(title):
    if not title or not title.strip():
        raise ValidationError("Title cannot be empty")
    if len(title) > MAX_TITLE_LENGTH:
        raise ValidationError("Title too long")

# Bad
def create_task(title):
    return task_db.create(title)  # No validation
```

---

## Prioritized Improvements

Below is the prioritized list of improvements based on severity and impact.

### 🔴 Critical Priority

#### 1. Migrate to Real Database
**Current**: JSON file storage
**Goal**: SQLite or PostgreSQL
**Why**: Better concurrency, transactions, and scalability
**Files to modify**: `database/task_db.py`, `config.py`

```python
# Future implementation example
import sqlite3

def get_all():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM tasks")
    return cursor.fetchall()
```

**Estimated effort**: 2-3 days
**Skills needed**: SQL, database design

---

#### 2. Add Authentication & Authorization
**Current**: No authentication
**Goal**: Token-based authentication (JWT)
**Why**: Secure the API, support multiple users

**Implementation steps**:
1. Add user model
2. Implement login/register endpoints
3. Add JWT token generation
4. Add authentication middleware
5. Associate tasks with users

**Files to create/modify**:
- `database/user_db.py`
- `routes/auth_routes.py`
- `middleware/auth.py`

**Estimated effort**: 3-4 days
**Skills needed**: JWT, password hashing (bcrypt), Flask middleware

---

#### 3. Implement Rate Limiting
**Current**: No rate limiting
**Goal**: Prevent API abuse and DoS attacks
**Why**: Security and resource protection

```python
from flask_limiter import Limiter

limiter = Limiter(
    app,
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"]
)

@bp.route('/tasks', methods=['POST'])
@limiter.limit("10 per minute")
def create_task():
    ...
```

**Dependencies**: `flask-limiter`
**Estimated effort**: 1 day
**Skills needed**: Flask extensions

---

### 🟡 High Priority

#### 4. Add Request Logging
**Current**: Minimal logging
**Goal**: Comprehensive request/response logging
**Why**: Debugging, monitoring, audit trail

```python
import logging

logging.basicConfig(
    filename='app.log',
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

@bp.before_request
def log_request():
    logging.info(f"{request.method} {request.path}")
```

**Estimated effort**: 1 day

---

#### 5. Add API Versioning
**Current**: No versioning
**Goal**: Support multiple API versions
**Why**: Backward compatibility for API changes

```python
# Structure
routes/
  v1/
    task_routes.py
  v2/
    task_routes.py

# Usage
app.register_blueprint(v1_bp, url_prefix='/api/v1')
app.register_blueprint(v2_bp, url_prefix='/api/v2')
```

**Estimated effort**: 1-2 days

---

#### 6. Improve Error Messages
**Current**: Generic error messages
**Goal**: More descriptive, actionable errors
**Why**: Better developer experience

```python
# Current
{"error": "Validation failed"}

# Improved
{
  "error": "Validation failed",
  "details": [
    {"field": "title", "message": "Title cannot be empty"},
    {"field": "tags", "message": "Tag 'abc' exceeds max length of 50"}
  ]
}
```

**Estimated effort**: 2 days

---

### 🟢 Medium Priority

#### 7. Add Task Priorities
**Goal**: Support task prioritization (high, medium, low)
**Changes needed**:
- Add `priority` field to task model
- Update validation
- Add filtering by priority
- Write tests

**Estimated effort**: 1-2 days

---

#### 8. Add Task Due Dates
**Goal**: Support deadlines for tasks
**Changes needed**:
- Add `due_date` field (ISO 8601 format)
- Add date validation
- Add filtering by date range
- Write tests

**Estimated effort**: 1-2 days

---

#### 9. Add Pagination
**Current**: Returns all tasks
**Goal**: Paginate results for large datasets

```python
# Example
GET /tasks?page=1&per_page=20

Response:
{
  "tasks": [...],
  "page": 1,
  "per_page": 20,
  "total": 157,
  "pages": 8
}
```

**Estimated effort**: 1 day

---

#### 10. Add Search Functionality
**Goal**: Search tasks by title/description
**Implementation**:
```python
GET /tasks?search=urgent
```

**Estimated effort**: 1 day

---

### 🔵 Low Priority (Nice to Have)

#### 11. Add Task Descriptions
**Goal**: Support longer descriptions beyond title
**Estimated effort**: 1 day

---

#### 12. Add Task Categories
**Goal**: Group tasks into categories (personal, work, etc.)
**Estimated effort**: 1-2 days

---

#### 13. Add Task Comments
**Goal**: Allow commenting on tasks
**Estimated effort**: 2-3 days

---

#### 14. Add API Documentation (Swagger)
**Goal**: Auto-generated API documentation
**Dependencies**: `flask-swagger-ui` or `flasgger`
**Estimated effort**: 1 day

---

#### 15. Add Docker Support
**Goal**: Containerize the application

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "main.py"]
```

**Estimated effort**: 1 day

---

#### 16. Add CI/CD Pipeline
**Goal**: Automated testing and deployment
**Tools**: GitHub Actions, Travis CI
**Estimated effort**: 1-2 days

---

## Security Considerations

When contributing, keep these security practices in mind:

### ✅ Do's

- ✅ Validate all user inputs
- ✅ Use parameterized queries (when migrating to SQL)
- ✅ Return appropriate HTTP status codes
- ✅ Log errors server-side, don't expose to clients
- ✅ Use HTTPS in production
- ✅ Keep dependencies updated

### ❌ Don'ts

- ❌ Never commit secrets (API keys, passwords)
- ❌ Don't expose internal error details to clients
- ❌ Don't trust user input without validation
- ❌ Don't run with `DEBUG=True` in production
- ❌ Don't use `eval()` or `exec()` on user input

---

## Getting Help

### Documentation

- **README.md** - Project overview and API documentation
- **CRASH_FIXES_SUMMARY.md** - Edge cases and fixes
- **EDGE_CASES_ANALYSIS.md** - Vulnerability analysis

### Asking Questions

When asking for help:

1. **Check existing documentation first**
2. **Include context**: What are you trying to do?
3. **Show what you tried**: Include code snippets
4. **Include error messages**: Full stack traces help
5. **Specify environment**: Python version, OS, etc.

### Debugging Tips

```bash
# Run with debug mode
export DEBUG=True
python main.py

# Run tests with verbose output
pytest -v -s

# Check logs
tail -f app.log

# Test specific endpoint
curl -v http://localhost:5001/tasks
```

---

## Thank You! 🎉

Thank you for contributing to Task API! Your contributions help make this project better for everyone.

Remember:
- 🧪 Test your changes
- 📝 Document your code
- 🤝 Ask questions when stuck
- 💡 Share your ideas

Happy coding! 🚀
