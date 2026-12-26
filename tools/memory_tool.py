# tools/memory_tool.py
import json
import os
from datetime import datetime

MEMORY_FILE = "memory/memory.json"  #this will contain the memory

# ── PIECE 1: Load & Save ──────────────────────────────────
# Every function calls these two helpers.
# They handle the file so the rest of the code never thinks about it.

def _load_memory():
    if not os.path.exists(MEMORY_FILE):  #checks if path exisits
        return {
            "companies_analysed": [],
            "sentiment_history": {}
        } # returns a list of companies analysd abd json probably of sentiments
    
    # ← ADD THIS: handle empty file
    with open(MEMORY_FILE, "r") as f: #if file exists then open
        content = f.read().strip()   #strip it open
        if not content:
            return {
                "companies_analysed": [],
                "sentiment_history": {}
            }
        return json.loads(content)

def _save_memory(data): # dump all the memory data
    os.makedirs("memory", exist_ok=True)
    with open(MEMORY_FILE, "w") as f:
        json.dump(data, f, indent=2)


# ── PIECE 2: remember_analysis ────────────────────────────
# Called after every agent run.
# Saves the scores from that run so we can trend them later.

def remember_analysis(company_name, scores):
    """
    scores = list of ints, e.g. [1, -1, 0, 1, 1]
    1 = positive, 0 = neutral, -1 = negative
    """
    memory = _load_memory()

    # Track which companies we've ever analysed
    if company_name not in memory["companies_analysed"]:
        memory["companies_analysed"].append(company_name) #if the company was not nalysed previouly add it

    # Build the entry for this run
    entry = { # create json
        "date": datetime.now().strftime("%Y-%m-%d"),
        "headlines_analysed": len(scores),
        "scores": scores,
        "overall": round(sum(scores) / len(scores), 2)  # e.g. 0.4 = mostly positive
    }

    # Append to this company's history (create it if first time)
    if company_name not in memory["sentiment_history"]: #add sentiment
        memory["sentiment_history"][company_name] = []

    memory["sentiment_history"][company_name].append(entry) # add the emetadat of entry
    _save_memory(memory)

    return f"Saved analysis for {company_name}. Overall score: {entry['overall']}"


# ── PIECE 3: recall_company ───────────────────────────────
# Called when the user asks "what do you know about Tesla?"
# Returns everything we've ever saved about that company.

def recall_company(company_name): #remembering
    memory = _load_memory()

    history = memory["sentiment_history"].get(company_name)

    if not history:
        return f"No memory found for {company_name}."

    return json.dumps(history, indent=2)


# ── PIECE 4: get_trend ────────────────────────────────────
# The interesting one — compares the last 2 runs.
# Tells the LLM whether sentiment is improving or worsening.

def get_trend(company_name):
    memory = _load_memory()

    history = memory["sentiment_history"].get(company_name, []) # from memory we get tthis

    if len(history) < 2:
        return f"Not enough data to trend {company_name}. Need at least 2 runs." #only less than 2 instance then ignore

    previous = history[-2]["overall"] #previous history sentiment value
    latest   = history[-1]["overall"] #latest one 
    delta    = round(latest - previous, 2) # checn the value incresse ot decresae

    if delta > 0: #we define the trend
        direction = "improving"
    elif delta < 0:
        direction = "worsening"
    else:
        direction = "unchanged"

    return (
        f"{company_name} sentiment is {direction}. "
        f"Previous score: {previous}, Latest score: {latest}, Change: {delta}"
    )

if __name__ == "__main__":
    # Simulate two runs for Tesla
    remember_analysis("Tesla", [1, -1, 0, 1, 1])
    remember_analysis("Tesla", [-1, -1, 0, -1, 0])

    print(recall_company("Tesla"))
    print(get_trend("Tesla"))