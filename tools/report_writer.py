#tools/report_writer.py

import os
from datetime import datetime


def save_report(company_name, articles_with_sentiment):
    """
    Takes articles + sentiment results and saves a Markdown report.
    """
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M")
    filename = f"outputs/{company_name}_{timestamp}.md"
    
    # Make sure outputs folder exists
    os.makedirs("outputs", exist_ok=True)
    
    lines = []
    lines.append(f"# News Sentiment Report: {company_name}")
    lines.append(f"Generated: {timestamp}\n")
    lines.append("---\n")
    
    for i, item in enumerate(articles_with_sentiment):
        lines.append(f"## Article {i+1}")
        lines.append(f"**Title:** {item['title']}")
        lines.append(f"**Sentiment:**\n{item['sentiment']}\n")
        lines.append("---\n")
    
    report = "\n".join(lines)
    
    with open(filename, "w") as f:
        f.write(report)
    
    print(f"Report saved to: {filename}")
    return filename


if __name__ == "__main__":
    # Test with fake data
    test_data = [
        {
            "title": "Nvidia stock drops amid CEO scandal",
            "sentiment": "SENTIMENT: negative\nREASON: Stock drop due to scandal."
        },
        {
            "title": "Nvidia announces record GPU sales",
            "sentiment": "SENTIMENT: positive\nREASON: Record sales indicate strong demand."
        }
    ]
    save_report("NVIDIA", test_data)