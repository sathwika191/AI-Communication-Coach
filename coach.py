
import json
from ollama import chat

from prompts import EVALUATION_PROMPT, QUESTION_PROMPT


MODEL_NAME = "qwen3:1.7b"


def evaluate_answer(question, answer):

    prompt = EVALUATION_PROMPT.format(
        question=question,
        answer=answer
    )

    response = chat(
        model=MODEL_NAME,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        format="json",
        options={
            "temperature": 0.2,
            "num_predict": 400
        }
    )

    result = response["message"]["content"]

    evaluation = json.loads(result)

    required_keys = [
        "clarity",
        "structure",
        "grammar",
        "conciseness",
        "answer_quality",
        "feedback"
    ]

    for key in required_keys:
        if key not in evaluation:
            raise ValueError(f"Missing evaluation field: {key}")

    for key in required_keys[:-1]:
        score = evaluation[key]

        if not isinstance(score, (int, float)) or not 1 <= score <= 10:
            raise ValueError(f"Invalid score for {key}")

    if not isinstance(evaluation["feedback"], str):
        raise ValueError("Feedback must be text")

    return evaluation


def generate_next_question(weakest_skill):

    prompt = QUESTION_PROMPT.format(
        weakest_skill=weakest_skill
    )

    response = chat(
        model=MODEL_NAME,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        options={
            "temperature": 0.7,
            "num_predict": 200
        }
    )

    return response["message"]["content"].strip()
