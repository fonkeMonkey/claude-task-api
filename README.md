# Task API

A lightweight REST API for managing tasks, built with Flask and JSON file storage.

## Features

- Create, read, and delete tasks
- Simple JSON-based persistence
- RESTful API design
- Structured logging

## Project Structure

```
task-api/
├── main.py                      # Flask application entry point
├── requirements.txt             # Python dependencies
├── routes/
│   └── task_routes.py          # API route definitions (GET, POST, DELETE)
├── services/
│   └── task_service.py         # Business logic and data persistence
├── utils/
│   └── logger.py               # Logging utility
└── data/
    └── tasks.json              # JSON database file (created automatically)
```

## Architecture

The API follows a 3-tier layered architecture:

- **Presentation Layer** (`main.py`): Flask application and server configuration
- **Routing Layer** (`routes/`): HTTP endpoint definitions using Flask blueprints
- **Service Layer** (`services/`): Business logic and data operations
- **Utility Layer** (`utils/`): Cross-cutting concerns (logging, etc.)

## Installation

### Prerequisites

- Python 3.8 or higher
- pip

### Setup

1. Clone the repository:
```bash
git clone <repository-url>
cd task-api
```

2. Create a virtual environment (recommended):
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Create the data directory:
```bash
mkdir -p data
```

## Running the API

Start the development server:

```bash
python main.py
```

The API will be available at `http://localhost:5000`

## API Endpoints

### Get All Tasks

Retrieve a list of all tasks.

**Request:**
```bash
curl -X GET http://localhost:5000/tasks
```

**Response:**
```json
[
  {
    "id": 1,
    "title": "Complete project documentation",
    "done": false
  },
  {
    "id": 2,
    "title": "Review pull requests",
    "done": false
  }
]
```

---

### Create a Task

Create a new task.

**Request:**
```bash
curl -X POST http://localhost:5000/tasks \
  -H "Content-Type: application/json" \
  -d '{"title": "Complete project documentation"}'
```

**Response:**
```json
{
  "id": 1,
  "title": "Complete project documentation",
  "done": false
}
```

---

### Delete a Task

Delete a task by ID.

**Request:**
```bash
curl -X DELETE http://localhost:5000/tasks/1
```

**Response (Success):**
```json
{
  "id": 1,
  "title": "Complete project documentation",
  "done": false
}
```

**Response (Not Found):**
```json
{
  "error": "Task not found"
}
```

## Example Usage

Here's a complete workflow demonstrating all endpoints:

```bash
# 1. Create some tasks
curl -X POST http://localhost:5000/tasks \
  -H "Content-Type: application/json" \
  -d '{"title": "Write unit tests"}'

curl -X POST http://localhost:5000/tasks \
  -H "Content-Type: application/json" \
  -d '{"title": "Deploy to production"}'

curl -X POST http://localhost:5000/tasks \
  -H "Content-Type: application/json" \
  -d '{"title": "Update documentation"}'

# 2. Get all tasks
curl -X GET http://localhost:5000/tasks

# 3. Delete a task (e.g., task with ID 2)
curl -X DELETE http://localhost:5000/tasks/2

# 4. Verify deletion
curl -X GET http://localhost:5000/tasks
```

## Data Storage

Tasks are stored in `data/tasks.json` as a JSON array. Each task has the following structure:

```json
{
  "id": 1,
  "title": "Task title",
  "done": false
}
```

## Logging

All task operations (create, delete) are logged with timestamps to the console:

```
[2026-02-15 10:30:45.123456] LOG: Created task: Write unit tests
[2026-02-15 10:31:12.789012] LOG: Deleted task: Deploy to production
```

## Development Notes

- The API runs in debug mode by default (port 5000)
- JSON file is created automatically on first write operation
- Task IDs are auto-incremented based on array length

## Known Limitations

- No authentication or authorization
- File-based storage (not suitable for high concurrency)
- No pagination for large task lists
- No input validation or sanitization
- No update (PUT/PATCH) endpoint for modifying existing tasks

## Future Improvements

- Add task update functionality
- Implement proper database (SQLite, PostgreSQL)
- Add input validation and error handling
- Implement authentication and authorization
- Add pagination and filtering
- Add task status updates (mark as done/undone)
- Add task search and filtering capabilities
- Implement proper logging to files

## License

This project is provided as-is for educational and development purposes.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.
