import asyncio
from agent.orchestrator import AgentOrchestrator
from agent.task_interpreter import TaskInterpreter
from backend.database import tasks_db

def run_agent(query: str, email: str):
    """
    Wrapper to run async orchestrator from synchronous FastAPI task.
    """
    # 1️⃣ Parse user input dynamically (query + email)
    ti = TaskInterpreter()
    parsed_task = ti.interpret(user_prompt=query, user_email=email)
    steps = parsed_task["steps"]

    # 2️⃣ Create orchestrator
    orchestrator = AgentOrchestrator(steps)

    # 3️⃣ Run orchestrator async in synchronous context
    results = asyncio.run(orchestrator.run())

    return results


def run_automation_task(task_id: str, request_data: dict):
    """
    FastAPI BackgroundTasks entry point
    """
    try:
        tasks_db[task_id]["status"] = "running"

        # Run the orchestrator with the query and email
        result = run_agent(query=request_data["query"], email=request_data["email"])

        # Update task status and result
        tasks_db[task_id]["status"] = "completed"
        tasks_db[task_id]["result"] = result

    except Exception as e:
        tasks_db[task_id]["status"] = "failed"
        tasks_db[task_id]["error"] = str(e)
