import requests

BASE_URL = "http://localhost:8080"
PROPERTY_ID = "516816036"
QUERY = "Show me total users and sessions in the last 7 days"

print("=" * 80)
print("Testing GA4 Query")
print("=" * 80)
print(f"Property ID: {PROPERTY_ID}")
print(f"Query: {QUERY}\n")

# Send request
response = requests.post(
    f"{BASE_URL}/query",
    json={
        "propertyId": PROPERTY_ID,
        "query": QUERY
    },
    timeout=30
)

# Display response
if response.status_code == 200:
    data = response.json()
    print("SUCCESS\n")
    print("ANSWER:")
    print("-" * 80)
    print(data.get('answer', 'No answer'))
    print("-" * 80)
    print(f"\nIntent: {data.get('metadata', {}).get('intent')}")
    print(f"Tools Used: {data.get('metadata', {}).get('tools_used')}")
else:
    print(f"ERROR: {response.status_code}")
    print(response.text)
