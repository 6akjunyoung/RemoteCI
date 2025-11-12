from flask import request, jsonify
from . import cli_bp
from .utils.session_manager import (
    get_session, list_sessions, delete_session, MAX_SESSIONS, append_history
)
import os, subprocess

@cli_bp.get("/sessions")
def sessions_list():
    return jsonify({
        "max": MAX_SESSIONS,
        "count": len(list_sessions()),
        "sessions": list_sessions()
    })

@cli_bp.delete("/sessions/<sid>")
def sessions_delete(sid):
    if delete_session(sid):
        return jsonify({"message": f"Session {sid} deleted"})
    return jsonify({"error": "Session not found"}), 404

@cli_bp.post("/exec")
def exec_command():
    data = request.get_json() or {}
    cmd = (data.get("cmd") or "").strip()
    sid = data.get("session", "default")

    if not cmd:
        return jsonify({"error": "No command provided"}), 400

    sess = get_session(sid)
    cwd = sess["cwd"]
    hist = sess["history"]

    # history 출력
    if cmd == "history":
        lines = [f"{i+1:>4}  {c}" for i, c in enumerate(hist)]
        return jsonify({
            "session": sid,
            "cwd": cwd,
            "stdout": ("\n".join(lines) + ("\n" if lines else "")),
            "stderr": "",
            "returncode": 0,
        })

    # !num, !! 재실행
    if cmd.startswith("!"):
        t = cmd[1:].strip()
        if t == "!":
            if hist:
                cmd = hist[-1]
            else:
                return jsonify({"session": sid, "cwd": cwd, "stderr": "No previous command", "returncode": 1})
        elif t.isdigit():
            i = int(t) - 1
            if 0 <= i < len(hist):
                cmd = hist[i]
            else:
                return jsonify({"session": sid, "cwd": cwd, "stderr": f"No such command: {t}", "returncode": 1})
        else:
            return jsonify({"session": sid, "cwd": cwd, "stderr": f"Invalid history ref: {t}", "returncode": 1})

    # cd 처리
    if cmd.startswith("cd "):
        target = cmd.split(" ", 1)[1].strip()
        new_path = os.path.abspath(os.path.join(cwd, target))
        append_history(sess, cmd)
        if os.path.isdir(new_path):
            sess["cwd"] = new_path
            return jsonify({
                "session": sid,
                "cwd": new_path,
                "message": f"Changed directory to {new_path}",
                "stderr": "",
                "returncode": 0
            })
        else:
            return jsonify({
                "session": sid,
                "cwd": cwd,
                "stderr": f"Directory not found: {target}",
                "returncode": 1
            })

    # 일반 명령 실행
    try:
        res = subprocess.run(cmd, shell=True, capture_output=True, text=True, cwd=cwd)
        append_history(sess, cmd)
        return jsonify({
            "session": sid,
            "cwd": cwd,
            "stdout": res.stdout,
            "stderr": res.stderr,
            "returncode": res.returncode
        })
    except Exception as e:
        return jsonify({
            "session": sid,
            "cwd": cwd,
            "stdout": "",
            "stderr": str(e),
            "returncode": -1
        })
