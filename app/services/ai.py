import os
import httpx
import json

AITUNNEL_API_KEY = os.environ["AITUNNEL_API_KEY"]
AITUNNEL_BASE_URL = os.getenv("AITUNNEL_BASE_URL", "https://api.aitunnel.ru/v1")
MODEL = "deepseek-ai/DeepSeek-V3"

SYSTEM_PROMPT = """
You are an expert AI English Tutor Assistant.
Your task is to analyze student's homework/activity and generate three separate reports:
1. For the Student: Gamified feedback in the style of their chosen universe. Be encouraging and immersive.
2. For the Tutor: Dry methodological analysis, highlighting weak topics, errors, and recommendations for the next lesson.
3. For the Parents: A commercially-positive, beautiful and selling report proving the effectiveness of the lessons.

Return the response as a JSON object with keys: "student", "tutor", "parent".
"""

async def generate_reports(student_data: str, universe: str) -> dict:
    """
    Generates reports for student, tutor, and parent using AITunnel API.
    """
    prompt = f"Student Data: {student_data}\nUniverse: {universe}\nGenerate the reports."
    
    headers = {
        "Authorization": f"Bearer {AITUNNEL_API_KEY}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt}
        ],
        "response_format": {"type": "json_object"}
    }
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(f"{AITUNNEL_BASE_URL}/chat/completions", headers=headers, json=payload, timeout=60.0)
            response.raise_for_status()
            data = response.json()
            content = data["choices"][0]["message"]["content"]
            # Deepseek may wrap JSON in markdown blocks
            if content.startswith("```json"):
                content = content.replace("```json", "", 1)
            if content.endswith("```"):
                content = content.rsplit("```", 1)[0]
            
            return json.loads(content)
        except Exception as e:
            return {
                "error": str(e),
                "student": "Error generating student report.",
                "tutor": "Error generating tutor report.",
                "parent": "Error generating parent report."
            }
