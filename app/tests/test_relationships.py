
from app.models.user import User
from app.models.note import Note


def test_user_notes_relationship(db):

    # Create user
    user = User(
        name="Test User",
        email="relationship@example.com",
        password="hashed_password"
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    # Create two notes for the user
    note1 = Note(
        title="FastAPI",
        content="Learning FastAPI",
        category="Learning",
        user_id=user.id
    )

    note2 = Note(
        title="SQLAlchemy",
        content="Learning ORM relationships",
        category="Learning",
        user_id=user.id
    )

    db.add_all([note1, note2])
    db.commit()

    # Verify relationships
    assert len(user.notes) == 2

    assert note1.user.name == "Test User"
    assert note2.user.name == "Test User"
