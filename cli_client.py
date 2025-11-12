import requests
import json

SERVER = "http://localhost:8080/exec"

def main():
    print(f"🔗 Connected to {SERVER}")
    print("명령어를 입력하세요. (exit 입력 시 종료)\n")

    while True:
        cmd = input("> ").strip()
        if cmd in ("exit", "quit"):
            print("👋 종료합니다.")
            break

        if not cmd:
            continue

        try:
            response = requests.post(
                SERVER,
                headers={"Content-Type": "application/json"},
                data=json.dumps({"cmd": cmd})
            )

            if response.status_code == 200:
                data = response.json()
                if data.get("stdout"):
                    print(data["stdout"].rstrip())
                if data.get("stderr"):
                    print("[stderr]")
                    print(data["stderr"].rstrip())
            else:
                print(f"❌ Error {response.status_code}: {response.text}")

        except Exception as e:
            print(f"🚨 요청 실패: {e}")

if __name__ == "__main__":
    main()
