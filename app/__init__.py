from flask import Flask, render_template
from app.routes import main


def create_app():

    app = Flask(__name__)

    # Maximum uploaded request size: 5 MB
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
        return render_template(
            "upload.html",
            error="The uploaded file is too large. Please upload a file smaller than 5 MB."
        ), 413

    # Handle unexpected internal server errors
    @app.errorhandler(500)
    def internal_server_error(error):
        return render_template(
            "upload.html",
            error="An unexpected error occurred. Please try again."
        ), 500

    return app