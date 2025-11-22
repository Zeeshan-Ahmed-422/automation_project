import asyncio
import logging
import os
from serpapi import GoogleSearch
from dotenv import load_dotenv

logging.basicConfig(level=logging.INFO)

# Load .env variables
load_dotenv()
API_KEY = os.getenv("SERP_API_KEY")  # <-- FIXED

async def run(query: str, num_results: int = 5):
    logging.info(f"Searching live for: {query}")

    loop = asyncio.get_running_loop()

    # Sync function wrapped for async execution
    def fetch():
        params = {
            "engine": "google",
            "q": query,
            "num": num_results,
            "api_key": API_KEY
        }
        return GoogleSearch(params).get_dict()

    # Run in executor (non-blocking)
    results = await loop.run_in_executor(None, fetch)

    organic = results.get("organic_results", [])
    data = [{"title": item.get("title"), "link": item.get("link")} for item in organic]

    return data

# Example usage
async def main():
    results = await run("best phones under $400")
    print(results)

if __name__ == "__main__":
    import asyncio

    query = input("Enter search query: ")
    results = asyncio.run(run(query))
    print(results)
