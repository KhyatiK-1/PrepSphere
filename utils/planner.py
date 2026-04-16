from utils.ai_engine import generate_response


def generate_study_plan(topic, days):
    try:
        if not topic:
            return "Please enter a topic."

        prompt = f"""
You are an AI Study Planner Agent.

Create a {days}-day structured study plan for: {topic}

STRICT RULES:
- Return ONLY valid JSON array
- No explanation
- No markdown
- No extra text

FORMAT:
[
  {{
    "day": 1,
    "topic": "string",
    "task": "string"
  }},
  {{
    "day": 2,
    "topic": "string",
    "task": "string"
  }}
]

Make it realistic, progressive, and student-friendly.
"""

        return generate_response(prompt)

    except Exception as e:
        return f"Planner Error: {str(e)}"