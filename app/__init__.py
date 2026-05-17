from pathlib import Path

from flask import Flask

from .extensions import db
from .routes.daily_entries import bp as daily_entries_bp
from .routes.ingredients import bp as ingredients_bp
from .routes.main import bp as main_bp
from .routes.recipes import bp as recipes_bp


def create_app(test_config=None):
    project_root = Path(__file__).resolve().parent.parent
    app = Flask(
        __name__,
        instance_path=str(project_root / "instance"),
        instance_relative_config=True,
        template_folder=str(project_root / "templates"),
    )
    app.config.from_mapping(
        SECRET_KEY="dev",
        SQLALCHEMY_DATABASE_URI="sqlite:///calorie_tracker.db",
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
    )

    if test_config:
        app.config.update(test_config)

    db.init_app(app)
    app.register_blueprint(main_bp)
    app.register_blueprint(ingredients_bp)
    app.register_blueprint(recipes_bp)
    app.register_blueprint(daily_entries_bp)

    with app.app_context():
        db.create_all()

    return app
