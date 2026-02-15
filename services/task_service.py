import json
import os
from utils.logger import log_action

DB_FILE = 'data/tasks.json'

def get_all():
    if not os.path.exists(DB_FILE): return []
    with open(DB_FILE, 'r') as f:
        return json.load(f)

def create(title):
    tasks = get_all()
    new_task = {"id": len(tasks) + 1, "title": title, "done": False}
    tasks.append(new_task)
    with open(DB_FILE, 'w') as f:
        json.dump(tasks, f)
    log_action(f"Created task: {title}")
    return new_task

def delete(task_id):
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
