(function(){
    const API = "/exec"; // 서버의 실행 엔드포인트
    const out = document.getElementById("out");
    const inp = document.getElementById("inp");
    const run = document.getElementById("run");
    const sidEl = document.getElementById("sid");
    const promptEl = document.getElementById("prompt");
    const newSessionBtn = document.getElementById("newSession");
    const newWindowBtn = document.getElementById("newWindow");
  
    // 탭(창)마다 다른 세션을 갖도록 sessionStorage 사용
    const STORE = sessionStorage;
  
    // 로컬 입력 히스토리 (↑/↓ 탐색용)
    let localHistory = [];
    let histIdx = -1;
  
    function uuid(){
      return crypto.randomUUID ? crypto.randomUUID() :
        'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, c=>{
          const r = Math.random()*16|0, v = c==='x' ? r : (r&0x3|0x8);
          return v.toString(16);
        });
    }
  
    function setSession(id){
      STORE.setItem("remote_cli_session", id);
      sidEl.textContent = id;
    }
  
    function getSession(){
      // URL ?session=... 로 강제 지정 가능
      const urlSess = new URLSearchParams(location.search).get("session");
      if (urlSess) { setSession(urlSess); return urlSess; }
  
      let s = STORE.getItem("remote_cli_session");
      if (!s){ s = uuid(); setSession(s); }
      return s;
    }
  
    function setPrompt(cwd){
      promptEl.textContent = (cwd || ".") + "> ";
    }
  
    function appendOut(text){
      out.textContent += text;
      // 콘솔 영역 자동 스크롤
      out.scrollTop = out.scrollHeight;
      // 페이지 전체도 하단으로
      window.scrollTo(0, document.body.scrollHeight);
    }
  
    async function post(cmd){
      run.disabled = true;
      try{
        const res = await fetch(API, {
          method: "POST",
          headers: {"Content-Type":"application/json"},
          body: JSON.stringify({ cmd, session: getSession() })
        });
        const data = await res.json();
  
        if (data.cwd) setPrompt(data.cwd);
  
        let block = "";
        if (cmd) block += "$ " + cmd + "\n";
        if (data.stdout) block += data.stdout;
        if (data.stderr) block += "[stderr]\n" + data.stderr;
        if (!data.stdout && !data.stderr && data.message) block += data.message + "\n";
  
        appendOut(block);
      }catch(e){
        appendOut("[client error] " + e + "\n");
      }finally{
        run.disabled = false;
        inp.focus();
      }
    }
  
    // 새 세션 버튼
    newSessionBtn.onclick = () => {
      setSession(uuid());
      localHistory = [];
      histIdx = -1;
      post("pwd"); // 프롬프트 갱신
    };
  
    // (선택) 새 창(새 세션) 버튼
    if (newWindowBtn){
      newWindowBtn.onclick = () => {
        const s = uuid();
        const url = new URL(location.href);
        url.searchParams.set("session", s);
        window.open(url.toString(), "_blank");
      };
    }
  
    // 실행 버튼
    run.onclick = () => {
      const v = inp.value.trim();
      if (!v) return;
  
      // 로컬 히스토리 적재 (연속 중복 방지)
      if (localHistory.length === 0 || localHistory[localHistory.length - 1] !== v){
        localHistory.push(v);
      }
      histIdx = localHistory.length;
  
      inp.value = "";
      post(v);
    };
  
    // 엔터/히스토리 탐색 키
    inp.addEventListener("keydown", (e) => {
      if (e.key === "Enter"){ run.click(); return; }
  
      if (e.key === "ArrowUp"){
        if (histIdx > 0){
          histIdx--;
          inp.value = localHistory[histIdx] || "";
          // 커서를 끝으로
          setTimeout(()=>inp.setSelectionRange(inp.value.length, inp.value.length), 0);
        }
        e.preventDefault();
      } else if (e.key === "ArrowDown"){
        if (histIdx < localHistory.length){
          histIdx++;
          inp.value = localHistory[histIdx] || "";
          setTimeout(()=>inp.setSelectionRange(inp.value.length, inp.value.length), 0);
        }
        e.preventDefault();
      }
    });
  
    // 초기화
    setSession(getSession());
    post("pwd"); // 현재 CWD 받아와서 프롬프트 설정
    inp.focus();
  })();
  