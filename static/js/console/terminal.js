// 터미널(콘솔) 기능
(function(){
    const API = "/exec";
    const out = document.getElementById("out");
    const inp = document.getElementById("inp");
    const run = document.getElementById("run");
    const promptEl = document.getElementById("prompt");
  
    // 로컬 입력 히스토리
    let localHistory = [];
    let histIdx = -1;
  
    function setPrompt(cwd){
      promptEl.textContent = (cwd || ".") + "> ";
    }
  
    function appendOutHTML(html){
      out.innerHTML += html;
      out.scrollTop = out.scrollHeight;         // 콘솔 영역 자동 스크롤
      window.scrollTo(0, document.body.scrollHeight); // 페이지 하단으로
    }
  
    async function post(cmd){
      run.disabled = true;
      try{
        const res = await fetch(API, {
          method: "POST",
          headers: {"Content-Type":"application/json"},
          body: JSON.stringify({ cmd, session: getSessionId() })
        });
        const data = await res.json();
  
        if (data.cwd) setPrompt(data.cwd);
  
        let block = "";
        if (cmd) block += `<span class="cmdline">$ ${esc(cmd)}</span>\n`;
        if (data.stdout) block += `<span class="stdout">${esc(data.stdout)}</span>`;
        if (data.stderr) block += `<span class="stderr">[stderr]\n${esc(data.stderr)}</span>`;
        if (!data.stdout && !data.stderr && data.message) block += `<span class="message">${esc(data.message)}\n</span>`;
  
        appendOutHTML(block);
      }catch(e){
        appendOutHTML(`<span class="stderr">[client error] ${esc(String(e))}\n</span>`);
      }finally{
        run.disabled = false;
        inp.focus();
      }
    }
  
    // 외부에서 사용할 수 있도록 노출
    window.Terminal = {
      setPrompt, post,
      pushHistory(cmd){
        if (!cmd) return;
        if (localHistory.length === 0 || localHistory[localHistory.length-1] !== cmd){
          localHistory.push(cmd);
        }
        histIdx = localHistory.length;
      },
      bindInput(){
        // 실행 버튼
        run.onclick = () => {
          const v = inp.value.trim();
          if (!v) return;
          window.Terminal.pushHistory(v);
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
      }
    };
  })();
  