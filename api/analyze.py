import os
import json
from http.server import BaseHTTPRequestHandler
from dotenv import load_dotenv
from google import genai

load_dotenv()

class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        try:
            content_length = int(self.headers.get('Content-Length', 0))
            post_data = self.rfile.read(content_length)
            data = json.loads(post_data.decode('utf-8'))
            feedback = data.get('feedback', '').strip()
        except Exception:
            feedback = ''

        if not feedback:
            self.send_response(400)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.end_headers()
            self.wfile.write(json.dumps({'error': '입력해주세요'}, ensure_ascii=False).encode('utf-8'))
            return

        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            self.send_response(500)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.end_headers()
            self.wfile.write(json.dumps({'error': 'API key not found'}, ensure_ascii=False).encode('utf-8'))
            return

        prompt = f"""
다음 고객 피드백을 분석하여 정확히 JSON 형식으로만 답변해주세요. 다른 설명이나 마크다운 백틱 없이 순수 JSON 문자열로만 반환하세요.

고객 피드백: "{feedback}"

출력 계약 (반드시 아래 키 이름 사용):
1. type: 유형 (버그 / 기능 요청 / 문의 중 하나)
2. urgency: 긴급도 (높음 / 중간 / 낮음 중 하나)
3. reason: 판단 이유 (한 문장)
4. action: 다음 행동 (한 문장)

JSON 예시:
{{
  "type": "버그",
  "urgency": "높음",
  "reason": "...",
  "action": "..."
}}
"""

        try:
            client = genai.Client(api_key=api_key)
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt,
            )
            text_resp = response.text.strip()
            # Remove markdown code blocks if present
            if text_resp.startswith("```"):
                text_resp = text_resp.split("```")[1]
                if text_resp.startswith("json"):
                    text_resp = text_resp[4:]
                text_resp = text_resp.strip()
            
            result_json = json.loads(text_resp)

            self.send_response(200)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.end_headers()
            self.wfile.write(json.dumps(result_json, ensure_ascii=False).encode('utf-8'))
        except Exception as e:
            self.send_response(500)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.end_headers()
            self.wfile.write(json.dumps({'error': str(e)}, ensure_ascii=False).encode('utf-8'))
