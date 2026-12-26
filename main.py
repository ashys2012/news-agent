# main.py
from tool_agent import run_agent_loop

print("🤖 News Sentiment Agent")
print("=" * 40)

company = input("Enter company name: ")

# Build the request naturally — the LLM figures out what to do
request = f"Find the latest news about {company}, analyse the sentiment of each headline, and save a report."

run_agent_loop(request)