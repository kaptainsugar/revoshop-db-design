from app import create_app

app = create_app()

if __name__ == "__main__":
    # debug mode is read from FLASK_DEBUG in .env (via app.config["DEBUG"]),
    # not hardcoded here.
    app.run(debug=app.config["DEBUG"])
