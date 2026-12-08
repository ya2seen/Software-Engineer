"""Application FACTORY: builds and configures the Flask app.

Using a factory (instead of one global app) lets the tests create a fresh app
with an in-memory database, while `run.py` creates the normal one.
"""
import os

from flask import Flask, g, render_template, session

from config import Config
from .extensions import db
from .services import AccessDenied
from .services.queue_service import close_previous_days
from .utils.security import check_csrf, csrf_field, load_current_user


def create_app(config_class=Config) -> Flask:
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(config_class)
    os.makedirs(app.instance_path, exist_ok=True)
    if not app.config.get("SQLALCHEMY_DATABASE_URI"):
        app.config["SQLALCHEMY_DATABASE_URI"] = (
            "sqlite:///" + os.path.join(app.instance_path, "usqms.db").replace("\\", "/"))

    db.init_app(app)

    # Controllers (one blueprint per module)
    from .controllers.admin import bp as admin_bp
    from .controllers.auth import bp as auth_bp
    from .controllers.staff import bp as staff_bp
    from .controllers.student import bp as student_bp
    for bp in (auth_bp, student_bp, staff_bp, admin_bp):
        app.register_blueprint(bp)

    @app.before_request
    def before_every_request():
        session.permanent = True          # NFR-04: idle timeout from PERMANENT_SESSION_LIFETIME
        check_csrf()
        load_current_user()
        if g.user is not None:
            close_previous_days()

    @app.context_processor
    def template_helpers():
        return {"current_user": g.get("user"), "csrf_field": csrf_field,
                "refresh_seconds": app.config["REFRESH_SECONDS"]}

    @app.errorhandler(AccessDenied)
    @app.errorhandler(403)
    def forbidden(error):
        return render_template("errors/error.html", code=403, title="Access denied",
                               message="You do not have permission to open this page."), 403

    @app.errorhandler(404)
    def not_found(error):
        return render_template("errors/error.html", code=404, title="Page not found",
                               message="The page you asked for does not exist."), 404

    @app.errorhandler(400)
    def bad_request(error):
        return render_template("errors/error.html", code=400, title="Bad request",
                               message=getattr(error, "description", "Bad request.")), 400

    from .seed import register_cli
    register_cli(app)

    with app.app_context():
        db.create_all()
    return app
