"""
Task database operations
Handles all CRUD operations for tasks using JSON file storage
"""
import json
import os
from config import DB_FILE
from utils.logger import log_action


def _save_tasks(tasks):
    """
    Helper function to save tasks to the database file

    Args:
        tasks (list): List of tasks to save
    """
    # Ensure directory exists
    os.makedirs(os.path.dirname(DB_FILE), exist_ok=True)

    with open(DB_FILE, 'w') as f:
        json.dump(tasks, f, indent=2)


def _find_task_by_id(tasks, task_id):
    """
    Helper function to find a task by ID

    Args:
        tasks (list): List of tasks
        task_id (int): Task ID to find

    Returns:
        dict or None: Task if found, None otherwise
    """
    return next((task for task in tasks if task['id'] == task_id), None)


def get_all():
    """
    Retrieve all tasks from the database

    Returns:
        list: List of task dictionaries
    """
    if not os.path.exists(DB_FILE):
        return []
    try:
        with open(DB_FILE, 'r') as f:
            content = f.read()
            if not content:
                return []
            return json.loads(content)
    except (json.JSONDecodeError, ValueError):
        return []


def create(title, tags=None):
    """
    Create a new task

    Args:
        title (str): Task title
        tags (list, optional): List of tags for the task

    Returns:
        dict: Created task with id, title, done status, and tags
    """
    tasks = get_all()
    new_task = {
        "id": len(tasks) + 1,
        "title": title,
        "done": False,
        "tags": tags if tags is not None else []
    }
    tasks.append(new_task)
    _save_tasks(tasks)
    log_action(f"Created task: {title}")
    return new_task


def update(task_id, title=None, done=None, tags=None):
    """
    Update an existing task

    Args:
        task_id (int): Task ID
        title (str, optional): New title
        done (bool, optional): New done status
        tags (list, optional): New tags list

    Returns:
        dict: Updated task or None if not found
    """
    tasks = get_all()
    task_to_update = _find_task_by_id(tasks, task_id)

    if task_to_update:
        if title is not None:
            task_to_update['title'] = title
        if done is not None:
            task_to_update['done'] = done
        if tags is not None:
            task_to_update['tags'] = tags

        _save_tasks(tasks)
        log_action(f"Updated task: {task_to_update['title']}")
        return task_to_update
    return None


def get_by_tags(tags):
    """
    Get tasks that have ALL specified tags (AND logic)

    Args:
        tags (list): List of tags to filter by

    Returns:
        list: List of tasks that contain all specified tags
    """
    all_tasks = get_all()
    if not tags:
        return all_tasks

    # Use list comprehension for cleaner code
    return [
        task for task in all_tasks
        if all(tag in task.get('tags', []) for tag in tags)
    ]


def delete(task_id):
    """
    Delete a task by ID

    Args:
        task_id (int): Task ID

    Returns:
        dict: Deleted task or None if not found
    """
    tasks = get_all()
    task_to_delete = _find_task_by_id(tasks, task_id)

    if task_to_delete:
        tasks.remove(task_to_delete)
        _save_tasks(tasks)
        log_action(f"Deleted task: {task_to_delete['title']}")
        return task_to_delete
    return None
