import os
from dotenv import load_dotenv
from google import genai

def main():
    load_dotenv()
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        print("API key not found in environment variables.")
        return

    try:
        feedback = input("고객 피드백: ").strip()
    except EOFError:
        feedback = ""

    if not feedback:
        print("입력해주세요")
        return

    prompt = f"""
다음 고객 피드백을 분석하여 지정된 형식으로 답변해주세요.

고객 피드백: "{feedback}"

출력 계약:
1. 유형: 버그 / 기능 요청 / 문의 중 하나
2. 긴급도: 높음 / 중간 / 낮음 중 하나
3. 판단 이유: 한 문장
4. 다음 행동: 한 문장
"""

    try:
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt,
        )
        print(response.text)
    except Exception as e:
        print(e)

if __name__ == "__main__":
    main()
