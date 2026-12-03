
def create_user_and_token(client, email, name):
    # Register user
    register_response = client.post(
        "/api/auth/register",
        json={
            "name": name,
            "email": email,
            "password": "password123"
        }
    )

    assert register_response.status_code == 200

    # Login user
    login_response = client.post(
        "/api/auth/login",
        json={
            "email": email,
            "password": "password123"
        }
    )

    assert login_response.status_code == 200

    return login_response.json()["access_token"]


def create_note(client, token, title, content, category="General"):
    return client.post(
        "/api/notes",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "title": title,
            "content": content,
            "category": category
        }
    )


def test_create_note(client):
    token = create_user_and_token(
        client, "user1@example.com", "User One"
    )

    response = create_note(
        client, token, "Learning FastAPI", "Understanding APIs", "Learning"
    )

    assert response.status_code == 200
    assert response.json()["note"]["title"] == "Learning FastAPI"


def test_create_note_without_token(client):
    response = client.post(
        "/api/notes",
        json={
            "title": "Test Note",
            "content": "Testing without authentication",
            "category": "Testing"
        }
    )

    assert response.status_code == 401


def test_get_user_notes(client):
    token = create_user_and_token(
        client, "user1@example.com", "User One"
    )

    create_note(client, token, "Note One", "First note")
    create_note(client, token, "Note Two", "Second note")

    response = client.get(
        "/api/notes",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    assert response.json()["total"] == 2
    assert len(response.json()["items"]) == 2


def test_update_own_note(client):
    token = create_user_and_token(
        client, "user1@example.com", "User One"
    )

    create_response = create_note(
        client, token, "Original Title", "Original content"
    )

    note_id = create_response.json()["note"]["id"]

    response = client.patch(
        f"/api/notes/{note_id}",
        headers={"Authorization": f"Bearer {token}"},
        json={"title": "Updated Title"}
    )

    assert response.status_code == 200
    assert response.json()["note"]["title"] == "Updated Title"


def test_delete_own_note(client):
    token = create_user_and_token(
        client, "user1@example.com", "User One"
    )

    create_response = create_note(
        client, token, "Delete Me", "This note will be deleted"
    )

    note_id = create_response.json()["note"]["id"]

    response = client.delete(
        f"/api/notes/{note_id}",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200

    # Verify note no longer exists
    get_response = client.get(
        f"/api/notes/{note_id}",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert get_response.status_code == 404


def test_user_cannot_access_another_users_note(client):
    # Create User A
    token_a = create_user_and_token(
        client, "usera@example.com", "User A"
    )

    # User A creates a note
    create_response = create_note(
        client, token_a, "Private Note", "This belongs to User A"
    )

    note_id = create_response.json()["note"]["id"]

    # Create User B
    token_b = create_user_and_token(
        client, "userb@example.com", "User B"
    )

    # User B attempts to access User A's note
    response = client.get(
        f"/api/notes/{note_id}",
        headers={"Authorization": f"Bearer {token_b}"}
    )

    assert response.status_code == 404


def test_user_cannot_update_another_users_note(client):
    token_a = create_user_and_token(
        client, "usera@example.com", "User A"
    )

    create_response = create_note(
        client, token_a, "Private Note", "Original content"
    )

    note_id = create_response.json()["note"]["id"]

    token_b = create_user_and_token(
        client, "userb@example.com", "User B"
    )

    response = client.patch(
        f"/api/notes/{note_id}",
        headers={"Authorization": f"Bearer {token_b}"},
        json={"title": "Hacked Title"}
    )

    assert response.status_code == 404


def test_user_cannot_delete_another_users_note(client):
    token_a = create_user_and_token(
        client, "usera@example.com", "User A"
    )

    create_response = create_note(
        client, token_a, "Private Note", "Original content"
    )

    note_id = create_response.json()["note"]["id"]

    token_b = create_user_and_token(
        client, "userb@example.com", "User B"
    )

    response = client.delete(
        f"/api/notes/{note_id}",
        headers={"Authorization": f"Bearer {token_b}"}
    )

    assert response.status_code == 404
