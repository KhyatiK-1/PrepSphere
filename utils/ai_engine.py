import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))


def generate_response(prompt):
    try:
        if not prompt:
            return "Please enter something."

        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are PrepSphere AI Tutor.\n"
                        "You explain concepts clearly for students.\n"
                        "Format rules:\n"
                        "- Use <b> for headings\n"
                        "- Use <ul><li> for lists\n"
                        "- Keep answers structured and readable\n"
                        "- No markdown (** or ###)\n"
                    )
                },
                {"role": "user", "content": prompt}
            ]
        )

        return completion.choices[0].message.content

    except Exception as e:
        return f"AI Error: {str(e)}"