"""
Example Usage of WinAutoKit API

This script demonstrates how to use the WinAutoKit API to automate Windows applications.
Make sure the FastAPI server is running before executing this script.

Run the server with:
    uvicorn api.main:app --reload
"""

import requests
import json
import time

BASE_URL = "http://localhost:8000"


def test_health():
    """Test if the API is online."""
    print("\n" + "=" * 60)
    print("Testing API Health")
    print("=" * 60)
    
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
    except requests.exceptions.ConnectionError:
        print("❌ Error: Could not connect to API. Is the server running?")
        print("   Run: uvicorn api.main:app --reload")


def test_calculator():
    """Test the Calculator Bot."""
    print("\n" + "=" * 60)
    print("Testing Calculator Bot")
    print("=" * 60)
    
    expressions = [
        "15 + 27",
        "100 * 3",
        "50 - 20",
        "144 / 12"
    ]
    
    for expr in expressions:
        print(f"\nCalculating: {expr}")
        payload = {"expression": expr}
        
        response = requests.post(f"{BASE_URL}/run/calculator", json=payload)
        data = response.json()
        
        print(f"  Status: {data['status']}")
        if data['status'] == 'success':
            print(f"  Result: {data['result']}")
        else:
            print(f"  Error: {data['result']}")


def test_notepad():
    """Test the Notepad Bot."""
    print("\n" + "=" * 60)
    print("Testing Notepad Bot")
    print("=" * 60)
    
    test_cases = [
        {
            "text": "Hello WinAutoKit!",
            "filepath": "C:\\temp\\winautokit_test.txt"
        },
        {
            "text": "This is an automated note created by WinAutoKit API.\nTime: " + str(time.strftime("%Y-%m-%d %H:%M:%S")),
            "filepath": "C:\\temp\\automated_note.txt"
        }
    ]
    
    for i, test in enumerate(test_cases, 1):
        print(f"\nTest {i}: Saving to {test['filepath']}")
        print(f"  Text: {test['text'][:50]}...")
        
        response = requests.post(f"{BASE_URL}/run/notepad", json=test)
        data = response.json()
        
        print(f"  Status: {data['status']}")
        if data['status'] == 'success':
            print(f"  ✓ File saved successfully")
        else:
            print(f"  Error: {data['result']}")


def view_logs():
    """View all automation logs."""
    print("\n" + "=" * 60)
    print("Viewing Automation Logs")
    print("=" * 60)
    
    response = requests.get(f"{BASE_URL}/logs?limit=5")
    data = response.json()
    
    print(f"\nTotal logs: {data['count']}")
    print(f"\nRecent 5 logs:")
    
    for log in data['logs']:
        status_emoji = "✓" if log['status'] == 'success' else "✗"
        print(f"\n  [{status_emoji}] {log['bot_name']} - {log['status']}")
        print(f"      Message: {log['message']}")
        print(f"      Time: {log['timestamp']}")


def view_stats():
    """View automation statistics."""
    print("\n" + "=" * 60)
    print("Automation Statistics")
    print("=" * 60)
    
    response = requests.get(f"{BASE_URL}/logs/stats/summary")
    data = response.json()
    stats = data['statistics']
    
    print(f"\nTotal Runs: {stats['total_runs']}")
    print(f"Successful: {stats['successful_runs']}")
    print(f"Failed: {stats['failed_runs']}")
    print(f"Success Rate: {(stats['successful_runs'] / max(stats['total_runs'], 1) * 100):.1f}%")
    print(f"Bots: {', '.join(stats['bots'])}")


def filter_logs_by_bot():
    """Filter logs by bot name."""
    print("\n" + "=" * 60)
    print("Filtering Logs by Bot")
    print("=" * 60)
    
    response = requests.get(f"{BASE_URL}/logs/calculator_bot?limit=3")
    data = response.json()
    
    print(f"\nCalculator Bot Logs (showing 3 most recent):")
    for log in data['logs']:
        status_emoji = "✓" if log['status'] == 'success' else "✗"
        print(f"  [{status_emoji}] {log['result']} - {log['timestamp']}")


def error_handling_demo():
    """Demonstrate error handling."""
    print("\n" + "=" * 60)
    print("Error Handling Demo")
    print("=" * 60)
    
    # Test empty expression
    print("\n1. Testing empty expression (should fail):")
    response = requests.post(
        f"{BASE_URL}/run/calculator",
        json={"expression": ""}
    )
    print(f"   Status Code: {response.status_code}")
    print(f"   Response: {response.json()['result']}")
    
    # Test empty text
    print("\n2. Testing empty text (should fail):")
    response = requests.post(
        f"{BASE_URL}/run/notepad",
        json={"text": "", "filepath": "test.txt"}
    )
    print(f"   Status Code: {response.status_code}")
    print(f"   Response: {response.json()['result']}")
    
    # Test invalid expression
    print("\n3. Testing invalid expression (should fail gracefully):")
    response = requests.post(
        f"{BASE_URL}/run/calculator",
        json={"expression": "invalid + bad"}
    )
    data = response.json()
    print(f"   Status: {data['status']}")
    print(f"   Result: {data['result']}")


def main():
    """Run all example tests."""
    print("\n")
    print("╔════════════════════════════════════════════════════════════╗")
    print("║         WinAutoKit API - Example Usage                    ║")
    print("╚════════════════════════════════════════════════════════════╝")
    
    # Test health first
    test_health()
    
    # Give user chance to start server if needed
    try:
        requests.get(f"{BASE_URL}/health")
    except:
        print("\n⚠️  Server is not running. Please start it first:")
        print("   uvicorn api.main:app --reload")
        return
    
    # Run tests
    test_calculator()
    test_notepad()
    error_handling_demo()
    view_logs()
    filter_logs_by_bot()
    view_stats()
    
    print("\n" + "=" * 60)
    print("✓ All examples completed!")
    print("=" * 60)
    print("\nFor more information, visit: http://localhost:8000/docs")
    print()


if __name__ == "__main__":
    main()
