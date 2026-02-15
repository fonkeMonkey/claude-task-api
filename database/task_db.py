"""
Task database operations
Handles all CRUD operations for tasks using JSON file storage
"""
import json
import os
from config import DB_FILE
from utils.logger import log_action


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


def create(title):
    """
    Create a new task

    Args:
        title (str): Task title

    Returns:
        dict: Created task with id, title, and done status
    """
    tasks = get_all()
    new_task = {"id": len(tasks) + 1, "title": title, "done": False}
    tasks.append(new_task)

    # Ensure directory exists
    os.makedirs(os.path.dirname(DB_FILE), exist_ok=True)

    with open(DB_FILE, 'w') as f:
        json.dump(tasks, f)
    log_action(f"Created task: {title}")
    return new_task


def update(task_id, title=None, done=None):
    """
    Update an existing task

    Args:
        task_id (int): Task ID
        title (str, optional): New title
        done (bool, optional): New done status

    Returns:
        dict: Updated task or None if not found
    """
    tasks = get_all()
    task_to_update = None
    for task in tasks:
        if task['id'] == task_id:
            task_to_update = task
            break

    if task_to_update:
        if title is not None:
            task_to_update['title'] = title
        if done is not None:
            task_to_update['done'] = done

        with open(DB_FILE, 'w') as f:
            json.dump(tasks, f)
        log_action(f"Updated task: {task_to_update['title']}")
        return task_to_update
    return None


def delete(task_id):
    """
    Delete a task by ID

    Args:
        task_id (int): Task ID

    Returns:
        dict: Deleted task or None if not found
    """
    tasks = get_all()
    task_to_delete = None
    for task in tasks:
        if task['id'] == task_id:
            task_to_delete = task
            break

    if task_to_delete:
        tasks.remove(task_to_delete)
        with open(DB_FILE, 'w') as f:
            json.dump(tasks, f)
        log_action(f"Deleted task: {task_to_delete['title']}")
        return task_to_delete
    return None
