"""
Application configuration
"""
import os

# Database configuration
DB_FILE = os.getenv('DB_FILE', 'data/tasks.json')

# Server configuration
HOST = os.getenv('HOST', '127.0.0.1')
PORT = int(os.getenv('PORT', 5001))
DEBUG = os.getenv('DEBUG', 'True') == 'True'

# Application settings
APP_NAME = 'Task API'
VERSION = '1.0.0'
