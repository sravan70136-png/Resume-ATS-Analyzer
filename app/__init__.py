from flask import Flask, render_template, current_app

from app.routes import main


def create_app():

    app = Flask(__name__)

    # Maximum allowed request size: 5 MB
    app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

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

        # Retrieve the original exception, if available
        original_exception = getattr(
            error,
            "original_exception",
            None
        )

        if original_exception is not None:

            # Record the exception and its traceback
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

        # Display a friendly message to the user
        return render_template(
            "upload.html",
            error="An unexpected error occurred. Please try again."
        ), 500

    return app