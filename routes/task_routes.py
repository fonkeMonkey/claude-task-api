"""
Task API routes
Defines all HTTP endpoints for task management
"""
from flask import Blueprint, jsonify, request
from database import task_db

bp = Blueprint('tasks', __name__)


@bp.route('/tasks', methods=['GET'])
def get_tasks():
    """Get all tasks"""
    return jsonify(task_db.get_all())


@bp.route('/tasks', methods=['POST'])
def add_task():
    """Create a new task"""
    data = request.json
    if not data or 'title' not in data:
        return jsonify({"error": "Title is required"}), 400
    return jsonify(task_db.create(data['title']))


@bp.route('/tasks/<int:task_id>', methods=['PATCH'])
def update_task(task_id):
    """Update an existing task"""
    data = request.json
    title = data.get('title')
    done = data.get('done')

    updated = task_db.update(task_id, title=title, done=done)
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
