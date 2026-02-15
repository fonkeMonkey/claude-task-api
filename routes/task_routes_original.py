"""
Task API routes
Defines all HTTP endpoints for task management
"""
from flask import Blueprint, jsonify, request
from database import task_db

bp = Blueprint('tasks', __name__)


def validate_tags(tags):
    """
    Validate that tags is an array of strings

    Args:
        tags: Value to validate

    Returns:
        tuple: (is_valid, error_message)
    """
    if tags is None:
        return True, None

    if not isinstance(tags, list):
        return False, "Tags must be an array"

    if not all(isinstance(tag, str) for tag in tags):
        return False, "All tags must be strings"

    return True, None


@bp.route('/tasks', methods=['GET'])
def get_tasks():
    """Get all tasks, optionally filtered by tags"""
    # Get tag filters from query parameters
    tag_filters = request.args.getlist('tag')

    if tag_filters:
        tasks = task_db.get_by_tags(tag_filters)
    else:
        tasks = task_db.get_all()

    return jsonify(tasks)


@bp.route('/tasks', methods=['POST'])
def add_task():
    """Create a new task"""
    data = request.json
    if not data or 'title' not in data:
        return jsonify({"error": "Title is required"}), 400

    tags = data.get('tags')

    # Validate tags if provided
    is_valid, error_msg = validate_tags(tags)
    if not is_valid:
        return jsonify({"error": error_msg}), 400

    return jsonify(task_db.create(data['title'], tags=tags))


@bp.route('/tasks/<int:task_id>', methods=['PATCH'])
def update_task(task_id):
    """Update an existing task"""
    data = request.json
    title = data.get('title')
    done = data.get('done')
    tags = data.get('tags')

    # Validate tags if provided
    if 'tags' in data:
        is_valid, error_msg = validate_tags(tags)
        if not is_valid:
            return jsonify({"error": error_msg}), 400

    updated = task_db.update(task_id, title=title, done=done, tags=tags)
    if updated:
        return jsonify(updated)
    return jsonify({"error": "Task not found"}), 404


@bp.route('/tasks/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    """Delete a task"""
    deleted = task_db.delete(task_id)
    if deleted:
        return jsonify(deleted)
    return jsonify({"error": "Task not found"}), 404
