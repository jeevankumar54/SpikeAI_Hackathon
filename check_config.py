"""
Quick diagnostic script to check if LITELLM_API_KEY is loaded
"""
import os
from dotenv import load_dotenv
import requests

print("=" * 80)
print("CONFIGURATION DIAGNOSTIC")
print("=" * 80)

# Load .env file
load_dotenv()

# Check if API key is in environment
api_key = os.getenv("LITELLM_API_KEY")
seo_url = os.getenv("SEO_SHEET_URL")

print("\n1. Environment Variables Check:")
print("-" * 80)
if api_key:
    print(f"[OK] LITELLM_API_KEY is loaded")
    print(f"     Length: {len(api_key)} characters")
    print(f"     Preview: {api_key[:10]}...{api_key[-5:] if len(api_key) > 15 else ''}")
else:
    print("[FAIL] LITELLM_API_KEY is NOT loaded")

if seo_url:
    print(f"[OK] SEO_SHEET_URL is loaded")
else:
    print("[FAIL] SEO_SHEET_URL is NOT loaded")

# Check server health endpoint
print("\n2. Server Health Check:")
print("-" * 80)
try:
    response = requests.get("http://localhost:8080/health", timeout=5)
    if response.status_code == 200:
        data = response.json()
        print("[OK] Server is running")
        print(f"     Status: {data.get('status')}")
        config = data.get('config', {})
        
        if config.get('llm_api_key_configured'):
            print("     [OK] API key is configured in running server")
        else:
            print("     [FAIL] API key is NOT configured in running server")
            
        if config.get('seo_sheet_url_configured'):
            print("     [OK] SEO Sheet URL is configured")
        else:
            print("     [FAIL] SEO Sheet URL is NOT configured")
    else:
        print(f"[FAIL] Server returned status: {response.status_code}")
except Exception as e:
    print(f"[FAIL] Cannot connect to server: {e}")

# Test LLM endpoint
print("\n3. LLM Proxy Test:")
print("-" * 80)
if api_key:
    try:
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}"
        }
        payload = {
            "model": "gemini-2.5-flash",
            "messages": [{"role": "user", "content": "Hello"}],
            "temperature": 0.1
        }
        response = requests.post(
            "http://3.110.18.218/chat/completions",
            headers=headers,
            json=payload,
            timeout=10
        )
        
        if response.status_code == 200:
            print("[OK] API key is VALID - LLM proxy responds correctly")
        elif response.status_code == 401:
            print("[FAIL] API key is INVALID - Got 401 Unauthorized")
            print(f"       Response: {response.text[:200]}")
        else:
            print(f"[WARN] Unexpected response: {response.status_code}")
            print(f"       Response: {response.text[:200]}")
    except Exception as e:
        print(f"[FAIL] Cannot test LLM proxy: {e}")
else:
    print("[SKIP] No API key loaded")

print("\n" + "=" * 80)
print("DIAGNOSIS COMPLETE")
print("=" * 80)

