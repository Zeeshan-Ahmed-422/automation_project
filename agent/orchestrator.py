import asyncio
from typing import List, Dict
import logging
import os
from dotenv import load_dotenv

# Load .env variables
load_dotenv()
SERP_API_KEY = os.getenv("SERP_API_KEY")
if not SERP_API_KEY:
    raise RuntimeError("SERP_API_KEY not found in environment")

from agent.task_interpreter import TaskInterpreter
from tools import search, scraper, extractor, summarizer, pdf_gen,emailer

# ----------------------------
# Logging
# ----------------------------
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

# ----------------------------
# Tool mapping (REMOVED emailer for now)
# ----------------------------
TOOL_MAP = {
    "search": search.run,
    "scrape": scraper.run,
    "extractor": extractor.run,
    "filter": extractor.filter_data,
    "sort": extractor.sort_data,
    "summarizer": summarizer.run,
    "generate_pdf": pdf_gen.run,
     "emailer": emailer.run, 
}

# ----------------------------
# Agent Orchestrator
# ----------------------------
class AgentOrchestrator:
    def __init__(self, task_steps: List[Dict]):
        self.steps = task_steps
        self.results = {}

    async def execute_step(self, step: Dict):
        step_id = step.get("id")
        action = step.get("action")
        args = step.get("args", {})
        logging.info(f"Executing Step {step_id}: {action}")

        # Resolve $ref parameters
        resolved_args = {}
        for key, value in args.items():
            if isinstance(value, dict) and "$ref" in value:
                ref_step_id = str(value["$ref"])
                if ref_step_id in self.results:
                    resolved_args[key] = self.results[ref_step_id]
                    logging.info(f"  ✅ Using {len(self.results[ref_step_id])} items from step {ref_step_id}")
                else:
                    logging.warning(f"  ❌ Step {ref_step_id} not available yet")
                    resolved_args[key] = []
            else:
                resolved_args[key] = value

        tool_func = TOOL_MAP.get(action)
        if not tool_func:
            logging.warning(f"No tool mapped for action: {action}")
            return None

        try:
            if asyncio.iscoroutinefunction(tool_func):
                result = await tool_func(**resolved_args)
            else:
                result = await asyncio.to_thread(tool_func, **resolved_args)

            self.results[step_id] = result
            logging.info(f"Step {step_id} completed successfully.")
            return result
        except Exception as e:
            logging.error(f"Error executing {action} at Step {step_id}: {e}")
            return None

    async def run(self):
        for step in self.steps:
            retries = 3
            attempt = 0
            while attempt < retries:
                result = await self.execute_step(step)
                if result is not None:
                    break
                attempt += 1
                logging.info(f"Retrying Step {step['id']} ({attempt}/{retries})")
            else:
                logging.error(f"Step {step['id']} failed after {retries} attempts.")
        logging.info("All steps executed.")
        return self.results

# ----------------------------
# Example Usage
# ----------------------------
if __name__ == "__main__":
    import json

    # Example dynamic input
    user_query = input("Enter your search query: ")
    user_email = input("Enter your email: ")

    ti = TaskInterpreter()
    parsed_task = ti.interpret(user_prompt=user_query, user_email=user_email)
    task_steps = parsed_task["steps"]

    logging.info("🎯 FINAL Workflow Steps:")
    for step in task_steps:
        logging.info(f"  Step {step['id']}: {step['action']}")

    async def main():
        orchestrator = AgentOrchestrator(task_steps)
        results = await orchestrator.run()
        print("Final Results:", json.dumps(results, indent=2))

    asyncio.run(main())
