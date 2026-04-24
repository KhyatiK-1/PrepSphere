import json
import re
from utils.ai_engine import generate_response

def generate_quiz(topic, task, day):
    prompt = f"""
You are a quiz generator for students.

The student is studying: "{topic}"
Today's task was: "{task}" (Day {day})

Generate exactly 10 multiple choice questions to test understanding of today's material.

STRICT RULES:
- Return ONLY a valid JSON array
- No explanation, no markdown, no extra text before or after
- Each question has exactly 4 options labeled A, B, C, D
- Only one correct answer per question

FORMAT (follow exactly):
[
  {{
    "question": "What is ...?",
    "options": {{
      "A": "First option",
      "B": "Second option",
      "C": "Third option",
      "D": "Fourth option"
    }},
    "answer": "A",
    "explanation": "Brief reason why A is correct"
  }}
]

Make questions relevant to today's topic and task. Mix easy and medium difficulty.
"""
    raw = generate_response(prompt)

    try:
        data = json.loads(raw)
        if isinstance(data, list) and len(data) > 0:
            return data
    except:
        pass

    match = re.search(r'\[.*\]', raw, re.DOTALL)
    if match:
        try:
            data = json.loads(match.group())
            if isinstance(data, list) and len(data) > 0:
                return data
        except:
            pass

    return None