from flask import Flask
from app.database import db
from app.route.user_bp import user_bp
from app.route.portfolio_bp import portfolio_bp
from app.route.security_bp import security_bp


def create_app(config_class):
    """
    Application factory function.
    Creates and configures the Flask app.
    """
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Register extensions
    db.init_app(app)
    app.register_blueprint(user_bp)
    app.register_blueprint(portfolio_bp)
    app.register_blueprint(security_bp)


    # Blueprints will be registered here in Phase 5

    return app
