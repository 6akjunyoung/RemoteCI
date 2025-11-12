from flask import Flask, request, jsonify, Response
import subprocess
import os

app = Flask(__name__)

# 세션 상태: { session_id: {"cwd": str, "history": [str, ...]} }
sessions = {}

def get_session(session_id: str):
    s = sessions.get(session_id)
    if not s:
        s = {"cwd": os.getcwd(), "history": []}
        sessions[session_id] = s
    return s

@app.route("/")
def index():
    # 간단 가이드 + 웹 콘솔 (자동 스크롤 & ↑/↓ 히스토리 탐색)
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
    #out { white-space: pre-wrap; background: #0b1020; color: #e6edf3; padding: 12px; border-radius: 12px; min-height: 180px; max-height: 50vh; overflow: auto; }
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
      <li><b>히스토리</b>: <code>history</code> 명령으로 현재 세션의 기록을 번호와 함께 출력</li>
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
      <input id="inp" type="text" placeholder="명령 입력 (예: ls, pwd, cd test, history)" />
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

  // 클라이언트 입력 히스토리 (↑/↓ 탐색)
  let localHistory = [];
  let histIdx = -1;

  function uuid(){ return crypto.randomUUID ? crypto.randomUUID() :
    'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, c=>{
      const r=Math.random()*16|0,v=c==='x'?r:(r&0x3|0x8); return v.toString(16);
    });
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
  function setPrompt(cwd){ promptEl.textContent = (cwd || ".") + "> "; }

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
      if(data.stderr){ block += "[stderr]\\n" + data.stderr; }
      if(!data.stdout && !data.stderr && data.message){ block += data.message + "\\n"; }

      out.textContent += block;

      // 🔽 자동 스크롤 (콘솔 영역 + 페이지 전체)
      out.scrollTop = out.scrollHeight;
      window.scrollTo(0, document.body.scrollHeight);
    } catch(e){
      out.textContent += "[client error] " + e + "\\n";
    } finally {
      run.disabled = false;
      inp.focus();
    }
  }

  // 새 세션
  newSessionBtn.onclick = () => {
    setSession(uuid());
    localHistory = [];
    histIdx = -1;
    post("pwd");
  };

  // 실행 버튼
  run.onclick = () => {
    const v = inp.value.trim();
    if(!v) return;
    // 로컬 히스토리 관리
    if(localHistory.length === 0 || localHistory[localHistory.length-1] !== v){
      localHistory.push(v);
    }
    histIdx = localHistory.length;
    inp.value = "";
    post(v);
  };

  // 엔터/히스토리 키 입력
  inp.addEventListener("keydown", (e) => {
    if(e.key === "Enter"){ run.click(); return; }
    if(e.key === "ArrowUp"){
      if(histIdx > 0){
        histIdx--;
        inp.value = localHistory[histIdx] || "";
        // 커서를 끝으로
        setTimeout(()=>inp.setSelectionRange(inp.value.length, inp.value.length), 0);
      }
      e.preventDefault();
    } else if(e.key === "ArrowDown"){
      if(histIdx < localHistory.length){
        histIdx++;
        inp.value = localHistory[histIdx] || "";
        setTimeout(()=>inp.setSelectionRange(inp.value.length, inp.value.length), 0);
      }
      e.preventDefault();
    }
  });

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

    sess = get_session(session_id)
    cwd = sess["cwd"]

    # 내장 명령: history
    if cmd.strip() == "history":
        lines = [f"{i+1:>4}  {c}" for i, c in enumerate(sess["history"])]
        return jsonify({
            "session": session_id,
            "cwd": cwd,
            "stdout": "\n".join(lines) + ("\n" if lines else ""),
            "stderr": "",
            "returncode": 0
        })

    # cd 처리 (history에 기록 포함)
    if cmd.startswith("cd "):
        target = cmd.split(" ", 1)[1].strip()
        new_path = os.path.abspath(os.path.join(cwd, target))
        sess["history"].append(cmd)
        if len(sess["history"]) > 500:
            sess["history"] = sess["history"][-500:]
        if os.path.isdir(new_path):
            sess["cwd"] = new_path
            return jsonify({
                "session": session_id,
                "cwd": new_path,
                "message": f"Changed directory to {new_path}",
                "stderr": "",
                "returncode": 0
            })
        else:
            return jsonify({
                "session": session_id,
                "cwd": cwd,
                "stderr": f"Directory not found: {target}",
                "returncode": 1
            })

    # 일반 명령 실행
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, cwd=cwd)
        # history 기록 (연속 중복 방지 정도만)
        if not sess["history"] or sess["history"][-1] != cmd:
            sess["history"].append(cmd)
            if len(sess["history"]) > 500:
                sess["history"] = sess["history"][-500:]

        return jsonify({
            "session": session_id,
            "cwd": cwd,
            "stdout": result.stdout,
            "stderr": result.stderr,
            "returncode": result.returncode
        })
    except Exception as e:
        return jsonify({
            "session": session_id,
            "cwd": cwd,
            "stdout": "",
            "stderr": str(e),
            "returncode": -1
        })

if __name__ == "__main__":
    # 브라우저: http://localhost:8080
    app.run(host="0.0.0.0", port=8080)
