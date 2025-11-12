from flask import Flask, render_template
from cli import cli_bp

def create_app():
    app = Flask(__name__)
    app.register_blueprint(cli_bp, url_prefix="/")  # /exec, /history 등
    @app.route("/")
    def index():
        return render_template("index.html")
    return app

if __name__ == "__main__":
    app = create_app()
    app.run(host="0.0.0.0", port=8080)
