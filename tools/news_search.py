#tools/news_search.py
import re
import xml.etree.ElementTree as ET

import requests


def clean_html(text):
    """Remove HTML tags from text."""
    if text is None:
        return ""
    return re.sub(r'<[^>]+>', '', text).strip()

def search_news(company_name):
    url = "https://news.google.com/rss/search"
    params = {"q": company_name, "hl": "en-US", "gl": "US", "ceid": "US:en"}
    
    response = requests.get(url, params=params)
    root = ET.fromstring(response.content)
    
    articles = []
    for item in root.findall(".//item")[:5]:
        title = clean_html(item.find("title").text)
        description = clean_html(item.find("description").text)
        articles.append({
            "title": title,
            "description": description
        })
    
    return articles


if __name__ == "__main__":
    results = search_news("NVIDIA")
    for i, article in enumerate(results):
        print(f"\nArticle {i+1}:")
        print("Title:", article["title"])
        print("Description:", article["description"])