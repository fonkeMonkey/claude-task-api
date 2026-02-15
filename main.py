from flask import Flask, jsonify, request
from routes import task_routes

app = Flask(__name__)
app.register_blueprint(task_routes.bp)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
