// HTML 이스케이프
function esc(s){
    return (String(s || ""))
      .replaceAll("&","&amp;")
      .replaceAll("<","&lt;")
      .replaceAll(">","&gt;");
  }
  
  // 시간 포맷: s/m/h/d/y
  function formatTime(sec){
    sec = Number(sec) || 0;
    if (sec < 60) return `${sec}s`;
    if (sec < 3600) return `${Math.floor(sec/60)}m`;
    if (sec < 86400) return `${Math.floor(sec/3600)}h`;
    if (sec < 31536000) return `${Math.floor(sec/86400)}d`;
    return `${Math.floor(sec/31536000)}y`;
  }
  
  // UUID
  function uuid(){
    return crypto.randomUUID ? crypto.randomUUID() :
      'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, c=>{
        const r=Math.random()*16|0, v=c==='x'?r:(r&0x3|0x8);
        return v.toString(16);
      });
  }
  
  // 세션 저장소(탭 단위)
  const STORE = sessionStorage;
  
  // 세션 ID 제어 (URL ?session=... 우선)
  function setSessionId(id){
    STORE.setItem("remote_cli_session", id);
    const el = document.getElementById("sid");
    if (el) el.textContent = id;
  }
  function getSessionId(){
    const urlSess = new URLSearchParams(location.search).get("session");
    if (urlSess){ setSessionId(urlSess); return urlSess; }
    let s = STORE.getItem("remote_cli_session");
    if (!s){ s = uuid(); setSessionId(s); }
    return s;
  }
  