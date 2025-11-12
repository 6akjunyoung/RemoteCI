(function(){
  const API = "/exec";
  const out = document.getElementById("out");
  const inp = document.getElementById("inp");
  const run = document.getElementById("run");
  const sidEl = document.getElementById("sid");
  const promptEl = document.getElementById("prompt");
  const newSessionBtn = document.getElementById("newSession");

  let localHistory = [];
  let histIdx = -1;

  function uuid(){ return crypto.randomUUID ? crypto.randomUUID() :
    'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, c=>{
      const r=Math.random()*16|0,v=c==='x'?r:(r&0x3|0x8); return v.toString(16);
    });
  }
  function setSession(id){ localStorage.setItem("remote_cli_session", id); sidEl.textContent = id; }
  function getSession(){ let s = localStorage.getItem("remote_cli_session"); if(!s){ s = uuid(); setSession(s);} return s; }
  function setPrompt(cwd){ promptEl.textContent = (cwd || ".") + "> "; }
  function appendOut(text){ out.textContent += text; out.scrollTop = out.scrollHeight; window.scrollTo(0, document.body.scrollHeight); }

  async function post(cmd){
    run.disabled = true;
    try{
      const res = await fetch(API, {
        method: "POST",
        headers: {"Content-Type":"application/json"},
        body: JSON.stringify({ cmd, session: getSession() })
      });
      const data = await res.json();
      if(data.cwd) setPrompt(data.cwd);

      let block = "";
      if(cmd) block += "$ " + cmd + "\n";
      if(data.stdout) block += data.stdout;
      if(data.stderr) block += "[stderr]\n" + data.stderr;
      if(!data.stdout && !data.stderr && data.message) block += data.message + "\n";
      appendOut(block);
    }catch(e){
      appendOut("[client error] " + e + "\n");
    }finally{
      run.disabled = false;
      inp.focus();
    }
  }

  newSessionBtn.onclick = () => { setSession(uuid()); localHistory=[]; histIdx=-1; post("pwd"); };
  run.onclick = () => {
    const v = inp.value.trim(); if(!v) return;
    if(localHistory.length===0 || localHistory[localHistory.length-1]!==v){ localHistory.push(v); }
    histIdx = localHistory.length; inp.value=""; post(v);
  };
  inp.addEventListener("keydown", (e)=>{
    if(e.key==="Enter"){ run.click(); return; }
    if(e.key==="ArrowUp"){ if(histIdx>0){ histIdx--; inp.value = localHistory[histIdx]||""; setTimeout(()=>inp.setSelectionRange(inp.value.length, inp.value.length),0);} e.preventDefault(); }
    if(e.key==="ArrowDown"){ if(histIdx<localHistory.length){ histIdx++; inp.value = localHistory[histIdx]||""; setTimeout(()=>inp.setSelectionRange(inp.value.length, inp.value.length),0);} e.preventDefault(); }
  });

  setSession(getSession());
  post("pwd");
  inp.focus();
})();
