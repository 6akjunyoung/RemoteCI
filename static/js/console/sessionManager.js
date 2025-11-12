// 세션 목록/삭제 UI
(function(){
    const refreshBtn = document.getElementById("refreshSessions");
    const tableBody = document.getElementById("sessionTable")?.querySelector("tbody");
  
    async function loadSessions(){
      if (!tableBody) return;
      tableBody.innerHTML = "<tr><td colspan='4'>Loading...</td></tr>";
      const res = await fetch("/sessions");
      const data = await res.json();
  
      const currentId = getSessionId();
      tableBody.innerHTML = "";
  
      data.sessions.forEach(s => {
        const tr = document.createElement("tr");
        const isMe = (s.id === currentId);
        const label = isMe ? "(내 세션) " : "";
        if (isMe) tr.classList.add("my-session-row");
  
        tr.innerHTML = `
          <td>${label}${esc(s.id)}</td>
          <td>${formatTime(s.age_sec)}</td>
          <td>${formatTime(s.last_used_sec)}</td>
          <td><button data-id="${esc(s.id)}" class="delBtn">삭제</button></td>
        `;
        tableBody.appendChild(tr);
      });
  
      tableBody.querySelectorAll(".delBtn").forEach(btn => {
        btn.onclick = async () => {
          const sid = btn.dataset.id;
          if (confirm(`정말 세션 "${sid}"을(를) 삭제하시겠습니까?`)) {
            await fetch(`/sessions/${sid}`, { method: "DELETE" });
            loadSessions();
          }
        };
      });
    }
  
    // 외부에서 갱신 가능하도록
    window.loadSessions = loadSessions;
  
    if (refreshBtn) refreshBtn.onclick = loadSessions;
  })();
  