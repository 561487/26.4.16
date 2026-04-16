#!/usr/bin/env python3
"""Simple test script to verify the agent platform works."""

import asyncio
import sys
sys.path.insert(0, '.')


async def test_agents():
    """Test basic agent functionality."""
    print("Testing Multi-Agent Platform...\n")

    # Test 1: Import agents
    print("[1/4] Testing agent imports...")
    from agents import ResearcherAgent, WriterAgent
    from tools import SearchTool, ToolRegistry
    print("✓ Agents imported successfully\n")

    # Test 2: Create agents
    print("[2/4] Creating agents...")
    researcher = ResearcherAgent.create()
    writer = WriterAgent.create()
    print(f"✓ Created {researcher.name} and {writer.name}\n")

    # Test 3: Test researcher with tool
    print("[3/4] Testing Researcher Agent...")
    from core.types import Message, MessageType

    search_tool = SearchTool()
    researcher.register_tool("search_web", search_tool.execute)

    test_message = Message(
        role=MessageType.USER,
        content="What is FastAPI?",
    )

    response = await researcher.process_message(test_message, [])
    print(f"✓ Researcher responded ({len(response.content)} chars)\n")

    # Test 4: Full pipeline
    print("[4/4] Testing full Researcher -> Writer pipeline...")
    final_response = await writer.process_message(response, [test_message, response])
    print(f"✓ Writer synthesized response ({len(final_response.content)} chars)\n")

    print("=" * 50)
    print("All tests passed! ✓")
    print("\nTo run the server:")
    print("  pip install -e .")
    print("  uvicorn main:app --reload")


if __name__ == "__main__":
    asyncio.run(test_agents())
