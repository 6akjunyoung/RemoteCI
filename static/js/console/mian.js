// 초기화 및 버튼 핸들러
(function(){
    // 세션 표시 + 기본 프롬프트
    setSessionId(getSessionId());
    Terminal.setPrompt(".");
  
    // 새 세션 버튼
    const newSessionBtn = document.getElementById("newSession");
    if (newSessionBtn){
      newSessionBtn.onclick = () => {
        setSessionId(uuid());
        Terminal.post("pwd");
        if (typeof loadSessions === "function") loadSessions();
      };
    }
  
    // 새 창(새 세션) 버튼
    const newWindowBtn = document.getElementById("newWindow");
    if (newWindowBtn){
      newWindowBtn.onclick = () => {
        const s = uuid();
        const url = new URL(location.href);
        url.searchParams.set("session", s);
        window.open(url.toString(), "_blank");
      };
    }
  
    // 콘솔 입력 바인딩
    Terminal.bindInput();
  
    // 최초 프롬프트 업데이트
    Terminal.post("pwd");
  
    // 세션 목록 로드
    if (typeof loadSessions === "function") loadSessions();
  })();
  