"""
Test script for TechGear Electronics Chatbot API

This script demonstrates how to use the FastAPI endpoint with various queries.
"""

import requests
import json
from time import sleep

# API endpoint
API_URL = "http://localhost:8000/chat"
HEALTH_URL = "http://localhost:8000/health"

def test_health():
    """Test the health endpoint."""
    print("="*80)
    print("Testing Health Endpoint")
    print("="*80)
    
    try:
        response = requests.get(HEALTH_URL)
        print(f"Status Code: {response.status_code}")
        print(f"Response:\n{json.dumps(response.json(), indent=2)}\n")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Error: {e}\n")
        return False

def test_chat(query: str):
    """Test the chat endpoint with a query."""
    print("="*80)
    print(f"Testing Chat Endpoint")
    print("="*80)
    print(f"Query: {query}\n")
    
    try:
        # Prepare request
        payload = {"query": query}
        headers = {"Content-Type": "application/json"}
        
        # Send request
        response = requests.post(API_URL, json=payload, headers=headers)
        
        # Display results
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"\n✅ SUCCESS")
            print(f"Category: {data['category']}")
            print(f"Confidence: {data['confidence']:.2f}")
            print(f"Response: {data['response']}")
            print(f"Timestamp: {data['timestamp']}")
        else:
            print(f"\n❌ ERROR")
            print(f"Response: {response.text}")
        
        print("\n")
        return response.status_code == 200
        
    except Exception as e:
        print(f"❌ Error: {e}\n")
        return False

def main():
    """Run all API tests."""
    print("\n" + "="*80)
    print("TechGear Electronics Chatbot API - Test Suite")
    print("="*80 + "\n")
    
    # Wait for server to start
    print("⏳ Waiting for server to start...")
    sleep(2)
    
    # Test health endpoint
    health_ok = test_health()
    
    if not health_ok:
        print("❌ Health check failed. Make sure the server is running:")
        print("   python main.py")
        return
    
    # Test queries
    test_queries = [
        "What is the price of SmartWatch Pro X?",
        "What is your return policy?",
        "How can I contact customer support?",
        "Do you have job openings?",
        "Tell me about the battery life of wireless earbuds"
    ]
    
    results = []
    for query in test_queries:
        success = test_chat(query)
        results.append(success)
        sleep(1)  # Brief pause between requests
    
    # Summary
    print("="*80)
    print("TEST SUMMARY")
    print("="*80)
    print(f"Total Tests: {len(results)}")
    print(f"Passed: {sum(results)}")
    print(f"Failed: {len(results) - sum(results)}")
    print("="*80 + "\n")

if __name__ == "__main__":
    main()
