from flask import Flask, redirect, url_for, render_template
from flask_login import LoginManager
from config import Config

import os

def create_app():
    app = Flask(__name__,
                static_folder=os.path.join(os.path.dirname(os.path.dirname(__file__)), "static"),
                static_url_path="/static")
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

    @app.errorhandler(404)
    def not_found(e):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def server_error(e):
        return render_template("errors/500.html"), 500

    return app
