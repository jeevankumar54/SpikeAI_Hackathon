import requests
import json

# Configuration
BASE_URL = "http://localhost:8080"
QUERY = "From the SEO sheet, which addresses have a word count greater than 1000?"

def test_seo_query():
    """Test SEO query"""
    print("=" * 80)
    print("Testing SEO Query")
    print("=" * 80)
    print(f"\nQuery: {QUERY}\n")
    
    # Prepare request
    payload = {"query": QUERY}
    
    try:
        # Send request
        response = requests.post(
            f"{BASE_URL}/query",
            json=payload,
            timeout=30
        )
        response.raise_for_status()
        
        # Parse response
        data = response.json()
        
        # Display answer
        print("SUCCESS\n")
        print("ANSWER:")
        print("-" * 80)
        print(data.get('answer', 'No answer provided'))
        print("-" * 80)
        
        # Display metadata
        metadata = data.get('metadata', {})
        print(f"\nIntent: {metadata.get('intent')}")
        print(f"Tools Used: {metadata.get('tools_used')}")
        
        return True
        
    except requests.exceptions.RequestException as e:
        print(f"ERROR: {e}")
        if hasattr(e, 'response') and e.response is not None:
            print(f"Response: {e.response.text}")
        return False

if __name__ == "__main__":
    test_seo_query()