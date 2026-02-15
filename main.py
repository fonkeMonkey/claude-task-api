"""
Task API - Flask Application Entry Point
"""
from flask import Flask
from routes import task_routes
from config import DEBUG, HOST, PORT

app = Flask(__name__)
app.register_blueprint(task_routes.bp)

if __name__ == '__main__':
    app.run(debug=DEBUG, host=HOST, port=PORT)
