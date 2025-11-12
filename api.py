from flask import Flask, request, jsonify

app = Flask(__name__)

# 기본 GET 엔드포인트
@app.route('/', methods=['GET'])
def home():
    return jsonify({"message": "Hello, this is your API!"})

# POST 요청 처리 예시
@app.route('/api/data', methods=['POST'])
def receive_data():
    data = request.get_json()  # JSON 데이터 받기
    return jsonify({
        "received": data,
        "status": "success"
    })

# 쿼리 파라미터 처리 예시
@app.route('/api/echo', methods=['GET'])
def echo():
    message = request.args.get('message', 'No message')
    return jsonify({"echo": message})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000)
