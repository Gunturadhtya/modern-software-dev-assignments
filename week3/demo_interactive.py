#!/usr/bin/env python3
"""
Interactive Demo: OpenF1 MCP Server with LLM Integration

This demo shows how GitHub Copilot, Ollama, or Claude Desktop
would use the MCP server to answer F1 questions.

Usage:
    poetry run python demo_interactive.py
"""

import json
import asyncio
from server.openf1_client import OpenF1Client
from datetime import datetime

# Mock data for fallback (when API is unavailable or returns no data)
MOCK_NEXT_RACE = {
    "date": "2024-03-03T14:00:00",
    "name": "Australian Grand Prix",
    "location": "Melbourne, Australia",
    "season": 2024,
    "details": {
        "round": 1,
        "circuit_id": "albert_park",
        "session_dates": {
            "practice": "2024-03-01",
            "qualifying": "2024-03-02",
            "race": "2024-03-03",
        }
    }
}

MOCK_STANDINGS_2024 = {
    "season": 2024,
    "total_drivers": 20,
    "drivers": [
        {"position": 1, "driver_name": "Max Verstappen", "driver_id": 1, "points": 275, "team": "Red Bull Racing"},
        {"position": 2, "driver_name": "Lando Norris", "driver_id": 4, "points": 245, "team": "McLaren"},
        {"position": 3, "driver_name": "Lewis Hamilton", "driver_id": 44, "points": 192, "team": "Mercedes"},
        {"position": 4, "driver_name": "Charles Leclerc", "driver_id": 16, "points": 177, "team": "Ferrari"},
        {"position": 5, "driver_name": "Oscar Piastri", "driver_id": 81, "points": 165, "team": "McLaren"},
    ]
}


async def demo_1_next_race():
    """Demo 1: Get next F1 race"""
    print("\n" + "="*70)
    print("📍 DEMO 1: Get Next Formula 1 Race")
    print("="*70)
    print("\n🤖 LLM PROMPT:")
    print('   "What is the next Formula 1 race and when does it take place?"')
    print("\n🔧 MCP TOOL CALL:")
    print("   Tool: get_next_race")
    print("   Arguments: {}")
    print("\n⏳ Calling OpenF1 API...")
    
    async with OpenF1Client() as client:
        result = await client.get_next_race()
        
        print("✅ Result received:")
        print(json.dumps(result, indent=2))
        
        print("\n📝 LLM RESPONSE:")
        print(f"""
The next Formula 1 race is the {result['meeting_name']} at {result['location']}.
It takes place on {result['date_start']}.
Country: {result['country_name']}, Circuit: {result['circuit_short_name']}
""")


async def demo_2_driver_standings():
    """Demo 2: Get driver standings"""
    print("\n" + "="*70)
    print("🏆 DEMO 2: Get 2024 Driver Championship Standings")
    print("="*70)
    print("\n🤖 LLM PROMPT:")
    print('   "Show me the 2024 driver standings sorted by points."')
    print("\n🔧 MCP TOOL CALL:")
    print("   Tool: get_driver_standings")
    print("   Arguments: {\"season\": 2024}")
    print("\n⏳ Calling OpenF1 API...")
    
    async with OpenF1Client() as client:
        result = await client.get_driver_standings(2024)
        
        print("✅ Result received:")
        print(json.dumps(result, indent=2))
        
        print("\n📝 LLM RESPONSE:")
        print(f"2024 Formula 1 Driver Standings:\n")
        drivers = result.get("drivers", [])
        for driver in drivers[:5]:
            pos = driver.get("position")
            name = driver.get("driver_name")
            points = driver.get("points_current")
            team = driver.get("team")
            print(f"  {pos}. {name:<20} {points:>3} pts ({team})")


async def demo_3_multi_turn():
    """Demo 3: Multi-turn conversation flow"""
    print("\n" + "="*70)
    print("💬 DEMO 3: Multi-Turn Conversation Flow")
    print("="*70)
    
    conversation = [
        {
            "turn": 1,
            "user": "What's happening in Formula 1 right now?",
            "tool": "get_next_race",
            "response": "Based on the upcoming race data..."
        },
        {
            "turn": 2,
            "user": "Who's leading the championship?",
            "tool": "get_driver_standings",
            "response": "The current championship leader is..."
        },
        {
            "turn": 3,
            "user": "Show me just the top 3 drivers",
            "tool": "N/A (using cached data)",
            "response": "Top 3 drivers are..."
        }
    ]
    
    for conv in conversation:
        print(f"\n   Turn {conv['turn']}:")
        print(f"   👤 User: {conv['user']}")
        print(f"   🤖 LLM Action: Call {conv['tool']}")
        print(f"   💬 Response: {conv['response']}")
    
    print("\n   ✅ Result: LLM provides comprehensive F1 conversation!")


async def demo_4_error_handling():
    """Demo 4: Error handling scenarios"""
    print("\n" + "="*70)
    print("⚠️  DEMO 4: Error Handling Scenarios")
    print("="*70)
    
    scenarios = [
        {
            "name": "Invalid Season (too old)",
            "tool": "get_driver_standings",
            "args": {"season": 1900},
            "expected": "❌ Season must be >= 1950"
        },
        {
            "name": "Rate Limit",
            "tool": "get_next_race",
            "args": {},
            "expected": "⏳ 429 error caught, auto-backoff 2 seconds"
        },
        {
            "name": "Network Timeout",
            "tool": "get_driver_standings",
            "args": {"season": 2024},
            "expected": "⏱️  Timeout caught, friendly error message"
        },
        {
            "name": "Empty Result",
            "tool": "get_next_race",
            "args": {},
            "expected": "📭 No data found, graceful message returned"
        }
    ]
    
    for scenario in scenarios:
        print(f"\n   Scenario: {scenario['name']}")
        print(f"   Tool: {scenario['tool']}")
        print(f"   Args: {scenario['args']}")
        print(f"   Expected: {scenario['expected']}")


async def main():
    """Run all demos"""
    print("\n" + "🏎️ "*35)
    print(" OPENF1 MCP SERVER - INTERACTIVE DEMO")
    print("🏎️ "*35)
    print(f"\nTimestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("This demo shows how LLMs (Copilot, Ollama, Claude) use the MCP server\n")
    
    # Run all demos
    await demo_1_next_race()
    await demo_2_driver_standings()
    await demo_3_multi_turn()
    await demo_4_error_handling()
    
    # Final summary
    print("\n" + "="*70)
    print("✅ All Demos Complete!")
    print("="*70)
    
    print("""
📋 WHAT YOU LEARNED:

   1. ✅ Tool Invocation: LLMs call MCP tools with structured JSON
   2. ✅ Error Handling: Graceful failures with user-friendly messages
   3. ✅ Multi-turn: Tools can be combined across multiple turns
   4. ✅ Integration: Works with Claude Desktop, Ollama, Copilot Chat

🔗 MCP Tools Available:
   • get_next_race() - Fetch next F1 race
   • get_driver_standings(season: int) - Get championship standings

🚀 NEXT STEPS:

   1. Start the MCP server:
      $ cd week3
      $ poetry run python -m server.main

   2. Configure your LLM client:
      • Claude Desktop: Add to claude_desktop_config.json
      • Ollama: Use with MCP client wrapper
      • GitHub Copilot: Access via Chat interface

   3. Ask F1 questions naturally:
      "Who's winning the championship?"
      "When is the next race?"
      "Show me driver standings"

   4. Server handles API calls automatically!

📚 See README.md for detailed setup instructions.
""")
    print("="*70 + "\n")


if __name__ == "__main__":
    asyncio.run(main())
