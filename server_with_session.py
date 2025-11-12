from flask import Flask, request, jsonify, Response
import subprocess
import os

app = Flask(__name__)

# 세션별 현재 디렉터리 저장
sessions = {}

@app.route("/")
def index():
    # 간단 가이드 + 웹 콘솔
    html = """
<!doctype html>
<html lang="ko">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1"/>
  <title>Remote CLI</title>
  <style>
    body { font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; margin: 24px; }
    h1 { margin: 0 0 8px; }
    .card { border: 1px solid #ddd; border-radius: 12px; padding: 16px; margin: 16px 0; }
    .muted { color: #666; }
    #out { white-space: pre-wrap; background: #0b1020; color: #e6edf3; padding: 12px; border-radius: 12px; min-height: 180px; }
    #prompt { display: inline-block; min-width: 120px; color: #0ea5e9; }
    input[type="text"] { width: 80%; font-family: inherit; padding: 8px; }
    button { padding: 8px 12px; border-radius: 8px; border: 1px solid #ddd; background: #f8f8f8; cursor: pointer; }
    button:disabled { opacity: .6; cursor: not-allowed; }
    code { background:#f2f2f2; padding:2px 6px; border-radius:6px; }
    .warn { color:#b91c1c; font-weight:600; }
  </style>
</head>
<body>
  <h1>Remote CLI</h1>
  <div class="muted">curl로도 호출 가능하고, 아래 웹 콘솔로도 명령을 보낼 수 있어요.</div>

  <div class="card">
    <h3>빠른 가이드</h3>
    <ul>
      <li><b>API 엔드포인트</b>: <code>POST /exec</code> (JSON: <code>{"cmd": "...", "session": "..."}</code>)</li>
      <li><b>세션 유지</b>: 같은 <code>session</code> 값을 쓰면 <code>cd</code>로 바꾼 폴더가 유지돼요.</li>
      <li><b>예시 curl</b>:
        <pre>curl -X POST http://localhost:8080/exec \\
  -H "Content-Type: application/json" \\
  -d '{"cmd":"ls -l","session":"my-session"}'</pre>
      </li>
      <li class="warn">보안 주의: 이 서버는 임의 명령 실행을 허용합니다. 로컬 테스트만 권장하며 외부 노출/공유 금지!</li>
    </ul>
  </div>

  <div class="card">
    <h3>웹 콘솔</h3>
    <div style="margin-bottom:8px">
      세션 ID: <code id="sid"></code>
      <button id="newSession">새 세션</button>
    </div>
    <div id="out" aria-live="polite"></div>
    <div style="margin-top:12px">
      <span id="prompt">...</span>
      <input id="inp" type="text" placeholder="명령 입력 (예: ls, pwd, cd test, cat 파일)" />
      <button id="run">실행</button>
    </div>
  </div>

<script>
(function(){
  const API = "/exec";
  const out = document.getElementById("out");
  const inp = document.getElementById("inp");
  const run = document.getElementById("run");
  const sidEl = document.getElementById("sid");
  const promptEl = document.getElementById("prompt");
  const newSessionBtn = document.getElementById("newSession");

  function uuid(){ return crypto.randomUUID ? crypto.randomUUID() :
    'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, c=>{
      const r=Math.random()*16|0,v=c==='x'?r:(r&0x3|0x8); return v.toString(16);
    });
  }

  function homeify(p){
    try {
      // 브라우저에선 홈경로 모름: 그냥 그대로 표시
      return p || ".";
    } catch { return p; }
  }

  function setSession(id){
    localStorage.setItem("remote_cli_session", id);
    sidEl.textContent = id;
  }
  function getSession(){
    let s = localStorage.getItem("remote_cli_session");
    if(!s){ s = uuid(); setSession(s); }
    return s;
  }

  function setPrompt(cwd){ promptEl.textContent = homeify(cwd) + ">"; }

  async function post(cmd){
    run.disabled = true;
    try {
      const res = await fetch(API, {
        method: "POST",
        headers: {"Content-Type":"application/json"},
        body: JSON.stringify({ cmd, session: getSession() })
      });
      const data = await res.json();
      if(data.cwd) setPrompt(data.cwd);
      let block = "";
      if(cmd) block += "$ " + cmd + "\\n";
      if(data.stdout) block += data.stdout;
      if(data.stderr){
        block += (data.stdout ? "" : "") + "[stderr]\\n" + data.stderr;
      }
      if(!data.stdout && !data.stderr && data.message){
        block += data.message + "\\n";
      }
      out.textContent += block;
      out.scrollTop = out.scrollHeight;
    } catch(e){
      out.textContent += "[client error] " + e + "\\n";
    } finally {
      run.disabled = false;
      inp.focus();
    }
  }

  newSessionBtn.onclick = () => { setSession(uuid()); post("pwd"); };
  run.onclick = () => { const v = inp.value.trim(); if(!v) return; inp.value=""; post(v); };
  inp.addEventListener("keydown",(e)=>{ if(e.key==="Enter"){ run.click(); } });

  // 초기화
  setSession(getSession());
  post("pwd");
  inp.focus();
})();
</script>
</body>
</html>
    """
    return Response(html, mimetype="text/html")

@app.route("/exec", methods=["POST"])
def exec_command():
    data = request.get_json() or {}
    cmd = data.get("cmd")
    session_id = data.get("session", "default")

    if not cmd:
        return jsonify({"error": "No command provided"}), 400

    # 세션별 현재 디렉터리
    cwd = sessions.get(session_id, os.getcwd())

    # cd 처리
    if cmd.startswith("cd "):
        target = cmd.split(" ", 1)[1].strip()
        new_path = os.path.abspath(os.path.join(cwd, target))
        if os.path.isdir(new_path):
            sessions[session_id] = new_path
            return jsonify({"session": session_id, "cwd": new_path, "message": f"Changed directory to {new_path}"})
        else:
            return jsonify({"session": session_id, "cwd": cwd, "stderr": f"Directory not found: {target}", "returncode": 1})

    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, cwd=cwd)
        return jsonify({
            "session": session_id,
            "cwd": cwd,
            "stdout": result.stdout,
            "stderr": result.stderr,
            "returncode": result.returncode
        })
    except Exception as e:
        return jsonify({"session": session_id, "cwd": cwd, "stderr": str(e), "returncode": -1})

if __name__ == "__main__":
    # 브라우저에서 http://localhost:8080 로 접속하면 가이드/콘솔이 보입니다.
    app.run(host="0.0.0.0", port=8080)
