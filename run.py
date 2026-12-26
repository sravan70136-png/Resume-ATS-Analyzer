from app import create_app


# Initialize the Flask application
app = create_app()


# Start the development server when executed directly
if __name__ == "__main__":

    app.run(
        debug=app.config["DEBUG"]
    )