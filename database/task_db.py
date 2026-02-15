"""
Task database operations - PATCHED VERSION
Handles all CRUD operations with robust error handling
"""
import json
import os
import fcntl
import tempfile
import shutil
from config import DB_FILE
from utils.logger import log_action


class DatabaseError(Exception):
    """Custom exception for database errors"""
    pass


def _acquire_lock(file_handle):
    """
    Acquire exclusive lock on file to prevent race conditions

    Args:
        file_handle: Open file handle
    """
    try:
        fcntl.flock(file_handle.fileno(), fcntl.LOCK_EX)
    except (IOError, OSError) as e:
        raise DatabaseError(f"Failed to acquire file lock: {e}")


def _release_lock(file_handle):
    """
    Release file lock

    Args:
        file_handle: Open file handle
    """
    try:
        fcntl.flock(file_handle.fileno(), fcntl.LOCK_UN)
    except (IOError, OSError):
        pass  # Ignore unlock errors


def _save_tasks(tasks):
    """
    Helper function to save tasks to the database file with atomic writes

    Args:
        tasks (list): List of tasks to save

    Raises:
        DatabaseError: If save operation fails
    """
    try:
        # Ensure directory exists
        os.makedirs(os.path.dirname(DB_FILE), exist_ok=True)

        # Write to temporary file first (atomic operation)
        temp_fd, temp_path = tempfile.mkstemp(
            dir=os.path.dirname(DB_FILE),
            prefix='.tasks_',
            suffix='.json.tmp'
        )

        try:
            with os.fdopen(temp_fd, 'w') as temp_file:
                # Acquire lock
                _acquire_lock(temp_file)

                try:
                    json.dump(tasks, temp_file, indent=2)
                    temp_file.flush()
                    os.fsync(temp_file.fileno())  # Force write to disk
                finally:
                    _release_lock(temp_file)

            # Atomic replace
            shutil.move(temp_path, DB_FILE)

        except Exception as e:
            # Clean up temp file on error
            if os.path.exists(temp_path):
                try:
                    os.remove(temp_path)
                except:
                    pass
            raise DatabaseError(f"Failed to save tasks: {e}")

    except OSError as e:
        if e.errno == 28:  # ENOSPC - No space left on device
            raise DatabaseError("Disk full: Unable to save tasks")
        elif e.errno == 13:  # EACCES - Permission denied
            raise DatabaseError("Permission denied: Unable to write to database")
        else:
            raise DatabaseError(f"File system error: {e}")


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


def _get_next_id(tasks):
    """
    Get the next available ID (max ID + 1)
    This prevents duplicate IDs after deletions

    Args:
        tasks (list): List of existing tasks

    Returns:
        int: Next available ID
    """
    if not tasks:
        return 1
    return max(task['id'] for task in tasks) + 1


def get_all():
    """
    Retrieve all tasks from the database

    Returns:
        list: List of task dictionaries

    Raises:
        DatabaseError: If critical read error occurs
    """
    if not os.path.exists(DB_FILE):
        return []

    try:
        with open(DB_FILE, 'r') as f:
            # Acquire shared lock for reading
            try:
                fcntl.flock(f.fileno(), fcntl.LOCK_SH)
            except:
                pass  # Continue without lock if not supported

            try:
                content = f.read()
                if not content:
                    return []
                return json.loads(content)
            finally:
                try:
                    fcntl.flock(f.fileno(), fcntl.LOCK_UN)
                except:
                    pass

    except json.JSONDecodeError as e:
        # Corrupted JSON - log error and return empty
        log_action(f"ERROR: Corrupted JSON in database: {e}")
        return []
    except PermissionError:
        raise DatabaseError("Permission denied: Unable to read database")
    except OSError as e:
        raise DatabaseError(f"File system error reading database: {e}")


def create(title, tags=None):
    """
    Create a new task

    Args:
        title (str): Task title
        tags (list, optional): List of tags for the task

    Returns:
        dict: Created task with id, title, done status, and tags

    Raises:
        DatabaseError: If create operation fails
    """
    try:
        tasks = get_all()
        new_task = {
            "id": _get_next_id(tasks),  # Use max ID + 1
            "title": title,
            "done": False,
            "tags": tags if tags is not None else []
        }
        tasks.append(new_task)
        _save_tasks(tasks)
        log_action(f"Created task: {title}")
        return new_task
    except DatabaseError:
        raise  # Re-raise database errors
    except Exception as e:
        raise DatabaseError(f"Failed to create task: {e}")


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

    Raises:
        DatabaseError: If update operation fails
    """
    try:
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
    except DatabaseError:
        raise  # Re-raise database errors
    except Exception as e:
        raise DatabaseError(f"Failed to update task: {e}")


def get_by_tags(tags):
    """
    Get tasks that have ALL specified tags (AND logic)

    Args:
        tags (list): List of tags to filter by

    Returns:
        list: List of tasks that contain all specified tags

    Raises:
        DatabaseError: If read operation fails
    """
    try:
        all_tasks = get_all()
        if not tags:
            return all_tasks

        # Use list comprehension for cleaner code
        return [
            task for task in all_tasks
            if all(tag in task.get('tags', []) for tag in tags)
        ]
    except DatabaseError:
        raise  # Re-raise database errors
    except Exception as e:
        raise DatabaseError(f"Failed to filter tasks: {e}")


def delete(task_id):
    """
    Delete a task by ID

    Args:
        task_id (int): Task ID

    Returns:
        dict: Deleted task or None if not found

    Raises:
        DatabaseError: If delete operation fails
    """
    try:
        tasks = get_all()
        task_to_delete = _find_task_by_id(tasks, task_id)

        if task_to_delete:
            tasks.remove(task_to_delete)
            _save_tasks(tasks)
            log_action(f"Deleted task: {task_to_delete['title']}")
            return task_to_delete
        return None
    except DatabaseError:
        raise  # Re-raise database errors
    except Exception as e:
        raise DatabaseError(f"Failed to delete task: {e}")
