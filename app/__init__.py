from flask import Flask
from app.database import db


def create_app(config_class):
    """
    Application factory function.
    Creates and configures the Flask app.
    """
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Register extensions
    db.init_app(app)

    # Blueprints will be registered here in Phase 5

    return app
