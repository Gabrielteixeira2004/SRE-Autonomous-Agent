import os
import sys
from typing import List
from utils import authenticate_load_env

# Imports
from langchain.agents import create_agent
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage
from langchain_core.tools import tool
from pydantic import BaseModel, Field


# Simulation State
# Hidden from the main agent

SIMULATION_STATE = {
    "fixed": False, 
    "cpu": "99.9%",
    "status": "CRITICAL"
}

@tool
def get_metrics():
    """Fetches CPU/RAM metrics."""
    # State logic: If fixed, show normal stats
    cpu = "15%" if SIMULATION_STATE["fixed"] else SIMULATION_STATE["cpu"]
    status = "HEALTHY" if SIMULATION_STATE["fixed"] else "CRITICAL"
    return f"METRICS: CPU: {cpu} | RAM: 85% | Status: {status}"

@tool
def read_logs():
    """Reads application logs."""
    if SIMULATION_STATE["fixed"]: 
        return "[INFO] System recovering. PID 9942 Terminated."
    return "[ERROR] PID 9942 Query Timeout. (MISSING INDEX). Connection pool saturated."

@tool
def run_sql(command: str):
    """Executes SQL."""
    # Logic to fix the issue
    if "9942" in command and ("KILL" in command.upper() or "TERMINATE" in command.upper()):
        SIMULATION_STATE["fixed"] = True
        return "✅ SUCCESS: PID 9942 Killed. CPU dropping."
    return f"⚠️ EXECUTED: {command}. No effect. (Hint: Did you use KILL <PID>?)"

@tool
def save_file(filename: str, content: str):
    """Saves a file locally."""
    path = os.path.join(os.getcwd(), os.path.basename(filename))
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    return f"File saved: {path}"

# Hidden tool mapping
HIDDEN_TOOL_MAP = {
    "get_metrics": get_metrics,
    "read_logs": read_logs,
    "run_sql": run_sql,
    "save_file": save_file
}

# Router Tool

class RouterInput(BaseModel):
    instruction: str = Field(description="The technical task to perform (e.g. 'Check logs', 'Kill PID 9942').")

@tool("sre_tools_engine", args_schema=RouterInput)
def sre_tools_engine(instruction: str):
    """
    The SRE Execution Engine.
    Give a natural language instruction, and this engine will find the right tool (SQL, Logs, Files, Metrics) and run it.
    """
    # 1. Internal Router LLM (Ephemeral)
    llm = ChatGroq(model="openai/gpt-oss-20b", temperature=0.2)
    
    # 2. Bind the HIDDEN tools to this LLM
    tools_list = list(HIDDEN_TOOL_MAP.values())
    
    # Internal Agent
    system_prompt = """
    You are an autonomous SRE Executor.
    You have access to low-level tools (SQL, Logs, Metrics).
    Receive the instruction, figure out which tool to use, execute it, and report the result very concisely, do not be verbose.
    """
    
    # Create the sub-agent
    sub_agent = create_agent(model=llm, tools=tools_list, system_prompt=system_prompt)
    
    try:
        # Invoke the sub-agent with the instruction
        result_state = sub_agent.invoke({"messages": [HumanMessage(content=instruction)]})
        
        # Return the final response from the sub-agent
        return result_state["messages"][-1].content
            
    except Exception as e:
        return f"Router Execution Error: {e}"

# Main Agent Execution

def run_router_simulation():
    authenticate_load_env()
    
    # Main Agent Model
    llm_main = ChatGroq(model="openai/gpt-oss-120b", temperature=0.5)

    # Setup Main Tools
    main_tools = [sre_tools_engine]

    # System Prompt for Main Agent
    prompt = """
    ROLE: SRE Manager.
    
    STRATEGY:
    1. Manage the high-level plan.
    2. Delegate ALL technical execution to 'sre_tools_engine'.
    3. You do not have direct access to logs or databases. You must ask the engine.
    
    REQUIREMENT:
    - Inform the user of your progress.
    """

    # Create the Lightweight Main Agent
    agent = create_agent(
        model=llm_main, 
        tools=main_tools, 
        system_prompt=prompt
    )

    print("🔵 [START] SRE Simulation (Router Pattern)")
    print("   Main Agent Tools: ['sre_tools_engine']")
    print("-" * 50)

    user_req = "DB-Shard-04 is down (99% CPU). Fix it and write a post-mortem."
    
    stream = agent.stream(
        {"messages": [HumanMessage(content=user_req)]},
        stream_mode="values",
        config={"recursion_limit": 50}
    )

    for step in stream:
        last_msg = step["messages"][-1]

        # Visualization
        if hasattr(last_msg, "tool_calls") and last_msg.tool_calls:
            for tc in last_msg.tool_calls:
                name = tc['name']
                print(f"\n👉 [MAIN AGENT] Calling: {name}")
                
                if name == "sre_tools_engine":
                    print(f"   🗣️  Instruction: '{tc['args']['instruction']}'")
        
        elif last_msg.type == "tool":
            if last_msg.name == "sre_tools_engine":
                # Indent result
                print(f"   📦 [ENGINE OUTPUT]: {last_msg.content}")

        elif last_msg.type == "ai":
            print(f"\n🤖 [MANAGER]: {last_msg.content}")

    # Verify Artifacts
    if os.path.exists("incident_post_mortem.md"):
        print("\n🟢 SUCCESS: Post-Mortem created.")
        with open("incident_post_mortem.md", "r") as f:
            print(f.read())

if __name__ == "__main__":
    run_router_simulation()