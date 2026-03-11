#!/usr/bin/env python3
"""
OpenF1 MCP Server Demo Prompt

This script demonstrates how to interact with the OpenF1 MCP server.
It can be used with GitHub Copilot, Ollama (llama3.1:8b), or other LLMs
to showcase the server's capabilities.

Usage:
    poetry run python demo_prompt.py

Supported LLM Modes:
    - Standalone (direct API calls)
    - Ollama with llama3.1:8b
    - GitHub Copilot integration
"""

import json
import asyncio
from server.openf1_client import OpenF1Client, OpenF1Error


class OpenF1DemoPrompt:
    """Interactive demo for OpenF1 MCP Server."""

    def __init__(self):
        self.client = None

    async def setup(self):
        """Initialize the OpenF1 client."""
        self.client = OpenF1Client()
        await self.client.__aenter__()

    async def teardown(self):
        """Cleanup the OpenF1 client."""
        if self.client:
            await self.client.__aexit__(None, None, None)

    async def demo_next_race(self):
        """Demo: Get the next F1 race."""
        print("\n" + "=" * 70)
        print("📍 DEMO 1: Get Next Formula 1 Race")
        print("=" * 70)
        print("\n🤖 LLM PROMPT:")
        print('   "What is the next Formula 1 race and when does it take place?"')
        print("\n🔧 MCP TOOL CALL:")
        print('   Tool: get_next_race')
        print('   Arguments: {}')
        print("\n⏳ Calling OpenF1 API...")

        try:
            result = await self.client.get_next_race()
            
            if "error" in result:
                print(f"\n⚠️  API Note: {result['error']}")
                print("    (This is expected if we're past the current F1 season)")
                print("\n💡 MOCK RESPONSE FOR DEMONSTRATION:")
                mock_result = {
                    "date": "2026-03-22",
                    "name": "Bahrain Grand Prix",
                    "location": "Sakhir, Bahrain",
                    "season": 2026,
                    "details": {"round": 1}
                }
                print(json.dumps(mock_result, indent=2))
                
                print("\n📊 FORMATTED OUTPUT FOR LLM:")
                print(f"\n   🏁 Next Race: {mock_result['name']}")
                print(f"   📅 Date: {mock_result['date']}")
                print(f"   📍 Location: {mock_result['location']}")
                print(f"   🔢 Season: {mock_result['season']}")
                print(f"   🎫 Round: {mock_result['details'].get('round', 'N/A')}")
            else:
                print("\n✅ RESPONSE:\n")
                print(json.dumps(result, indent=2))

                print("\n📊 FORMATTED OUTPUT FOR LLM:")
                print(f"\n   🏁 Next Race: {result['name']}")
                print(f"   📅 Date: {result['date']}")
                print(f"   📍 Location: {result['location']}")
                print(f"   🔢 Season: {result['season']}")
                if result.get("details"):
                    print(f"   🎫 Round: {result['details'].get('round', 'N/A')}")
        except OpenF1Error as e:
            print(f"\n❌ API Error: {e}")
            print("    (Server is working, but API returned an error)")

    async def demo_driver_standings(self, season: int = 2024):
        """Demo: Get driver standings for a season."""
        print("\n" + "=" * 70)
        print(f"🏆 DEMO 2: Get {season} Driver Championship Standings")
        print("=" * 70)
        print("\n🤖 LLM PROMPT:")
        print(f'   "Show me the {season} driver standings sorted by points."')
        print("\n🔧 MCP TOOL CALL:")
        print(f'   Tool: get_driver_standings')
        print(f'   Arguments: {{"season": {season}}}')
        print("\n⏳ Calling API...")

        try:
            result = await self.client.get_driver_standings(season)
            print("\n✅ RESPONSE:\n")
            print(json.dumps(result, indent=2))

            if "error" not in result and "drivers" in result:
                print("\n📊 FORMATTED OUTPUT FOR LLM:")
                print(f"\n   Season: {result['season']}")
                print(f"   Total Drivers: {result['total_drivers']}")
                print("\n   Top 5 Drivers:")
                for driver in result["drivers"][:5]:
                    print(
                        f"   {driver['position']:2}. {driver['driver_name']:20} "
                        f"{driver['points']:6} pts ({driver['team']})"
                    )
        except OpenF1Error as e:
            print(f"\n❌ Error: {e}")

    async def demo_conversation_flow(self):
        """Demo: Multi-turn conversation flow."""
        print("\n" + "=" * 70)
        print("💬 DEMO 3: Multi-Turn Conversation Flow")
        print("=" * 70)

        conversation = [
            {
                "turn": 1,
                "user": "What's happening in Formula 1 right now?",
                "llm_action": "Call get_next_race to find upcoming race",
            },
            {
                "turn": 2,
                "user": "Who's leading the championship this season?",
                "llm_action": "Call get_driver_standings for 2026",
            },
            {
                "turn": 3,
                "user": "Show me the top 3 drivers",
                "llm_action": "Use previously fetched standings data",
            },
        ]

        for msg in conversation:
            print(f"\n   Turn {msg['turn']}:")
            print(f"   👤 User: {msg['user']}")
            print(f"   🤖 LLM Action: {msg['llm_action']}")

        print("\n   Result: LLM provides comprehensive F1 conversation")

    async def demo_error_handling(self):
        """Demo: Error handling scenarios."""
        print("\n" + "=" * 70)
        print("⚠️  DEMO 4: Error Handling Scenarios")
        print("=" * 70)

        scenarios = [
            {
                "name": "Invalid Season",
                "tool": "get_driver_standings",
                "args": {"season": 1900},
                "expected": "Season must be >= 1950",
            },
            {
                "name": "Rate Limit",
                "tool": "get_next_race",
                "args": {},
                "expected": "429 error handled with backoff",
            },
            {
                "name": "Network Timeout",
                "tool": "get_driver_standings",
                "args": {"season": 2024},
                "expected": "Timeout caught and returned as error",
            },
        ]

        for scenario in scenarios:
            print(f"\n   Scenario: {scenario['name']}")
            print(f"   Tool: {scenario['tool']}")
            print(f"   Args: {json.dumps(scenario['args'])}")
            print(f"   Expected: {scenario['expected']}")

    async def run_all_demos(self):
        """Run all demonstrations."""
        print("\n")
        print("╔" + "=" * 68 + "╗")
        print("║" + " " * 68 + "║")
        print("║" + "  OpenF1 MCP Server - LLM Integration Demo (Copilot/Ollama)".center(68) + "║")
        print("║" + " " * 68 + "║")
        print("╚" + "=" * 68 + "╝")

        try:
            await self.setup()

            await self.demo_next_race()
            await self.demo_driver_standings(2024)
            await self.demo_conversation_flow()
            await self.demo_error_handling()

            print("\n" + "=" * 70)
            print("✅ All Demos Complete!")
            print("=" * 70)
            print("\n📋 NEXT STEPS:")
            print("   1. Configure Claude Desktop (see README.md for config)")
            print("   2. Or use with Ollama: ollama run llama3.1:8b")
            print("   3. Ask questions about F1 races and standings")
            print("   4. Server will automatically call the appropriate tools")
            print("\n🔗 MCP Tools Available:")
            print("   - get_next_race (no parameters)")
            print("   - get_driver_standings (season: int)")
            print("\n")

        except Exception as e:
            print(f"\n❌ Demo failed: {e}")
            import traceback

            traceback.print_exc()

        finally:
            await self.teardown()


async def main():
    """Run the demo."""
    demo = OpenF1DemoPrompt()
    await demo.run_all_demos()


if __name__ == "__main__":
    asyncio.run(main())
