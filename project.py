
from pydantic import BaseModel
from langgraph.graph import StateGraph, START, END
from langchain_core.prompts import ChatPromptTemplate
from dotenv import load_dotenv
load_dotenv()

from langchain_openai.chat_models import ChatOpenAI

llm = ChatOpenAI()

class State(BaseModel):
    application: str
    experience: str = ""  # default empty string
    skill_match: str = ""  # default empty string
    response: str = ""  # default empty string

workflow = StateGraph(State)

def categorize_experience(state: State) -> State:
    print("\n categorizing experience")
    prompt_template = ChatPromptTemplate.from_template(
        "Based on the following application, categorize the candidate as 'Entry-level', 'Mid-level' or 'Senior-level'"
        "Application: {application}"
    )
    chain = prompt_template | llm
    experience = chain.invoke({"application": state.application}).content
    print(f"experience: {experience}")
    state.experience = experience
    return state

def assess_skill(state: State) -> State:
    print("\n assessing skill")
    prompt_template = ChatPromptTemplate.from_template(
        "Based on the job application for a Python Developer, assess the Candidate's Skillset"
        "Respond with 'Match' or 'No-Match'"
        "Application: {application}"
    )
    chain = prompt_template | llm
    skill = chain.invoke({"application": state.application}).content
    print(f"skill: {skill}")
    state.skill_match = skill
    return state

def schedule_interview(state: State) -> State:
    print("\n schedule interview")
    state.response = "Candidate has been scheduled for HR interview"
    return state

def escalate(state: State) -> State:
    print("\n escalate")
    state.response = "Candidate has been escalated"
    return state

def reject_application(state: State) -> State:
    print("\n reject application")
    state.response = "Candidate has been rejected"
    return state

def route_application(state: State) -> str:
    print("\n route application")
    next_node = ''
    if state.skill_match == "Match":
        next_node = "schedule_interview"
    elif state.experience == "Senior-level":
        next_node = "escalate"
    else:
        next_node = "reject_application"
    return next_node

workflow.add_edge(START, "categorize_experience")

workflow.add_node("categorize_experience", categorize_experience)
workflow.add_node("assess_skill", assess_skill)
workflow.add_node("schedule_interview", schedule_interview)
workflow.add_node("escalate", escalate)
workflow.add_node("reject_application", reject_application)

workflow.add_edge("assess_skill", END)
workflow.add_edge("schedule_interview", END)
workflow.add_edge("escalate", END)
workflow.add_edge("reject_application", END)

workflow.add_edge("categorize_experience", "assess_skill")
workflow.add_conditional_edges("assess_skill", route_application)

app = workflow.compile()

def run_application(application: str):
    print("\n run application")
    state =State(application= application)
    result = app.invoke(state)
    print(f"result: {result}")
    return {
        "experience": result["experience"],
        "skill_match": result["skill_match"],
        "response": result["response"],
    }

application = "I have 10 years of experience in Software Engineering with expertize in JAVA"

result = run_application(application)
print(result)