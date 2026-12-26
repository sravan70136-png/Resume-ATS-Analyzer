import os

from flask import Flask, render_template, current_app

from app.routes import main


def create_app(config_name=None):

    app = Flask(__name__)

    # Determine the application environment
    config_name = (
        config_name
        or os.environ.get("APP_ENV", "development")
    ).lower()

    # Common application configuration
    app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

    # Development configuration
    if config_name == "development":

        app.config["DEBUG"] = True
        app.config["TESTING"] = False
        app.config["SECRET_KEY"] = os.environ.get(
            "SECRET_KEY",
            "development-only-secret-key"
        )

    # Testing configuration
    elif config_name == "testing":

        app.config["DEBUG"] = False
        app.config["TESTING"] = True
        app.config["SECRET_KEY"] = os.environ.get(
            "SECRET_KEY",
            "testing-only-secret-key"
        )

    # Production configuration
    elif config_name == "production":

        app.config["DEBUG"] = False
        app.config["TESTING"] = False

        secret_key = os.environ.get("SECRET_KEY")

        if not secret_key:
            raise RuntimeError(
                "SECRET_KEY environment variable must be configured "
                "in production."
            )

        app.config["SECRET_KEY"] = secret_key

    else:

        raise ValueError(
            f"Invalid application environment: {config_name}"
        )

    # Register the main application blueprint
    app.register_blueprint(main)

    # Handle HTTP 404 errors
    @app.errorhandler(404)
    def page_not_found(error):

        return render_template(
            "upload.html",
            error="The requested page could not be found."
        ), 404

    # Handle HTTP 413 errors
    @app.errorhandler(413)
    def request_entity_too_large(error):

        current_app.logger.warning(
            "Request rejected because it exceeded the 5 MB size limit."
        )

        return render_template(
            "upload.html",
            error="The request is too large. Please keep the total upload request below 5 MB."
        ), 413

    # Handle unexpected internal server errors
    @app.errorhandler(500)
    def internal_server_error(error):

        original_exception = getattr(
            error,
            "original_exception",
            None
        )

        if original_exception is not None:

            current_app.logger.error(
                "Unexpected internal server error.",
                exc_info=(
                    type(original_exception),
                    original_exception,
                    original_exception.__traceback__
                )
            )

        else:

            current_app.logger.error(
                "An unexpected internal server error occurred."
            )

        return render_template(
            "upload.html",
            error="An unexpected error occurred. Please try again."
        ), 500

    return app