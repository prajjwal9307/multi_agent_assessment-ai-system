from pydantic import BaseModel

class EvaluationOutput(BaseModel):
    score:int
    feedback:str
    next_question_difficulty: str

class QuestionOutput(BaseModel):
    question: str
    
