import requests
import json
import uuid
import os

SERVER = "http://localhost:8080/exec"
SESSION = str(uuid.uuid4())  # 세션 고유 ID
cwd = None  # 현재 작업 디렉터리

def get_prompt(path):
    # 홈 디렉터리 단축 표시
    home = os.path.expanduser("~")
    if path.startswith(home):
        path = "~" + path[len(home):]
    return f"{path}> "

def main():
    global cwd
    print(f"🔗 Connected to {SERVER}")
    print(f"💡 Session ID: {SESSION}\n")

    # 처음에는 서버의 기본 cwd 가져오기
    resp = requests.post(
        SERVER,
        headers={"Content-Type": "application/json"},
        data=json.dumps({"cmd": "pwd", "session": SESSION})
    )
    if resp.status_code == 200:
        cwd = resp.json().get("stdout", "").strip()
    else:
        cwd = "."

    while True:
        cmd = input(get_prompt(cwd)).strip()
        if cmd in ("exit", "quit"):
            print("👋 종료합니다.")
            break
        if not cmd:
            continue

        try:
            resp = requests.post(
                SERVER,
                headers={"Content-Type": "application/json"},
                data=json.dumps({"cmd": cmd, "session": SESSION})
            )
        except Exception as e:
            print(f"🚨 서버 연결 실패: {e}")
            continue

        if resp.status_code == 200:
            data = resp.json()

            # 현재 디렉터리 업데이트
            if "cwd" in data:
                cwd = data["cwd"]

            if data.get("stdout"):
                print(data["stdout"].rstrip())

            if data.get("stderr"):
                print("[stderr]")
                print(data["stderr"].rstrip())

        else:
            print(f"❌ Error {resp.status_code}: {resp.text}")

if __name__ == "__main__":
    main()
