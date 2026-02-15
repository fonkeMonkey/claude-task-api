from flask import Blueprint, jsonify, request
from services import task_service

bp = Blueprint('tasks', __name__)

@bp.route('/tasks', methods=['GET'])
def get_tasks():
    return jsonify(task_service.get_all())

@bp.route('/tasks', methods=['POST'])
def add_task():
    data = request.json
    if not data or 'title' not in data:
        return jsonify({"error": "Title is required"}), 400
    return jsonify(task_service.create(data['title']))

@bp.route('/tasks/<int:task_id>', methods=['PATCH'])
def update_task(task_id):
    data = request.json
    title = data.get('title')
    done = data.get('done')

    updated = task_service.update(task_id, title=title, done=done)
    if updated:
        return jsonify(updated)
    return jsonify({"error": "Task not found"}), 404

@bp.route('/tasks/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    deleted = task_service.delete(task_id)
    if deleted:
        return jsonify(deleted)
    return jsonify({"error": "Task not found"}), 404
