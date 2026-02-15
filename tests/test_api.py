import pytest
import json
import os
import tempfile
from main import app
from database import task_db
import config


@pytest.fixture
def client():
    """Create a test client for the Flask app."""
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client


@pytest.fixture
def temp_db():
    """Create a temporary database file for testing."""
    fd, path = tempfile.mkstemp(suffix='.json')
    os.close(fd)

    original_db = config.DB_FILE
    config.DB_FILE = path
    task_db.DB_FILE = path

    yield path

    config.DB_FILE = original_db
    task_db.DB_FILE = original_db
    if os.path.exists(path):
        os.remove(path)


class TestGetTasks:
    """Tests for GET /tasks endpoint."""

    def test_get_tasks_empty(self, client, temp_db):
        """Test getting tasks when database is empty."""
        response = client.get('/tasks')
        assert response.status_code == 200
        assert response.json == []

    def test_get_tasks_with_data(self, client, temp_db):
        """Test getting tasks when database has data."""
        tasks = [
            {"id": 1, "title": "Task 1", "done": False},
            {"id": 2, "title": "Task 2", "done": True}
        ]
        with open(temp_db, 'w') as f:
            json.dump(tasks, f)

        response = client.get('/tasks')
        assert response.status_code == 200
        assert len(response.json) == 2
        assert response.json[0]['title'] == "Task 1"
        assert response.json[1]['done'] is True


class TestCreateTask:
    """Tests for POST /tasks endpoint."""

    def test_create_task_success(self, client, temp_db):
        """Test creating a new task successfully."""
        response = client.post(
            '/tasks',
            json={'title': 'New Task'},
            content_type='application/json'
        )
        assert response.status_code == 201  # Changed from 200 to 201 (Created)
        assert response.json['title'] == 'New Task'
        assert response.json['done'] is False
        assert 'id' in response.json

    def test_create_task_missing_title(self, client, temp_db):
        """Test creating a task without title raises error."""
        response = client.post(
            '/tasks',
            json={},
            content_type='application/json'
        )
        assert response.status_code == 500 or response.status_code == 400

    def test_create_task_invalid_json(self, client, temp_db):
        """Test creating a task with invalid JSON."""
        response = client.post(
            '/tasks',
            data='invalid json',
            content_type='application/json'
        )
        assert response.status_code in [400, 415, 500]

    def test_create_multiple_tasks(self, client, temp_db):
        """Test creating multiple tasks and verify ID increment."""
        response1 = client.post('/tasks', json={'title': 'Task 1'})
        response2 = client.post('/tasks', json={'title': 'Task 2'})
        response3 = client.post('/tasks', json={'title': 'Task 3'})

        assert response1.json['id'] == 1
        assert response2.json['id'] == 2
        assert response3.json['id'] == 3


class TestUpdateTask:
    """Tests for PATCH /tasks/<id> endpoint."""

    def test_update_task_title(self, client, temp_db):
        """Test updating task title only."""
        tasks = [{"id": 1, "title": "Original", "done": False}]
        with open(temp_db, 'w') as f:
            json.dump(tasks, f)

        response = client.patch(
            '/tasks/1',
            json={'title': 'Updated'},
            content_type='application/json'
        )
        assert response.status_code == 200
        assert response.json['title'] == 'Updated'
        assert response.json['done'] is False

    def test_update_task_done_status(self, client, temp_db):
        """Test updating task done status only."""
        tasks = [{"id": 1, "title": "Task", "done": False}]
        with open(temp_db, 'w') as f:
            json.dump(tasks, f)

        response = client.patch(
            '/tasks/1',
            json={'done': True},
            content_type='application/json'
        )
        assert response.status_code == 200
        assert response.json['done'] is True
        assert response.json['title'] == 'Task'

    def test_update_task_both_fields(self, client, temp_db):
        """Test updating both title and done status."""
        tasks = [{"id": 1, "title": "Task", "done": False}]
        with open(temp_db, 'w') as f:
            json.dump(tasks, f)

        response = client.patch(
            '/tasks/1',
            json={'title': 'Updated Task', 'done': True},
            content_type='application/json'
        )
        assert response.status_code == 200
        assert response.json['title'] == 'Updated Task'
        assert response.json['done'] is True

    def test_update_task_not_found(self, client, temp_db):
        """Test updating non-existent task returns 404."""
        response = client.patch(
            '/tasks/999',
            json={'done': True},
            content_type='application/json'
        )
        assert response.status_code == 404
        assert 'error' in response.json

    def test_update_task_empty_payload(self, client, temp_db):
        """Test updating with empty payload."""
        tasks = [{"id": 1, "title": "Task", "done": False, "tags": []}]
        with open(temp_db, 'w') as f:
            json.dump(tasks, f)

        response = client.patch(
            '/tasks/1',
            json={},
            content_type='application/json'
        )
        # Empty payload now returns 400 with validation error
        assert response.status_code == 400
        assert 'error' in response.json


class TestDeleteTask:
    """Tests for DELETE /tasks/<id> endpoint."""

    def test_delete_task_success(self, client, temp_db):
        """Test deleting an existing task."""
        tasks = [
            {"id": 1, "title": "Task 1", "done": False},
            {"id": 2, "title": "Task 2", "done": False}
        ]
        with open(temp_db, 'w') as f:
            json.dump(tasks, f)

        response = client.delete('/tasks/1')
        assert response.status_code == 200
        assert response.json['id'] == 1
        assert response.json['title'] == 'Task 1'

        get_response = client.get('/tasks')
        assert len(get_response.json) == 1
        assert get_response.json[0]['id'] == 2

    def test_delete_task_not_found(self, client, temp_db):
        """Test deleting non-existent task returns 404."""
        response = client.delete('/tasks/999')
        assert response.status_code == 404
        assert 'error' in response.json

    def test_delete_last_task(self, client, temp_db):
        """Test deleting the last remaining task."""
        tasks = [{"id": 1, "title": "Only Task", "done": False}]
        with open(temp_db, 'w') as f:
            json.dump(tasks, f)

        response = client.delete('/tasks/1')
        assert response.status_code == 200

        get_response = client.get('/tasks')
        assert get_response.json == []


class TestTaskService:
    """Tests for task_db module functions."""

    def test_get_all_empty_file(self, temp_db):
        """Test get_all with non-existent file."""
        result = task_db.get_all()
        assert result == []

    def test_create_task(self, temp_db):
        """Test creating a task via database."""
        task = task_db.create("Test Task")
        assert task['title'] == "Test Task"
        assert task['done'] is False
        assert task['id'] == 1

    def test_update_task_service(self, temp_db):
        """Test updating a task via database."""
        task_db.create("Original")
        updated = task_db.update(1, title="Updated", done=True)

        assert updated['title'] == "Updated"
        assert updated['done'] is True

    def test_update_nonexistent_task(self, temp_db):
        """Test updating non-existent task returns None."""
        result = task_db.update(999, title="Test")
        assert result is None

    def test_delete_task_service(self, temp_db):
        """Test deleting a task via database."""
        task_db.create("Task to Delete")
        deleted = task_db.delete(1)

        assert deleted is not None
        assert deleted['id'] == 1
        assert task_db.get_all() == []

    def test_delete_nonexistent_task(self, temp_db):
        """Test deleting non-existent task returns None."""
        result = task_db.delete(999)
        assert result is None


class TestEndToEnd:
    """End-to-end integration tests."""

    def test_complete_workflow(self, client, temp_db):
        """Test complete CRUD workflow."""
        # Create tasks
        task1 = client.post('/tasks', json={'title': 'Task 1'}).json
        task2 = client.post('/tasks', json={'title': 'Task 2'}).json
        task3 = client.post('/tasks', json={'title': 'Task 3'}).json

        # Get all tasks
        tasks = client.get('/tasks').json
        assert len(tasks) == 3

        # Update task
        updated = client.patch(
            f'/tasks/{task2["id"]}',
            json={'done': True}
        ).json
        assert updated['done'] is True

        # Delete task
        client.delete(f'/tasks/{task1["id"]}')

        # Verify final state
        final_tasks = client.get('/tasks').json
        assert len(final_tasks) == 2
        assert final_tasks[0]['id'] == task2['id']
        assert final_tasks[0]['done'] is True
        assert final_tasks[1]['id'] == task3['id']

    def test_task_persistence(self, client, temp_db):
        """Test that tasks persist to file."""
        client.post('/tasks', json={'title': 'Persistent Task'})

        with open(temp_db, 'r') as f:
            data = json.load(f)

        assert len(data) == 1
        assert data[0]['title'] == 'Persistent Task'
