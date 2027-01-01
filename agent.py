#agent.py

from llm import ask_llm
from tools.news_search import search_news
from tools.report_writer import save_report
from tools.sentiment import get_sentiment


def run_agent(company_name):
    print(f"\n🤖 Agent starting for: {company_name}")
    print("=" * 40)

    # STEP 1 - Search for news
    print("\n📰 Step 1: Searching for news...")
    articles = search_news(company_name)
    print(f"Found {len(articles)} articles")

    # STEP 2 - Analyse sentiment of each article
    print("\n🔍 Step 2: Analysing sentiment...")
    articles_with_sentiment = []
    for i, article in enumerate(articles):
        print(f"  Analysing article {i+1}...")
        sentiment = get_sentiment(article["title"])
        articles_with_sentiment.append({
            "title": article["title"],
            "sentiment": sentiment
        })

    # STEP 3 - Ask LLM for overall summarys
    print("\n🧠 Step 3: Generating overall summary...")
    all_headlines = "\n".join([a["title"] for a in articles])
    messages = [
        {
            "role": "user",
            "content": f"""You are a financial analyst.
Based on these headlines about {company_name}, write a 3 sentence summary of the overall situation and potential market impact.

Headlines:
{all_headlines}

Summary:"""
        }
    ]
    summary = ask_llm(messages)
    print("\nSummary:", summary)

    # STEP 4 - Save the report
    print("\n💾 Step 4: Saving report...")
    articles_with_sentiment.append({
        "title": "OVERALL SUMMARY",
        "sentiment": summary
    })
    report_path = save_report(company_name, articles_with_sentiment)

    print(f"\n✅ Agent complete! Report saved to: {report_path}")

if __name__ == "__main__":
    run_agent("Apple")