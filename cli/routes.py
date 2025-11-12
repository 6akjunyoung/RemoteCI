from flask import request, jsonify
from . import cli_bp
import os, subprocess

sessions = {}  # {session_id: {"cwd": str, "history": [str,...]}}

def get_session(sid):
    s = sessions.get(sid)
    if not s:
        s = {"cwd": os.getcwd(), "history": []}
        sessions[sid] = s
    return s

@cli_bp.post("/exec")
def exec_command():
    data = request.get_json() or {}
    cmd = (data.get("cmd") or "").strip()
    sid = data.get("session", "default")
    sess = get_session(sid)
    cwd = sess["cwd"]
    hist = sess["history"]

    if not cmd:
        return jsonify({"error": "No command provided"}), 400

    # history
    if cmd == "history":
        lines = [f"{i+1:>4}  {c}" for i, c in enumerate(hist)]
        return jsonify({"session": sid, "cwd": cwd, "stdout": "\n".join(lines) + ("\n" if lines else "")})

    # !num / !! 재실행
    if cmd.startswith("!"):
        t = cmd[1:].strip()
        if t == "!":
            if hist: cmd = hist[-1]
            else: return jsonify({"stderr": "No previous command"}), 400
        elif t.isdigit():
            i = int(t) - 1
            if 0 <= i < len(hist): cmd = hist[i]
            else: return jsonify({"stderr": f"No such command: {t}"}), 400
        else:
            return jsonify({"stderr": f"Invalid history ref: {t}"}), 400

    # cd
    if cmd.startswith("cd "):
        target = cmd.split(" ", 1)[1].strip()
        new_path = os.path.abspath(os.path.join(cwd, target))
        hist.append(cmd)
        if os.path.isdir(new_path):
            sess["cwd"] = new_path
            return jsonify({"session": sid, "cwd": new_path, "message": f"Changed directory to {new_path}"})
        else:
            return jsonify({"session": sid, "cwd": cwd, "stderr": f"Directory not found: {target}"}), 400

    # 일반 명령
    try:
        res = subprocess.run(cmd, shell=True, capture_output=True, text=True, cwd=cwd)
        if not hist or hist[-1] != cmd:
            hist.append(cmd)
        return jsonify({"session": sid, "cwd": cwd, "stdout": res.stdout, "stderr": res.stderr, "returncode": res.returncode})
    except Exception as e:
        return jsonify({"session": sid, "cwd": cwd, "stderr": str(e), "returncode": -1}), 500

@cli_bp.get("/history")
def get_history():
    sid = request.args.get("session", "default")
    sess = get_session(sid)
    lines = [f"{i+1:>4}  {c}" for i, c in enumerate(sess["history"])]
    return jsonify({"session": sid, "cwd": sess["cwd"], "history": lines})
