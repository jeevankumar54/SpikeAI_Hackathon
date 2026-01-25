import requests
import json

BASE_URL = "http://localhost:8080"

# Test with a query that matches actual sheet columns
queries = [
    "Show me all URLs with their status codes",
    "Which URLs have status code 200?",
    "Show me all addresses with content type text/html"
]

for query in queries:
    print(f"\n{'='*80}")
    print(f"Query: {query}")
    print('='*80)
    
    response = requests.post(
        f"{BASE_URL}/query",
        json={"query": query},
        timeout=30
    )
    
    data = response.json()
    print(f"\nAnswer (first 500 chars):")
    print(data.get('answer', 'No answer')[:500])
    print(f"\nIntent: {data.get('metadata', {}).get('intent')}")
    print(f"Tools: {data.get('metadata', {}).get('tools_used')}")

