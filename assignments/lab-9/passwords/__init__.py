import os
import sqlite3

from flask import Flask, request

from . import db


def create_app(test_config=None):
    """Application factory: build and configure a new Flask app.

    Flask's dev server, gunicorn, and the tests all call this to get an app.
    """
    app = Flask(__name__, instance_relative_config=True)
    app.config.update(
        SEND_FILE_MAX_AGE_DEFAULT=0,
        DATABASE=os.path.join(app.instance_path, 'passwords.sqlite3'),
    )
    if test_config is not None:
        app.config.update(test_config)

    os.makedirs(app.instance_path, exist_ok=True)
    db.init_app(app)

    @app.route('/')
    def index():
        return app.send_static_file('index.html')

    # ------------------------------ API ROUTES ------------------------------

    @app.route('/api/signup', methods=['POST'])
    def signup():
        body = request.get_json()
        username = body['username']
        password = body['password']

        # TODO (Stage 1): Never store the password itself. Store an argon2id
        # hash of it instead.
        query = "INSERT INTO users (username, password) VALUES (?, ?)"
        try:
            connection = db.get_db()
            connection.execute(query, (username, password))
            connection.commit()
            return {}, 201
        except sqlite3.IntegrityError:
            # The username is the primary key, so it's already taken
            return {"username": username}, 409

    @app.route('/api/login', methods=['POST'])
    def login():
        body = request.get_json()
        username = body['username']
        password = body['password']

        query = "SELECT password FROM users WHERE username = ?"
        row = db.get_db().execute(query, (username,)).fetchone()

        # TODO (Stage 1): Check the password against its stored argon2id hash
        if row is not None and row['password'] == password:
            return {}, 200
        return {}, 401

    return app
