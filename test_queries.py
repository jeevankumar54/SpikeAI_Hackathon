"""
Test queries for Phase 9 - Testing
Tests GA4, SEO, and cross-agent queries
"""

import asyncio
import httpx

BASE_URL = "http://localhost:8080"
PROPERTY_ID = "properties/123456789"  # Replace with actual property ID


async def test_query(query: str, property_id: str = None):
    """Send test query to API"""
    async with httpx.AsyncClient(timeout=60.0) as client:
        payload = {"query": query}
        if property_id:
            payload["propertyId"] = property_id
        
        print(f"\n{'='*80}")
        print(f"Query: {query}")
        print(f"Property ID: {property_id or 'None'}")
        print(f"{'='*80}")
        
        try:
            response = await client.post(f"{BASE_URL}/query", json=payload)
            print(f"Status: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                print(f"Answer: {result.get('answer', 'No answer')[:200]}...")
                print(f"Metadata: {result.get('metadata', {})}")
            else:
                print(f"Error: {response.text}")
        
        except Exception as e:
            print(f"Request failed: {e}")


async def test_ga4_queries():
    """Test 5 GA4 analytics queries"""
    print("\n" + "="*80)
    print("TESTING GA4 QUERIES (5)")
    print("="*80)
    
    ga4_queries = [
        # 1. Basic traffic query
        "Show me total sessions and users for the last 7 days",
        
        # 2. Geographic breakdown
        "What are the top 5 countries by sessions in the last 30 days?",
        
        # 3. Page performance
        "Show me page views by page path for the last 14 days",
        
        # 4. Device breakdown
        "How many sessions came from mobile vs desktop in the last 7 days?",
        
        # 5. Time series
        "Show me daily sessions and bounce rate for the last 30 days"
    ]
    
    for i, query in enumerate(ga4_queries, 1):
        print(f"\n--- GA4 Query {i}/5 ---")
        await test_query(query, PROPERTY_ID)
        await asyncio.sleep(1)


async def test_seo_queries():
    """Test 5 SEO queries"""
    print("\n" + "="*80)
    print("TESTING SEO QUERIES (5)")
    print("="*80)
    
    seo_queries = [
        # 1. Basic metadata query
        "Show me all URLs with their title tags",
        
        # 2. Missing metadata
        "Which pages are missing meta descriptions?",
        
        # 3. Title length check
        "Show me pages with title tags longer than 60 characters",
        
        # 4. Status filter
        "List all pages with 404 status",
        
        # 5. Keyword presence
        "Show me pages that have 'analytics' in their title"
    ]
    
    for i, query in enumerate(seo_queries, 1):
        print(f"\n--- SEO Query {i}/5 ---")
        await test_query(query)
        await asyncio.sleep(1)


async def test_cross_agent_queries():
    """Test 5 cross-agent queries"""
    print("\n" + "="*80)
    print("TESTING CROSS-AGENT QUERIES (5)")
    print("="*80)
    
    cross_queries = [
        # 1. Top pages with metadata
        "Show me the top 10 pages by views and their title tags",
        
        # 2. Traffic + SEO analysis
        "Which pages have high traffic but missing meta descriptions?",
        
        # 3. Landing pages with metadata
        "Show me top landing pages and their SEO metadata",
        
        # 4. Device traffic + SEO
        "Which pages get the most mobile traffic and what are their titles?",
        
        # 5. Performance + metadata quality
        "Show me pages with high bounce rate and check if they have proper titles"
    ]
    
    for i, query in enumerate(cross_queries, 1):
        print(f"\n--- Cross-Agent Query {i}/5 ---")
        await test_query(query, PROPERTY_ID)
        await asyncio.sleep(1)


async def test_edge_cases():
    """Test edge cases"""
    print("\n" + "="*80)
    print("TESTING EDGE CASES")
    print("="*80)
    
    edge_cases = [
        # Empty property ID
        ("Show me sessions for last 7 days", None),
        
        # Invalid metric
        ("Show me invalidMetric for last 7 days", PROPERTY_ID),
        
        # Invalid date range
        ("Show me sessions for last 999 days", PROPERTY_ID),
        
        # Too many metrics
        ("Show me sessions, users, bounceRate, conversions, totalRevenue, "
         "activeUsers, newUsers, screenPageViews, eventCount, transactions, "
         "averageSessionDuration for last 7 days", PROPERTY_ID),
        
        # Missing data scenario
        ("Show me data for a page that doesn't exist: /nonexistent-page", PROPERTY_ID)
    ]
    
    for i, (query, prop_id) in enumerate(edge_cases, 1):
        print(f"\n--- Edge Case {i}/5 ---")
        await test_query(query, prop_id)
        await asyncio.sleep(1)


async def test_health():
    """Test health endpoint"""
    print("\n" + "="*80)
    print("TESTING HEALTH ENDPOINT")
    print("="*80)
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(f"{BASE_URL}/health")
            print(f"Status: {response.status_code}")
            print(f"Response: {response.json()}")
        except Exception as e:
            print(f"Health check failed: {e}")


async def main():
    """Run all tests"""
    print("\n" + "#"*80)
    print("# SPIKE AI HACKATHON - PHASE 9 TESTING")
    print("#"*80)
    
    # Test health first
    await test_health()
    
    # Test GA4 queries
    await test_ga4_queries()
    
    # Test SEO queries
    await test_seo_queries()
    
    # Test cross-agent queries
    await test_cross_agent_queries()
    
    # Test edge cases
    await test_edge_cases()
    
    print("\n" + "#"*80)
    print("# TESTING COMPLETE")
    print("#"*80)


if __name__ == "__main__":
    asyncio.run(main())
