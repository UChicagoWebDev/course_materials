import os
import tempfile

import pytest

from passwords import create_app
from passwords.db import init_db


@pytest.fixture
def app():
    """A fresh app with an empty database in a temporary file."""
    db_fd, db_path = tempfile.mkstemp()
    app = create_app({'TESTING': True, 'DATABASE': db_path})
    with app.app_context():
        init_db()
    yield app
    os.close(db_fd)
    os.unlink(db_path)


@pytest.fixture
def client(app):
    """A test client that sends requests to the app without a real server."""
    return app.test_client()
