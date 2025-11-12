from flask import Flask, request, jsonify
import subprocess

app = Flask(__name__)

@app.route("/exec", methods=["POST"])
def exec_command():
    # 요청 본문에서 명령어 받기
    data = request.get_json()
    cmd = data.get("cmd")

    if not cmd:
        return jsonify({"error": "No command provided"}), 400

    try:
        # 명령어 실행
        result = subprocess.run(
            cmd, shell=True, capture_output=True, text=True, cwd="."
        )

        return jsonify({
            "command": cmd,
            "stdout": result.stdout,
            "stderr": result.stderr,
            "returncode": result.returncode
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
