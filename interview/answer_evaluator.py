 
def get_expected_keywords(question, round_name="Technical"):

    question = question.lower()

    if round_name == "Aptitude":
        return [
            "method",
            "calculation",
            "reasoning",
            "answer"
        ]

    if round_name == "HR":
        return [
            "communication",
            "teamwork",
            "responsibility",
            "experience",
            "goal"
        ]

    keyword_map = {
        "python": ["python", "programming", "syntax", "language"],
        "oops": ["class", "object", "inheritance", "polymorphism", "encapsulation"],
        "database": ["database", "table", "record", "sql"],
        "django": ["django", "framework", "model", "view", "template"],
        "html": ["html", "tags", "elements", "web page"],
        "java": ["java", "class", "object", "method"],
        "sql": ["sql", "query", "table", "database"]
    }

    for topic, keywords in keyword_map.items():
        if topic in question:
            return keywords

    return ["explanation", "example", "concept"]


def evaluate_answer(answer, expected_keywords):

    answer = answer.lower()

    matched_keywords = []
    missing_keywords = []

    for keyword in expected_keywords:

        if keyword.lower() in answer:
            matched_keywords.append(keyword)
        else:
            missing_keywords.append(keyword)

    total_keywords = len(expected_keywords)

    score = (
        len(matched_keywords) / total_keywords
    ) * 10

    if score >= 7:
        feedback = "Good Answer! Keep it up."

    elif score >= 4:
        feedback = "Average Answer. Improve your explanation."

    else:
        feedback = "Needs Improvement. Practice this topic again."

    return {
        'score': round(score, 2),
        'matched_keywords': matched_keywords,
        'missing_keywords': missing_keywords,
        'feedback': feedback
    }
