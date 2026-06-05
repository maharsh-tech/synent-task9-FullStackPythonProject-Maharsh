from flask_login import UserMixin
from app.db import get_db


class User(UserMixin):
    def __init__(self, id, username, password):
        self.id = id
        self.username = username
        self.password = password

    def get_id(self):
        return str(self.id)

    @staticmethod
    def get(user_id):
        db = get_db()
        row = db.execute("SELECT * FROM user WHERE id = ?", (user_id,)).fetchone()
        if row is None:
            return None
        return User(row["id"], row["username"], row["password"])

    @staticmethod
    def get_by_username(username):
        db = get_db()
        row = db.execute("SELECT * FROM user WHERE username = ?", (username,)).fetchone()
        if row is None:
            return None
        return User(row["id"], row["username"], row["password"])
