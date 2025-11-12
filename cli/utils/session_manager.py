import os, time

# 전역 세션 저장소: { sid: {"cwd": str, "history": [str], "created": float, "last_access": float} }
sessions = {}

# 허용 세션 최대 개수
MAX_SESSIONS = 500

def _trim_history(hist, limit=500):
    if len(hist) > limit:
        del hist[:-limit]

def get_session(sid: str):
    """세션을 가져오거나 새로 만든다. 초과 시 가장 오래된 세션 제거(FIFO)."""
    now = time.time()
    if sid in sessions:
        sessions[sid]["last_access"] = now
        return sessions[sid]

    if len(sessions) >= MAX_SESSIONS:
        oldest_sid = next(iter(sessions))
        del sessions[oldest_sid]

    sessions[sid] = {
        "cwd": os.getcwd(),
        "history": [],
        "created": now,
        "last_access": now,
    }
    return sessions[sid]

def list_sessions():
    """세션 요약 리스트"""
    now = time.time()
    out = []
    for sid, s in sessions.items():
        out.append({
            "id": sid,
            "cwd": s["cwd"],
            "history_len": len(s["history"]),
            "age_sec": int(now - s["created"]),
            "last_used_sec": int(now - s["last_access"]),
        })
    return out

def delete_session(sid: str):
    """세션 삭제"""
    return sessions.pop(sid, None) is not None

def append_history(sess, cmd: str):
    """중복 최소화하며 히스토리 추가 후 제한 적용"""
    hist = sess["history"]
    if not hist or hist[-1] != cmd:
        hist.append(cmd)
        _trim_history(hist)
