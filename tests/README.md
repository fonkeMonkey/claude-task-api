# Test Suite Documentation

## Overview

This test suite provides comprehensive coverage for the Task API, testing all endpoints, service functions, and edge cases.

## Running Tests

### Run all tests
```bash
pytest
```

### Run with verbose output
```bash
pytest -v
```

### Run specific test class
```bash
pytest tests/test_api.py::TestGetTasks -v
```

### Run specific test
```bash
pytest tests/test_api.py::TestGetTasks::test_get_tasks_empty -v
```

## Test Coverage

### Test Classes

#### 1. TestGetTasks (2 tests)
- `test_get_tasks_empty` - Verify empty database returns empty list
- `test_get_tasks_with_data` - Verify tasks are returned correctly

#### 2. TestCreateTask (4 tests)
- `test_create_task_success` - Create task with valid data
- `test_create_task_missing_title` - Error handling for missing title
- `test_create_task_invalid_json` - Error handling for malformed JSON
- `test_create_multiple_tasks` - Verify ID auto-increment

#### 3. TestUpdateTask (5 tests)
- `test_update_task_title` - Update title only
- `test_update_task_done_status` - Update status only
- `test_update_task_both_fields` - Update multiple fields
- `test_update_task_not_found` - 404 for non-existent task
- `test_update_task_empty_payload` - Partial update with empty payload

#### 4. TestDeleteTask (3 tests)
- `test_delete_task_success` - Delete existing task
- `test_delete_task_not_found` - 404 for non-existent task
- `test_delete_last_task` - Delete the only remaining task

#### 5. TestTaskService (6 tests)
Service layer unit tests:
- `test_get_all_empty_file` - Handle empty/missing database
- `test_create_task` - Create task via service
- `test_update_task_service` - Update task via service
- `test_update_nonexistent_task` - Handle non-existent task
- `test_delete_task_service` - Delete task via service
- `test_delete_nonexistent_task` - Handle non-existent task

#### 6. TestEndToEnd (2 tests)
Integration tests:
- `test_complete_workflow` - Full CRUD workflow
- `test_task_persistence` - Verify data persists to file

## Total: 22 tests, all passing ✅

## Test Fixtures

### `client`
Flask test client for making HTTP requests to the API without starting a server.

### `temp_db`
Creates a temporary JSON file for each test, ensuring isolation between tests. Automatically cleans up after each test.

## Bug Fixes During Testing

The test suite helped identify and fix several bugs:

1. **Empty file handling** - `get_all()` now handles empty JSON files gracefully
2. **Missing title validation** - POST endpoint now returns 400 error with clear message
3. **JSON decode errors** - Added try/except for malformed JSON files

## Test Strategy

- **Unit Tests**: Test individual service functions
- **Integration Tests**: Test complete HTTP endpoints
- **End-to-End Tests**: Test full workflows across multiple operations
- **Error Testing**: Verify proper error handling and status codes
- **Edge Cases**: Empty databases, non-existent resources, partial updates

## CI/CD Integration

Add this to your CI pipeline:

```yaml
# .github/workflows/test.yml
name: Test
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - uses: actions/setup-python@v2
        with:
          python-version: '3.12'
      - run: pip install -r requirements.txt
      - run: pytest
```

## Future Test Improvements

- Add test coverage reporting
- Add performance/load testing
- Add API contract testing
- Add mutation testing
- Mock external dependencies
- Add integration tests with real database
