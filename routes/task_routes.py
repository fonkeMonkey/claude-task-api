"""
Task API routes - PATCHED VERSION
Defines all HTTP endpoints with robust error handling
"""
from flask import Blueprint, jsonify, request
from database import task_db

bp = Blueprint('tasks', __name__)


# Configuration
MAX_TITLE_LENGTH = 1000
MAX_TAGS_COUNT = 100
MAX_TAG_LENGTH = 50


class ValidationError(Exception):
    """Custom exception for validation errors"""
    pass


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

    if len(tags) > MAX_TAGS_COUNT:
        return False, f"Too many tags (max {MAX_TAGS_COUNT})"

    for tag in tags:
        if not isinstance(tag, str):
            return False, "All tags must be strings"
        if len(tag) > MAX_TAG_LENGTH:
            return False, f"Tag too long (max {MAX_TAG_LENGTH} characters)"
        if not tag.strip():
            return False, "Tags cannot be empty or whitespace only"

    return True, None


def validate_title(title):
    """
    Validate task title

    Args:
        title: Title to validate

    Raises:
        ValidationError: If validation fails
    """
    if title is None:
        raise ValidationError("Title cannot be null")

    if not isinstance(title, str):
        raise ValidationError("Title must be a string")

    if not title.strip():
        raise ValidationError("Title cannot be empty or whitespace only")

    if len(title) > MAX_TITLE_LENGTH:
        raise ValidationError(f"Title too long (max {MAX_TITLE_LENGTH} characters)")


def handle_database_error(error):
    """
    Handle database errors gracefully

    Args:
        error: DatabaseError exception

    Returns:
        tuple: (response, status_code)
    """
    error_msg = str(error)

    if "Permission denied" in error_msg:
        return jsonify({"error": "Database permission error", "details": error_msg}), 503
    elif "Disk full" in error_msg:
        return jsonify({"error": "Server disk full", "details": "Unable to save data"}), 507
    elif "Corrupted" in error_msg:
        return jsonify({"error": "Database corrupted", "details": "Contact administrator"}), 500
    else:
        return jsonify({"error": "Database error", "details": error_msg}), 500


@bp.errorhandler(ValidationError)
def handle_validation_error(error):
    """Handle validation errors"""
    return jsonify({"error": str(error)}), 400


@bp.errorhandler(task_db.DatabaseError)
def handle_db_error(error):
    """Handle database errors"""
    return handle_database_error(error)


@bp.errorhandler(Exception)
def handle_unexpected_error(error):
    """Handle unexpected errors"""
    # Log the error but don't expose details to client
    return jsonify({"error": "Internal server error"}), 500


@bp.route('/tasks', methods=['GET'])
def get_tasks():
    """Get all tasks, optionally filtered by tags"""
    try:
        # Get tag filters from query parameters
        tag_filters = request.args.getlist('tag')

        if tag_filters:
            tasks = task_db.get_by_tags(tag_filters)
        else:
            tasks = task_db.get_all()

        return jsonify(tasks), 200

    except task_db.DatabaseError as e:
        return handle_database_error(e)
    except Exception as e:
        return jsonify({"error": "Failed to retrieve tasks"}), 500


@bp.route('/tasks/<int:task_id>', methods=['GET'])
def get_task(task_id):
    """Get a single task by ID"""
    try:
        tasks = task_db.get_all()
        for task in tasks:
            if task['id'] == task_id:
                return jsonify(task), 200
        return jsonify({"error": "Task not found"}), 404

    except task_db.DatabaseError as e:
        return handle_database_error(e)
    except Exception as e:
        return jsonify({"error": "Failed to retrieve task"}), 500


@bp.route('/tasks', methods=['POST'])
def add_task():
    """Create a new task"""
    try:
        # Validate content type
        if not request.is_json:
            return jsonify({"error": "Content-Type must be application/json"}), 415

        # Try to parse JSON - catch malformed JSON
        try:
            data = request.json
        except Exception:
            return jsonify({"error": "Invalid JSON format"}), 400

        if not data:
            return jsonify({"error": "Request body is required"}), 400

        # Validate required fields
        if 'title' not in data:
            return jsonify({"error": "Title is required"}), 400

        # Validate title
        validate_title(data['title'])

        # Get and validate tags
        tags = data.get('tags')
        is_valid, error_msg = validate_tags(tags)
        if not is_valid:
            return jsonify({"error": error_msg}), 400

        # Create task
        task = task_db.create(data['title'].strip(), tags=tags)
        return jsonify(task), 201

    except ValidationError as e:
        return jsonify({"error": str(e)}), 400
    except task_db.DatabaseError as e:
        return handle_database_error(e)
    except Exception as e:
        return jsonify({"error": "Failed to create task"}), 500


@bp.route('/tasks/<int:task_id>', methods=['PATCH'])
def update_task(task_id):
    """Update an existing task"""
    try:
        # Validate content type
        if not request.is_json:
            return jsonify({"error": "Content-Type must be application/json"}), 415

        data = request.json
        if not data:
            return jsonify({"error": "Request body is required"}), 400

        # Get update fields
        title = data.get('title')
        done = data.get('done')
        tags = data.get('tags')

        # Validate title if provided
        if title is not None:
            validate_title(title)
            title = title.strip()

        # Validate tags if provided
        if 'tags' in data:
            is_valid, error_msg = validate_tags(tags)
            if not is_valid:
                return jsonify({"error": error_msg}), 400

        # Validate done if provided
        if done is not None and not isinstance(done, bool):
            return jsonify({"error": "Done must be a boolean"}), 400

        # Update task
        updated = task_db.update(task_id, title=title, done=done, tags=tags)

        if updated:
            return jsonify(updated), 200
        return jsonify({"error": "Task not found"}), 404

    except ValidationError as e:
        return jsonify({"error": str(e)}), 400
    except task_db.DatabaseError as e:
        return handle_database_error(e)
    except Exception as e:
        return jsonify({"error": "Failed to update task"}), 500


@bp.route('/tasks/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    """Delete a task"""
    try:
        deleted = task_db.delete(task_id)

        if deleted:
            return jsonify(deleted), 200
        return jsonify({"error": "Task not found"}), 404

    except task_db.DatabaseError as e:
        return handle_database_error(e)
    except Exception as e:
        return jsonify({"error": "Failed to delete task"}), 500


@bp.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    try:
        # Try to read from database
        task_db.get_all()
        return jsonify({"status": "healthy", "database": "connected"}), 200
    except task_db.DatabaseError as e:
        return jsonify({"status": "unhealthy", "database": "error", "details": str(e)}), 503
    except Exception:
        return jsonify({"status": "unhealthy"}), 503
