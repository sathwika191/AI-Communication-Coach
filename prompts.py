
EVALUATION_PROMPT = """
You are an expert interview communication coach.

Evaluate the user's answer based on the question.

Question:
{question}

User's Answer:
{answer}

Evaluate these five categories:

1. clarity: How clearly did the user communicate?
2. structure: Is the answer logically organized?
3. grammar: Is the grammar correct?
4. conciseness: Is the answer short and meaningful?
5. answer_quality: Does the answer address the question?

Give each category a score from 1 to 10.

Provide practical feedback explaining what the user
did well and what needs improvement.

Return ONLY valid JSON in this exact format:

{{
    "clarity": 7,
    "structure": 6,
    "grammar": 8,
    "conciseness": 7,
    "answer_quality": 8,
    "feedback": "Your answer is clear, but improve its structure."
}}

All scores must be numbers between 1 and 10.
Do not include Markdown or code fences.
"""


QUESTION_PROMPT = """
You are a personal communication coach.

The user's weakest communication skill is:
{weakest_skill}

Generate one practical interview or workplace
communication exercise to improve this skill.

Guidelines:

If the skill is structure:
Ask the user to organize the answer using
Problem -> Approach -> Technology -> Result.

If the skill is clarity:
Ask the user to explain a technical concept
in simple language.

If the skill is grammar:
Generate an exercise that encourages
grammatically correct sentences.

If the skill is conciseness:
Ask the user to explain something in a
short and meaningful way.

If the skill is answer_quality:
Generate a relevant question that tests
whether the user answers the question directly.

Return only the question and exercise instructions.
"""
