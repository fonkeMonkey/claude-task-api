"""
Test cases for task tagging feature
Following TDD - these tests should FAIL initially
"""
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


class TestTaskTags:
    """Tests for task tagging feature."""

    def test_create_task_with_tags(self, client, temp_db):
        """Test creating a task with tags."""
        response = client.post(
            '/tasks',
            json={'title': 'Buy groceries', 'tags': ['home', 'shopping']},
            content_type='application/json'
        )
        assert response.status_code == 201  # Changed from 200 to 201 (Created)
        assert 'tags' in response.json
        assert response.json['tags'] == ['home', 'shopping']

    def test_create_task_without_tags(self, client, temp_db):
        """Test creating a task without tags defaults to empty array."""
        response = client.post(
            '/tasks',
            json={'title': 'Simple task'},
            content_type='application/json'
        )
        assert response.status_code == 201  # Changed from 200 to 201 (Created)
        assert 'tags' in response.json
        assert response.json['tags'] == []

    def test_update_task_add_tags(self, client, temp_db):
        """Test adding tags to an existing task."""
        # Create task without tags
        create_response = client.post('/tasks', json={'title': 'Task 1'})
        task_id = create_response.json['id']

        # Add tags
        update_response = client.patch(
            f'/tasks/{task_id}',
            json={'tags': ['work', 'urgent']},
            content_type='application/json'
        )
        assert update_response.status_code == 200
        assert update_response.json['tags'] == ['work', 'urgent']

    def test_update_task_modify_tags(self, client, temp_db):
        """Test modifying tags of an existing task."""
        # Create task with tags
        create_response = client.post(
            '/tasks',
            json={'title': 'Task 1', 'tags': ['old', 'tag']}
        )
        task_id = create_response.json['id']

        # Update tags
        update_response = client.patch(
            f'/tasks/{task_id}',
            json={'tags': ['new', 'tags']},
            content_type='application/json'
        )
        assert update_response.status_code == 200
        assert update_response.json['tags'] == ['new', 'tags']

    def test_get_tasks_includes_tags(self, client, temp_db):
        """Test that getting all tasks includes tags."""
        client.post('/tasks', json={'title': 'Task 1', 'tags': ['work']})
        client.post('/tasks', json={'title': 'Task 2', 'tags': ['home']})

        response = client.get('/tasks')
        assert response.status_code == 200
        tasks = response.json

        assert len(tasks) == 2
        assert 'tags' in tasks[0]
        assert 'tags' in tasks[1]

    def test_filter_tasks_by_single_tag(self, client, temp_db):
        """Test filtering tasks by a single tag."""
        client.post('/tasks', json={'title': 'Work Task', 'tags': ['work']})
        client.post('/tasks', json={'title': 'Home Task', 'tags': ['home']})
        client.post('/tasks', json={'title': 'Mixed Task', 'tags': ['work', 'home']})

        response = client.get('/tasks?tag=work')
        assert response.status_code == 200
        tasks = response.json

        assert len(tasks) == 2
        for task in tasks:
            assert 'work' in task['tags']

    def test_filter_tasks_by_multiple_tags(self, client, temp_db):
        """Test filtering tasks by multiple tags (AND logic)."""
        client.post('/tasks', json={'title': 'Task 1', 'tags': ['work', 'urgent']})
        client.post('/tasks', json={'title': 'Task 2', 'tags': ['work']})
        client.post('/tasks', json={'title': 'Task 3', 'tags': ['urgent']})

        response = client.get('/tasks?tag=work&tag=urgent')
        assert response.status_code == 200
        tasks = response.json

        assert len(tasks) == 1
        assert 'work' in tasks[0]['tags']
        assert 'urgent' in tasks[0]['tags']

    def test_tags_persist_to_database(self, client, temp_db):
        """Test that tags are persisted to the JSON file."""
        client.post('/tasks', json={'title': 'Task with tags', 'tags': ['test']})

        with open(temp_db, 'r') as f:
            data = json.load(f)

        assert len(data) == 1
        assert 'tags' in data[0]
        assert data[0]['tags'] == ['test']

    def test_tags_validation_must_be_array(self, client, temp_db):
        """Test that tags must be an array."""
        response = client.post(
            '/tasks',
            json={'title': 'Task', 'tags': 'not-an-array'},
            content_type='application/json'
        )
        assert response.status_code == 400
        assert 'error' in response.json

    def test_tags_must_be_strings(self, client, temp_db):
        """Test that tags array must contain strings."""
        response = client.post(
            '/tasks',
            json={'title': 'Task', 'tags': [1, 2, 3]},
            content_type='application/json'
        )
        assert response.status_code == 400
        assert 'error' in response.json


class TestTagsDatabaseLayer:
    """Tests for tags in database layer."""

    def test_create_task_with_tags_db(self, temp_db):
        """Test creating task with tags via database."""
        task = task_db.create("Test task", tags=['work', 'urgent'])
        assert task['tags'] == ['work', 'urgent']

    def test_create_task_default_empty_tags_db(self, temp_db):
        """Test creating task without tags defaults to empty array."""
        task = task_db.create("Test task")
        assert task['tags'] == []

    def test_update_task_tags_db(self, temp_db):
        """Test updating task tags via database."""
        task = task_db.create("Test task", tags=['old'])
        updated = task_db.update(task['id'], tags=['new', 'tags'])

        assert updated['tags'] == ['new', 'tags']

    def test_get_all_with_tags_db(self, temp_db):
        """Test that get_all returns tasks with tags."""
        task_db.create("Task 1", tags=['work'])
        task_db.create("Task 2", tags=['home'])

        tasks = task_db.get_all()
        assert len(tasks) == 2
        assert all('tags' in task for task in tasks)

    def test_filter_by_tag_db(self, temp_db):
        """Test filtering tasks by tag via database."""
        task_db.create("Work task", tags=['work'])
        task_db.create("Home task", tags=['home'])
        task_db.create("Mixed task", tags=['work', 'home'])

        filtered = task_db.get_by_tags(['work'])
        assert len(filtered) == 2

    def test_filter_by_multiple_tags_db(self, temp_db):
        """Test filtering by multiple tags (AND logic)."""
        task_db.create("Task 1", tags=['work', 'urgent'])
        task_db.create("Task 2", tags=['work'])
        task_db.create("Task 3", tags=['urgent'])

        filtered = task_db.get_by_tags(['work', 'urgent'])
        assert len(filtered) == 1
        assert set(filtered[0]['tags']) >= {'work', 'urgent'}
