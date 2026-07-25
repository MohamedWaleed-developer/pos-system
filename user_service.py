from database import SessionLocal
from user_model import User
from security import hash_password


def get_all_users():
    session = SessionLocal()
    try:
        return session.query(User).order_by(User.id.desc()).all()
    finally:
        session.close()


def add_user(username, full_name, password, role):
    session = SessionLocal()
    try:
        exists = session.query(User).filter(User.username == username).first()
        if exists:
            return False, "اسم المستخدم موجود بالفعل"

        user = User(
            username=username,
            full_name=full_name,
            password_hash=hash_password(password),
            role=role,
            is_active=True,
        )
        session.add(user)
        session.commit()
        return True, "تمت إضافة المستخدم"
    except Exception as e:
        session.rollback()
        return False, str(e)
    finally:
        session.close()


def update_user(user_id, username, full_name, password, role, is_active):
    session = SessionLocal()
    try:
        user = session.query(User).filter(User.id == user_id).first()
        if not user:
            return False, "المستخدم غير موجود"

        duplicate = session.query(User).filter(
            User.id != user_id,
            User.username == username
        ).first()
        if duplicate:
            return False, "اسم المستخدم مستخدم بالفعل"

        user.username = username
        user.full_name = full_name
        user.role = role
        user.is_active = is_active
        if password.strip():
            user.password_hash = hash_password(password)

        session.commit()
        return True, "تم تحديث المستخدم"
    except Exception as e:
        session.rollback()
        return False, str(e)
    finally:
        session.close()


def delete_user(user_id):
    session = SessionLocal()
    try:
        user = session.query(User).filter(User.id == user_id).first()
        if not user:
            return False, "المستخدم غير موجود"
        if user.username == "admin":
            return False, "لا يمكن حذف المستخدم admin"

        session.delete(user)
        session.commit()
        return True, "تم حذف المستخدم"
    except Exception as e:
        session.rollback()
        return False, str(e)
    finally:
        session.close()
