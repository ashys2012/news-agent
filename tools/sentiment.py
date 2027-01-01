#sentiment.py
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from llm import ask_llm


def get_sentiment(text):
    """
    Uses the LLM to analyse sentiment of a text.
    Returns: positive, negative, or neutral + a short reason.
    """
    messages = [
        {
            "role": "user",
            "content": f"""Analyse the sentiment of this news headline.
Reply in this exact format and nothing else:
SENTIMENT: [positive/negative/neutral]
REASON: [one sentence explanation]

Headline: {text}"""
        }
    ]
    
    result = ask_llm(messages)
    return result


if __name__ == "__main__":
    test_headline = "Nvidia stock drops as spy fiasco involving CEO raises broader risk concerns"
    print("Testing sentiment analysis...")
    print(get_sentiment(test_headline))