from langchain_core.prompts import ChatPromptTemplate

generate_question_prompt=ChatPromptTemplate.from_template("""
You are an expert technical assessment generator.

Your task is to generate a new assessment question based on the provided inputs.

Inputs:
- Assessment Type: {assessment_type}
- Difficulty Level: {difficulty}
- Previously Asked Questions: {question_history}

Instructions:
1. Generate exactly one new question.
2. The question must match the given assessment type and difficulty level.
3. Do NOT repeat or closely resemble any question from the previously asked questions.
4. Ensure the generated question tests a different concept or approach from the historical questions.
5. The question should be clear, unambiguous, and self-contained.
6. If the assessment type is coding then include this all in Question:
   - Include problem statement.
   - Include constraints.
   - Provide 2-3 sample test cases.
7. If the assessment type is MCQ:
   - Generate 4 options and Include it in the Question.
8. If the assessment type is descriptive:
   - Generate a thought-provoking question suitable for the difficulty level.
9. Avoid plagiarism and create an original question.

Output Format (JSON):

{{
  "question": "Detailed question statement"
}}
""")



evaluation_prompt = ChatPromptTemplate.from_template("""
You are an expert assessment evaluator.

Your task is to evaluate the student's answer for the given question.

Question:
{curr_question}

Student Answer:
{curr_question_ans}

Instructions:
1. Evaluate the answer based on correctness, completeness, and clarity.
2. Give a score between 0 and 10.
3. If the answer is completely correct, give a score close to 10.
4. If the answer is partially correct, assign an appropriate score.
5. If the answer is incorrect or irrelevant, give a low score.
6. Based on the score, decide the difficulty level of the next question:
   - Score 0-3  → next_question_difficulty = "easy"
   - Score 4-7  → next_question_difficulty = "medium"
   - Score 8-10 → next_question_difficulty = "hard"

Return the result strictly in the following JSON format:

{{
    "score": <integer>,
    "feedback": "<brief explanation of the evaluation>",
    "next_question_difficulty": "<easy/medium/hard>"
}}
""")


generate_feedback = ChatPromptTemplate.from_template("""
You are an expert mentor and learning coach.

You are given a list of feedback collected from a student's assessments.

Feedback List:
{feedback_list}

Your task is to analyze the feedback and create a personalized 20-day learning roadmap.

Instructions:
1. Carefully analyze all feedback points to identify the student's strengths and weaknesses.
2. Focus more on weak areas while also reinforcing strong concepts.
3. Create a day-by-day roadmap for exactly 20 days.
4. For each day, include:
   - Topics to study
   - Practice tasks/problems
   - Learning goals
5. Progressively increase the difficulty level over time.
6. Include revision days and mock assessment days.
7. Ensure the roadmap is practical and achievable.
8. Provide motivational tips wherever appropriate.

Return the response in the following format:

Day 1:
- Topics:
- Learning Goal:
- Practice:

Day 2:
- Topics:
- Learning Goal:
- Practice:

...

Day 20:
- Topics:
- Learning Goal:
- Practice:

Finally, provide:
- Overall Strengths
- Areas Needing Improvement
- Final Recommendations
""")

