#tool_agent.py
import requests
import json
from tools.news_search import search_news
from tools.sentiment import get_sentiment
from tools.memory_tool import remember_analysis, recall_company, get_trend


OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL_NAME = "gemma4:latest"

tools = [
    {
        "type": "function",
        "function": {
            "name": "search_news",
            "description": "Search for recent news articles about a company",
            "parameters": {
                "type": "object",
                "properties": {
                    "company_name": {
                        "type": "string",
                        "description": "The name of the company to search news for"
                    }
                },
                "required": ["company_name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_sentiment",
            "description": "Analyse the sentiment of a news headline",
            "parameters": {
                "type": "object",
                "properties": {
                    "text": {
                        "type": "string",
                        "description": "The headline text to analyse"
                    }
                },
                "required": ["text"]
            }
        }
    },


    {
        "type": "function",
        "function": {
            "name": "remember_analysis",
            "description": "Save the sentiment analysis results for a company to memory after analysing all headlines",
            "parameters": {
                "type": "object",
                "properties": {
                    "company_name": {
                        "type": "string",
                        "description": "The company name"
                    },
                    "scores": {
                        "type": "array",
                        "items": {"type": "integer"},
                        "description": "List of sentiment scores: 1=positive, 0=neutral, -1=negative. One per headline."
                    }
                },
                "required": ["company_name", "scores"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "recall_company",
            "description": "Retrieve past sentiment analysis history for a company from memory",
            "parameters": {
                "type": "object",
                "properties": {
                    "company_name": {
                        "type": "string",
                        "description": "The company name to recall history for"
                    }
                },
                "required": ["company_name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_trend",
            "description": "Compare the last two sentiment runs for a company to see if sentiment is improving or worsening",
            "parameters": {
                "type": "object",
                "properties": {
                    "company_name": {
                        "type": "string",
                        "description": "The company name to get the trend for"
                    }
                },
                "required": ["company_name"]
            }
        }
    },



]

# ── PIECE 3: The Middleman ─────────────────────────────────
# This function:
#   1. looks at what tool the LLM requested
#   2. actually runs it
#   3. returns the result as a string

def run_tool(tool_name, tool_args):
    print(f"  Running tool: {tool_name}")
    print(f"  With args: {tool_args}")

    if tool_name == "search_news":
        result = search_news(tool_args["company_name"])
        # result is a list of articles, convert to string so LLM can read it
        return json.dumps(result)

    elif tool_name == "get_sentiment":
        result = get_sentiment(tool_args["text"])
        return result

    # In run_tool(), add these 3 new elif blocks
    elif tool_name == "remember_analysis":
        result = remember_analysis(tool_args["company_name"], tool_args["scores"])
        return result

    elif tool_name == "recall_company":
        result = recall_company(tool_args["company_name"])
        return result

    elif tool_name == "get_trend":
        result = get_trend(tool_args["company_name"])
        return result

    else:
        return f"Error: unknown tool {tool_name}"


def ask_llm_with_tools(messages):
    payload = {
        "model": MODEL_NAME,
        "messages": messages,
        "tools": tools,      # <-- this is new! we pass the menu
        "stream": False
    }
    response = requests.post(OLLAMA_URL, json=payload)
    data = response.json()
    return data["message"]   # returns the whole message, not just content

# ── PIECE 4: The Loop ──────────────────────────────────────
# This is the brain of the agent
# It keeps going until the LLM says "I'm done"

def run_agent_loop(user_request):
    print(f"\nStarting agent for: {user_request}")
    print("=" * 40)

    messages = [
        #  Add this system message — gives the LLM clear instructions
        # Replace your existing system prompt with this
        {
            "role": "system",
            "content": """You are a news sentiment analyst with memory. When given a company name you must:
        1. Call recall_company to check if you have past data on this company
        2. Call search_news to get current headlines
        3. Call get_sentiment on EVERY headline one by one
        4. Call remember_analysis with the company name and a score for each headline (1=positive, 0=neutral, -1=negative)
        5. Call get_trend if there is past data to compare against
        6. Give a final answer summarising current sentiment AND any trend you found

        Do not skip any steps. Analyse every single headline."""
        },
        {
            "role": "user",
            "content": user_request
        }
    ]

    step = 1
    while True:
        print(f"\n--- Step {step} ---")

        response = ask_llm_with_tools(messages)

        if response.get("tool_calls"):
            tool_call = response["tool_calls"][0]
            tool_name = tool_call["function"]["name"]
            tool_args = tool_call["function"]["arguments"]

            print(f"🔨 LLM wants to call: {tool_name}")

            tool_result = run_tool(tool_name, tool_args)

            print(f"  Tool result received")

            messages.append(response)
            messages.append({
                "role": "tool",
                "name": tool_name,
                "content": tool_result
            })

        else:
            print("\n LLM has finished!")
            print("\nFinal Answer:")
            print(response["content"])
            break

        step += 1


# ── RUN IT ─────────────────────────────────────────────────
if __name__ == "__main__":
    run_agent_loop("Find me the latest news about Tesla and analyse the sentiment of each headline")