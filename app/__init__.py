from flask import Flask, redirect, url_for
from flask_login import LoginManager
from config import Config


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    from app import db
    db.init_app(app)

    login_manager = LoginManager()
    login_manager.login_view = "auth.login"
    login_manager.init_app(app)

    from app.models import User

    @login_manager.user_loader
    def load_user(user_id):
        return User.get(int(user_id))

    from app.auth.routes import auth
    app.register_blueprint(auth)

    from app.tasks.routes import tasks
    app.register_blueprint(tasks)

    @app.route("/")
    def index():
        return redirect(url_for("tasks.index"))

    return app
