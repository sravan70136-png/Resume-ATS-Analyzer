from flask import Flask, render_template
from app.routes import main


def create_app():

    app = Flask(__name__)

    # Register the main application blueprint
    app.register_blueprint(main)

    # Handle HTTP 404 errors
    @app.errorhandler(404)
    def page_not_found(error):
        return render_template(
            "upload.html",
            error="The requested page could not be found."
        ), 404

    # Handle unexpected internal server errors
    @app.errorhandler(500)
    def internal_server_error(error):
        return render_template(
            "upload.html",
            error="An unexpected error occurred. Please try again."
        ), 500

    return app