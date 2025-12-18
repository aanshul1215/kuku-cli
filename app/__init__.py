from flask import Flask


def create_app(config_class):
    """
    Application factory function.
    Creates and configures the Flask app.
    """
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Extensions (db) will be registered here in Phase 2
    # Blueprints will be registered here in Phase 5

    return app
