#!/usr/bin/env python3
"""
Quick API Test Script
Tests the Spike AI Analytics API with sample queries
"""

import requests
import json
import sys
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configuration
BASE_URL = "http://localhost:8080"
PROPERTY_ID = os.getenv("GA4_PROPERTY_ID", "516816036")  # Fallback to known working property ID

def print_section(title):
    """Print section header"""
    print("\n" + "="*60)
    print(f"  {title}")
    print("="*60)

def test_health_check():
    """Test health check endpoint"""
    print_section("Testing Health Check")
    
    try:
        response = requests.get(f"{BASE_URL}/health")
        response.raise_for_status()
        
        data = response.json()
        print("[OK] Health check passed!")
        print(f"Status: {data.get('status')}")
        print(f"Service: {data.get('service')}")
        
        config = data.get('config', {})
        print(f"\nConfiguration:")
        print(f"  - LLM API Key: {'[OK] Configured' if config.get('llm_api_key_configured') else '[X] Missing'}")
        print(f"  - SEO Sheet URL: {'[OK] Configured' if config.get('seo_sheet_url_configured') else '[X] Missing'}")
        
        return True
    except Exception as e:
        print(f"[FAIL] Health check failed: {e}")
        return False

def test_query(name, query, property_id=None):
    """Test a single query"""
    print(f"\n[TEST] {name}")
    print(f"Query: {query}")
    
    payload = {"query": query}
    if property_id:
        payload["propertyId"] = property_id
    
    try:
        response = requests.post(
            f"{BASE_URL}/query",
            json=payload,
            timeout=30
        )
        response.raise_for_status()
        
        data = response.json()
        print(f"[OK] Success!")
        print(f"\nAnswer:\n{data.get('answer', 'No answer')[:500]}...")
        
        metadata = data.get('metadata', {})
        print(f"\nMetadata:")
        print(f"  - Intent: {metadata.get('intent')}")
        print(f"  - Tools Used: {metadata.get('tools_used')}")
        
        return True
    except requests.exceptions.HTTPError as e:
        print(f"[FAIL] HTTP Error: {e}")
        if e.response is not None:
            print(f"Response: {e.response.text[:200]}")
        return False
    except Exception as e:
        print(f"[FAIL] Failed: {e}")
        return False

def test_tier1_analytics():
    """Test Tier 1 - Analytics queries"""
    print_section("TIER 1 - Analytics Agent Tests")
    
    if not PROPERTY_ID or PROPERTY_ID == "YOUR_PROPERTY_ID":
        print("[WARN] GA4_PROPERTY_ID not set. Set it in .env or update PROPERTY_ID in this script.")
        print("Skipping analytics tests...")
        return
    
    tests = [
        {
            "name": "Simple Total Users Query",
            "query": "Give me total users and sessions in the last 7 days"
        },
        {
            "name": "Daily Breakdown",
            "query": "Give me a daily breakdown of page views, users, and sessions for the last 14 days"
        },
        {
            "name": "Traffic Source Analysis",
            "query": "What are the top 5 traffic sources in the last 30 days?"
        }
    ]
    
    passed = 0
    for test in tests:
        if test_query(test["name"], test["query"], PROPERTY_ID):
            passed += 1
    
    print(f"\n[RESULTS] {passed}/{len(tests)} tests passed")

def test_tier2_seo():
    """Test Tier 2 - SEO queries"""
    print_section("TIER 2 - SEO Agent Tests")
    
    tests = [
        {
            "name": "HTTPS Check",
            "query": "Which URLs do not use HTTPS?"
        },
        {
            "name": "Indexability Overview",
            "query": "Group all pages by indexability status and provide a count for each group"
        }
    ]
    
    passed = 0
    for test in tests:
        if test_query(test["name"], test["query"]):
            passed += 1
    
    print(f"\n[RESULTS] {passed}/{len(tests)} tests passed")

def test_tier3_multi_agent():
    """Test Tier 3 - Multi-agent queries"""
    print_section("TIER 3 - Multi-Agent System Tests")
    
    if not PROPERTY_ID or PROPERTY_ID == "YOUR_PROPERTY_ID":
        print("[WARN] GA4_PROPERTY_ID not set. Skipping multi-agent tests...")
        return
    
    tests = [
        {
            "name": "Analytics + SEO Fusion",
            "query": "What are the top 10 pages by page views in the last 14 days, and what are their corresponding title tags?"
        }
    ]
    
    passed = 0
    for test in tests:
        if test_query(test["name"], test["query"], PROPERTY_ID):
            passed += 1
    
    print(f"\n[RESULTS] {passed}/{len(tests)} tests passed")

def main():
    """Main test runner"""
    print("="*60)
    print("  Spike AI Analytics API - Test Suite")
    print("="*60)
    print(f"Base URL: {BASE_URL}")
    print(f"Property ID: {PROPERTY_ID}")
    
    # Test health check first
    if not test_health_check():
        print("\n[FAIL] Server is not running or health check failed!")
        print("Start the server with: uvicorn app.main:app --host 0.0.0.0 --port 8080")
        sys.exit(1)
    
    # Run tests
    try:
        test_tier1_analytics()
        test_tier2_seo()
        test_tier3_multi_agent()
        
        print_section("Test Suite Complete")
        print("[OK] All tests finished!")
        print("\nNote: Some tests may fail if configuration is incomplete.")
        print("Check SETUP_GUIDE.md for configuration instructions.")
        
    except KeyboardInterrupt:
        print("\n\n[WARN] Tests interrupted by user")
        sys.exit(1)

if __name__ == "__main__":
    main()
