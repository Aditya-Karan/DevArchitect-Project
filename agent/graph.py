# Load environment variables from .env file (API keys, configs, etc.)
from dotenv import load_dotenv
from langchain.globals import set_verbose, set_debug
from langchain_groq.chat_models import ChatGroq
from langgraph.constants import END
from langgraph.graph import StateGraph
from langgraph.prebuilt import create_react_agent

# Import project-specific prompts, states, and tools
from agent.prompts import *
from agent.states import *
from agent.tools import write_file, read_file, get_current_directory, list_files
from langchain_google_genai import ChatGoogleGenerativeAI
import os

# Load environment variables into runtime
_ = load_dotenv()

# Enable debugging and verbose logging for LangChain/LangGraph
set_debug(True)
set_verbose(True)

# Initialize Google Generative AI (Gemini) as the main LLM
llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-pro",
    google_api_key=os.getenv("GOOGLE_API_KEY")  # fallback if env not picked up
)


def planner_agent(state: dict) -> dict:
    """
    Planner Agent:
    - Takes the user's natural language prompt.
    - Converts it into a structured engineering Plan (Pydantic model).
    """
    user_prompt = state["user_prompt"]
    resp = llm.with_structured_output(Plan).invoke(
        planner_prompt(user_prompt)
    )
    if resp is None:
        raise ValueError("Planner did not return a valid response.")
    return {"plan": resp}


def architect_agent(state: dict) -> dict:
    """
    Architect Agent:
    - Takes the high-level Plan.
    - Breaks it into explicit engineering tasks (TaskPlan).
    - Each task specifies file, functions, dependencies, etc.
    """
    plan: Plan = state["plan"]
    resp = llm.with_structured_output(TaskPlan).invoke(
        architect_prompt(plan=plan.model_dump_json())
    )
    if resp is None:
        raise ValueError("Planner did not return a valid response.")

    # Keep original plan attached to the task plan for reference
    resp.plan = plan
    print(resp.model_dump_json())
    return {"task_plan": resp}


def coder_agent(state: dict) -> dict:
    """
    Coder Agent:
    - Iterates through implementation steps in TaskPlan.
    - For each step:
        * Reads the existing file (if any).
        * Generates updated code using tools (read_file, write_file, etc.).
        * Executes changes step by step.
    - Stops when all tasks are completed.
    """
    # Restore or initialize coding state
    coder_state: CoderState = state.get("coder_state")
    if coder_state is None:
        coder_state = CoderState(task_plan=state["task_plan"], current_step_idx=0)

    steps = coder_state.task_plan.implementation_steps
    # If all steps completed, mark process as DONE
    if coder_state.current_step_idx >= len(steps):
        return {"coder_state": coder_state, "status": "DONE"}

    # Current task details
    current_task = steps[coder_state.current_step_idx]
    existing_content = read_file.run(current_task.filepath)

    # Prepare prompts for the LLM
    system_prompt = coder_system_prompt()
    user_prompt = (
        f"Task: {current_task.task_description}\n"
        f"File: {current_task.filepath}\n"
        f"Existing content:\n{existing_content}\n"
        "Use write_file(path, content) to save your changes."
    )

    # Tools available to the coding agent
    coder_tools = [read_file, write_file, list_files, get_current_directory]
    react_agent = create_react_agent(llm, coder_tools)

    # Invoke ReAct agent to carry out the coding step
    react_agent.invoke({"messages": [{"role": "system", "content": system_prompt},
                                     {"role": "user", "content": user_prompt}]})

    # Move to the next task
    coder_state.current_step_idx += 1
    return {"coder_state": coder_state}


# ----------------- Build LangGraph Workflow -----------------

# Create a state graph to orchestrate planner → architect → coder
graph = StateGraph(dict)

# Register agents as nodes
graph.add_node("planner", planner_agent)
graph.add_node("architect", architect_agent)
graph.add_node("coder", coder_agent)

# Define flow between nodes
graph.add_edge("planner", "architect")
graph.add_edge("architect", "coder")

# Conditional loop: coder repeats until all tasks DONE
graph.add_conditional_edges(
    "coder",
    lambda s: "END" if s.get("status") == "DONE" else "coder",
    {"END": END, "coder": "coder"}
)

# Entry point is the planner
graph.set_entry_point("planner")

# Compile the graph into an executable agent
agent = graph.compile()

# ----------------- CLI Test Run -----------------
if __name__ == "__main__":
    # Example run: user asks to build a todo app
    result = agent.invoke({"user_prompt": "Build a colourful modern todo app in html css and js"},
                          {"recursion_limit": 100})
    print("Final State:", result)
