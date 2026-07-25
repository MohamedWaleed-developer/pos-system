from database import SessionLocal
from user_model import User
from security import verify_password


def authenticate_user(username: str, password: str):
    session = SessionLocal()
    try:
        user = session.query(User).filter(
            User.username == username,
            User.is_active == True
        ).first()

        if not user:
            return None

        if not verify_password(password, user.password_hash):
            return None

        return user
    finally:
        session.close()
