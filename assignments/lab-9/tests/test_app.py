def test_index(client):
    """Serves the single-page app at /"""
    response = client.get('/')
    assert response.status_code == 200
    assert b'<title>Single-Page Login and Signup</title>' in response.data


# TODO (Stage 2): Add tests for signup and login. See README.md for the list.
