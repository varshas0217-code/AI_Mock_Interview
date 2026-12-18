
import os
import json
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq


BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env", override=True)


def generate_round_questions(role, experience, resume_data, round_name):

    api_key = os.getenv("GROQ_API_KEY", "").strip()

    if not api_key:
        raise ValueError("Groq API Key not found. Check the project .env file.")

    client = Groq(api_key=api_key)

    round_details = {
        "Aptitude": {
            "count": 5,
            "topic": "Logical reasoning, numerical ability, mathematics and problem solving"
        },
        "Technical": {
            "count": 5,
            "topic": f"Programming and technical concepts related to {role}"
        },
        "HR": {
            "count": 3,
            "topic": "Self introduction, strengths, weaknesses, teamwork and career goals"
        }
    }

    details = round_details.get(round_name)

    if not details:
        raise ValueError("Invalid interview round")

    resume_context = json.dumps(
        resume_data,
        ensure_ascii=False
    )

    prompt = f"""
You are a professional AI interview question generator.

Generate exactly {details['count']} interview questions.

Candidate Job Role: {role}
Candidate Experience: {experience}
Resume Information: {resume_context}

Interview Round: {round_name}
Topics: {details['topic']}

Instructions:
- Generate questions based on the candidate's job role and resume.
- Use resume skills, education and projects when relevant.
- Consider the candidate's experience.
- Aptitude questions must have mathematically correct answers.
- Technical questions must be related to candidate skills and job role.
- HR questions must be suitable for the candidate's profile.
- Provide correct expected answers and simple explanations.
- Do not include difficulty levels.
- Generate exactly the required number of questions.
- Return only valid JSON.

Required JSON format:

{{
    "questions": [
        {{
            "question": "Question text",
            "expected_answer": "Correct answer",
            "explanation": "Simple explanation"
        }}
    ]
}}
"""

    try:
        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
            response_format={"type": "json_object"}
        )

        result = response.choices[0].message.content
        data = json.loads(result)

        questions = data.get("questions", [])

        if len(questions) != details["count"]:
            raise ValueError(
                "AI did not generate the required number of questions."
            )

        for item in questions:
            if not all(key in item for key in [
                "question",
                "expected_answer",
                "explanation"
            ]):
                raise ValueError("AI question format is incorrect.")

        return questions

    except Exception as e:
        print("GROQ API ERROR:", str(e))
        raise
