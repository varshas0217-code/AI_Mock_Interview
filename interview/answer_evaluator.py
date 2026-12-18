
import os
import json
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq


# Load the project's .env file directly
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env", override=True)


def evaluate_answer(question, answer, round_name, role):

    api_key = os.getenv("GROQ_API_KEY", "").strip()

    if not api_key:
        raise ValueError("Groq API Key not found. Check the project .env file.")

    client = Groq(api_key=api_key)

    prompt = f"""
You are an experienced professional interview evaluator.

Evaluate the candidate's answer carefully.

Interview Round: {round_name}
Job Role: {role}

Question:
{question}

Candidate Answer:
{answer}

Evaluation Rules:

1. Check whether the answer is factually correct.
2. For Aptitude, verify the actual calculation and final answer.
3. For Technical, verify technical concepts and identify mistakes.
4. For HR, evaluate relevance, clarity and completeness.
5. Do not give marks just because keywords are present.
6. If the answer is wrong, provide the correct answer.
7. Explain the mistake in simple English.
8. Give one useful improvement suggestion.
9. Do not invent candidate experience.

Return ONLY valid JSON in this format:

{{
    "status": "Correct or Wrong or Needs Improvement",
    "score": 0,
    "correct_answer": "Correct answer",
    "explanation": "Explain why the answer is correct or wrong",
    "mistakes": "Mistakes in candidate answer",
    "suggestion": "How to improve the answer"
}}

Score must be between 0 and 10.
For HR, use Needs Improvement when the answer is incomplete
but not factually wrong.
"""

    try:
        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
                {"role": "user", "content": prompt}
            ],
            temperature=0.2,
            response_format={"type": "json_object"}
        )

        result = response.choices[0].message.content
        evaluation = json.loads(result)

        required_keys = [
            "status",
            "score",
            "correct_answer",
            "explanation",
            "mistakes",
            "suggestion"
        ]

        for key in required_keys:
            if key not in evaluation:
                raise ValueError(f"AI evaluation missing: {key}")

        evaluation["score"] = max(
            0, min(10, float(evaluation["score"]))
        )

        return evaluation

    except Exception as e:
        print("GROQ EVALUATION ERROR:", str(e))
        raise
