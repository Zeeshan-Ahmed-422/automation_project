import os
import json
import time
from dotenv import load_dotenv

# Load .env variables
load_dotenv()

class TaskInterpreter:
    """
    Converts a user query and email into a step-by-step automation workflow.
    """

    def __init__(self):
        pass

    def interpret(self, user_prompt: str, user_email: str):
        """
        Generates workflow steps for the given user query and email.

        Args:
            user_prompt (str): The user's query, e.g., "Best phones under $400".
            user_email (str): The email to send the final PDF report to.

        Returns:
            dict: A dictionary representing the workflow steps and metadata.
        """
        if not user_prompt or not user_prompt.strip():
            raise ValueError("Empty prompt provided")
        if not user_email or not user_email.strip():
            raise ValueError("Email not provided")
        
        # Dynamic PDF title and email subject based on query
        pdf_title = f"Research Report - {user_prompt[:50]}"
        email_subject = f"AI Research Report: {user_prompt[:50]}"

        return {
            "original_request": user_prompt,
            "steps": [
                {
                    "id": "1",
                    "action": "search",
                    "args": {"query": user_prompt},
                    "description": f"Search for: {user_prompt}"
                },
                {
                    "id": "2", 
                    "action": "scrape",
                    "args": {"urls": {"$ref": "1"}},
                    "description": "Extract content from search result URLs"
                },
                {
                    "id": "3",
                    "action": "extractor", 
                    "args": {"input": {"$ref": "2"}},
                    "description": "Filter relevant content"
                },
                {
                    "id": "4",
                    "action": "summarizer",
                    "args": {"input": {"$ref": "3"}},
                    "description": "Summarize the information"
                },
                {
                    "id": "5",
                    "action": "generate_pdf",
                    "args": {"content": {"$ref": "4"}, "title": pdf_title},
                    "description": "Create PDF report"
                },
                {
                    "id": "6",
                    "action": "emailer", 
                    "args": {
                        "to_email": user_email,
                        "pdf_path": {"$ref": "5"},
                        "subject": email_subject,
                        "body": f"Your requested research report for query:\n\n{user_prompt}\n\nis attached."
                    },
                    "description": "Send PDF report via email"
                }
            ],
            "metadata": {
                "estimated_steps": 6,
                "created_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
            }
        }
