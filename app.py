from langgraph.graph import StateGraph,START,END
from typing import TypedDict,List
from prompt import generate_question_prompt, evaluation_prompt,generate_feedback
from llm import llm
from structured_output import QuestionOutput, EvaluationOutput




class AgentState(TypedDict):
    student_name:str
    assessment_type:str
    total_questions_number:int
    curr_question_number:int
    curr_question:str
    curr_question_difficulty:str
    curr_question_ans:str
    question_history:List[str]
    scores:int
    feedback:List[str]


# Node 1: Initialization
def initialization(state:AgentState):
    student_name=input("Enter Your Name: ")
    assessment_type=input("Enter the Assessment_type:")
    total_questions_number=int(input("Enter the Total Number Question during Test: "))
    return{
        "student_name":student_name,
        "assessment_type":assessment_type,
        "total_questions_number":total_questions_number,
        "scores":0,
        "curr_question_number":0,
        "curr_question_difficulty":"easy",
        "question_history":[],
        "feedback":[]
    }


# Node 2
def generate_question(state:AgentState):
    structured_llm=llm.with_structured_output(QuestionOutput)
    prompt = generate_question_prompt.invoke({
        "assessment_type": state.get("assessment_type"),
        "difficulty": state.get("curr_question_difficulty"),
        "question_history": "\n".join(state.get("question_history", []))
    })

    response = structured_llm.invoke(prompt)
    print("Question: ",response.question)
    history = state.get("question_history", [])
    history.append(response.question)

    return{
        "curr_question_number":state.get("curr_question_number",0)+1,
        "curr_question":response.question,
        "question_history":history
    }

# Node 3
def student_give_current_question_ans(state:AgentState):
    ans=input("Enter the Answer: ")
    return{
        "curr_question_ans":ans
    }

# Node 4
def Evaluation(state:AgentState):
    structured_llm = llm.with_structured_output(EvaluationOutput)
    prompt=evaluation_prompt.invoke({
        "curr_question":state["curr_question"],
        "curr_question_ans":state["curr_question_ans"]
    })
    response=structured_llm.invoke(
        prompt
    )
    feedback = state["feedback"]
    feedback.append(response.feedback)
    return{
        "scores":state["scores"]+response.score,
        "feedback":feedback,
        "curr_question_difficulty":response.next_question_difficulty
    }
# Node 5
def feedback_generate(state:AgentState):
    prompt=generate_feedback.invoke({
        "feedback_list":"\n".join(state["feedback"])
    })
    response=llm.invoke(prompt)
    print("\n===== FINAL SCORE =====\n")
    print(f"{state['scores']} out of {state['total_questions_number'] * 10}")
    print("\n===== 20 DAY ROADMAP =====\n")
    print(response.content)
    return{}


graph=StateGraph(AgentState)

graph.add_node("initialization",initialization)
graph.add_node("generate_question",generate_question)
graph.add_node("student_give_current_question_ans",student_give_current_question_ans)
graph.add_node("Evaluation",Evaluation)
graph.add_node("feedback_generate",feedback_generate)



graph.add_edge(START,"initialization")
graph.add_edge("initialization","generate_question")
graph.add_edge("generate_question","student_give_current_question_ans")
graph.add_edge("student_give_current_question_ans","Evaluation")

# Node 2,3,4 run Multiple Time so we Build Conditional Edges for this
def should_continues(state:AgentState):
    if(state["curr_question_number"]<state["total_questions_number"]):
        return "continue"
    else:
        return "stop"

graph.add_conditional_edges("Evaluation",should_continues,{
    "continue":"generate_question", "stop": "feedback_generate"
})

graph.add_edge("feedback_generate",END)

app=graph.compile()
result=app.invoke({})
print(result)







