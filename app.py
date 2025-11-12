from flask import Flask, render_template, session
from cli import cli_bp

def create_app():
    app = Flask(__name__, static_folder="static", template_folder="templates")
    app.secret_key = "your_secret_key_here"  # 반드시 안전한 키로 설정하세요.
    app.register_blueprint(cli_bp, url_prefix="/")

    @app.route("/")
    def index():
        session["user"] = "test_user"  # 세션 데이터 설정
        return render_template("index.html")

    return app

if __name__ == "__main__":
    app = create_app()
    app.run(host="0.0.0.0", port=8080, debug=True)
