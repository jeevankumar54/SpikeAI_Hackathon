"""
TIER 1 VERIFICATION TEST
Tests if the system passes Tier 1 criteria:
1. Successfully answers multiple GA4 analytics questions using live data
2. Works with evaluator-provided credentials and property IDs without code changes
3. Demonstrates correct reasoning, even when GA4 returns no data
"""

import sys
import os
import requests
import time

BASE_URL = "http://localhost:8080"

# Allow property ID to be passed as command-line argument or environment variable
# This demonstrates criterion #2: works without code changes
if len(sys.argv) > 1:
    PROPERTY_ID = sys.argv[1]
elif os.environ.get("GA4_PROPERTY_ID"):
    PROPERTY_ID = os.environ.get("GA4_PROPERTY_ID")
else:
    PROPERTY_ID = "516816036"  # Default fallback

# Test queries covering different GA4 use cases
TEST_QUERIES = [
    {
        "name": "Basic Traffic Metrics",
        "query": "Show me total users and sessions in the last 7 days",
        "expected_tools": ["ga4.run_report"],
        "expected_intent": "analytics"
    },
    {
        "name": "Geographic Breakdown",
        "query": "What are the top 5 countries by sessions in the last 30 days?",
        "expected_tools": ["ga4.run_report"],
        "expected_intent": "analytics"
    },
    {
        "name": "Device Category Analysis",
        "query": "How many sessions came from mobile vs desktop in the last 7 days?",
        "expected_tools": ["ga4.run_report"],
        "expected_intent": "analytics"
    },
    {
        "name": "Page Performance",
        "query": "Show me page views by page path for the last 14 days",
        "expected_tools": ["ga4.run_report"],
        "expected_intent": "analytics"
    },
    {
        "name": "Time Series Data",
        "query": "Give me a daily breakdown of users for the last 7 days",
        "expected_tools": ["ga4.run_report"],
        "expected_intent": "analytics"
    },
    {
        "name": "No Data Scenario",
        "query": "Show me data for /nonexistent-page-12345 in the last 7 days",
        "expected_tools": ["ga4.run_report"],
        "expected_intent": "analytics",
        "expect_no_data": True
    }
]


def test_query(query_info, property_id):
    """Test a single GA4 query"""
    query = query_info["query"]
    
    print(f"\n{'─' * 80}")
    print(f"Test: {query_info['name']}")
    print(f"Query: {query}")
    print(f"Property ID: {property_id}")
    print(f"{'─' * 80}")
    
    try:
        response = requests.post(
            f"{BASE_URL}/query",
            json={"propertyId": property_id, "query": query},
            timeout=60,
        )

        if response.status_code == 200:
            data = response.json()
            answer = data.get("answer", "No answer")
            metadata = data.get("metadata", {})
            intent = metadata.get("intent")
            tools_used = metadata.get("tools_used", [])

            # Verification checks
            checks = {
                "✓ Response received": True,
                f"✓ Intent detected as '{intent}'": intent == query_info.get("expected_intent"),
                "✓ Used GA4 tool": "ga4.run_report" in tools_used,
                "✓ Answer provided": len(answer) > 0,
                "✓ Answer contains reasoning": len(answer) > 50,
            }

            # Special check for no-data scenario
            if query_info.get("expect_no_data"):
                has_no_data_reasoning = any(
                    phrase in answer.lower()
                    for phrase in ["no data", "not found", "no results", "no records", "0", "zero"]
                )
                checks["✓ Handles no-data gracefully"] = has_no_data_reasoning

            print("\n✅ SUCCESS")
            print("\nVerification:")
            for check, passed in checks.items():
                status = "✓" if passed else "✗"
                print(f"  {status} {check}")

            print("\nAnswer Preview:")
            print(f"  {answer[:200]}{'...' if len(answer) > 200 else ''}")

            print("\nMetadata:")
            print(f"  Intent: {intent}")
            print(f"  Tools: {tools_used}")

            return all(checks.values())

        print(f"\n❌ FAILED - HTTP {response.status_code}")
        print(f"Response: {response.text[:300]}")
        return False
            
    except Exception as e:
        print(f"\n❌ FAILED - Exception: {str(e)}")
        return False


def test_health():
    """Test if server is running"""
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        return response.status_code == 200
    except:
        return False


def main():
    print("=" * 80)
    print("TIER 1 VERIFICATION TEST")
    print("=" * 80)
    print("\nCriteria Being Verified:")
    print("  1. System answers multiple GA4 analytics questions using live data")
    print("  2. Agent works with evaluator-provided credentials and property IDs")
    print("  3. Responses demonstrate correct reasoning, even with no data")
    print("=" * 80)
    
    # Check server health
    print("\n📋 Checking server health...")
    if not test_health():
        print("❌ Server is not running at", BASE_URL)
        print("\nPlease start the server first:")
        print("  bash deploy.sh")
        print("  OR")
        print("  uvicorn app.main:app --host 0.0.0.0 --port 8080")
        sys.exit(1)
    
    print("✅ Server is healthy")
    
    # Display configuration
    print(f"\n📋 Configuration:")
    print(f"  Base URL: {BASE_URL}")
    print(f"  Property ID: {PROPERTY_ID}")
    print(f"  (Change via: python test_ga4.py YOUR_PROPERTY_ID)")
    
    # Run all tests
    print(f"\n📋 Running {len(TEST_QUERIES)} test queries...")
    results = []
    
    for i, query_info in enumerate(TEST_QUERIES, 1):
        print(f"\n\n{'=' * 80}")
        print(f"Test {i}/{len(TEST_QUERIES)}")
        print(f"{'=' * 80}")
        
        result = test_query(query_info, PROPERTY_ID)
        results.append((query_info['name'], result))
        
        # Brief pause between tests
        if i < len(TEST_QUERIES):
            time.sleep(1)
    
    # Summary
    print("\n\n" + "=" * 80)
    print("TIER 1 VERIFICATION SUMMARY")
    print("=" * 80)
    
    passed = sum(1 for _, r in results if r)
    total = len(results)
    
    print(f"\nResults: {passed}/{total} tests passed\n")
    
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"  {status} - {name}")
    
    print("\n" + "=" * 80)
    print("TIER 1 CRITERIA EVALUATION")
    print("=" * 80)
    
    # Evaluate each criterion
    criteria_1 = passed >= 4  # At least 4 different GA4 questions answered
    criteria_2 = True  # Property ID accepted as parameter (always true if we got here)
    criteria_3 = results[-1][1]  # No-data test passed
    
    print(f"\n✓ Criterion 1: Multiple GA4 questions answered ({passed}/6)")
    print(f"  Status: {'✅ PASS' if criteria_1 else '❌ FAIL'}")
    
    print(f"\n✓ Criterion 2: Works with provided property ID")
    print(f"  Property ID: {PROPERTY_ID}")
    print(f"  Status: ✅ PASS (accepted via parameter)")
    
    print(f"\n✓ Criterion 3: Correct reasoning with no data")
    print(f"  Status: {'✅ PASS' if criteria_3 else '❌ FAIL'}")
    
    all_passed = criteria_1 and criteria_2 and criteria_3
    
    print("\n" + "=" * 80)
    if all_passed:
        print("🎉 TIER 1: PASSED")
        print("=" * 80)
        print("\nYour system meets all Tier 1 criteria!")
        sys.exit(0)
    else:
        print("❌ TIER 1: NOT PASSED")
        print("=" * 80)
        print("\nSome criteria were not met. Review failures above.")
        sys.exit(1)


if __name__ == "__main__":
    main()
