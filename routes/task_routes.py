from flask import Blueprint, jsonify, request
from services import task_service

bp = Blueprint('tasks', __name__)

@bp.route('/tasks', methods=['GET'])
def get_tasks():
    return jsonify(task_service.get_all())

@bp.route('/tasks', methods=['POST'])
def add_task():
    data = request.json
    return jsonify(task_service.create(data['title']))

@bp.route('/tasks/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    deleted = task_service.delete(task_id)
    if deleted:
        return jsonify(deleted)
    return jsonify({"error": "Task not found"}), 404
