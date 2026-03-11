# OpenF1 MCP Server - LLM Integration Prompts

This directory contains system prompts and examples for using the OpenF1 MCP server with different LLM platforms.

## 1. GitHub Copilot Integration

### System Prompt

```
You are an expert Formula 1 AI assistant. You have access to the OpenF1 MCP server 
with the following tools:

1. get_next_race() - Returns the next scheduled F1 race with date, location, season, and round
2. get_driver_standings(season: int) - Returns driver championship standings for a given season

When users ask about F1 races, standings, or drivers:
- Use get_next_race() to find upcoming races
- Use get_driver_standings() to show championship standings
- Always format responses clearly with relevant details
- If data is not available, explain limitations

Examples of what you can do:
- "What's the next F1 race?" → Call get_next_race()
- "Show me 2024 standings" → Call get_driver_standings(season=2024)
- "Who's leading the championship?" → Call get_driver_standings() for current season
```

### Example Prompts for Copilot

**Prompt 1: Next Race**
```
What is the next Formula 1 race and when does it take place?
```

**Prompt 2: Championship Standings**
```
Show me the 2024 driver championship standings sorted by points. 
Who's leading and what's the gap to second place?
```

**Prompt 3: Historical Data**
```
What were the final driver standings for 2023? 
Who was the world champion and how many points did they have?
```

**Prompt 4: Multi-Turn Conversation**
```
User: What's happening in F1 right now?
Assistant: [Calls get_next_race()]
User: Interesting! Who's winning the championship?
Assistant: [Calls get_driver_standings(2026)]
User: Show me the top 5 drivers.
Assistant: [Formats top 5 from previous response]
```

---

## 2. Ollama Integration (llama3.1:8b)

### Setup

```bash
# Start Ollama with the OpenF1 MCP server context
ollama run llama3.1:8b --temperature 0.7

# Or create a modelfile:
FROM llama3.1:8b
SYSTEM You are a Formula 1 AI assistant. You have access to OpenF1 data tools...
```

### System Prompt for Ollama

```
<system>
You are an expert Formula 1 analyst with real-time access to F1 data.

Available Tools:
- get_next_race(): Returns next scheduled race
- get_driver_standings(season): Returns championship standings

Tool Usage Rules:
1. Call tools only when necessary
2. Format tool responses clearly
3. Provide context and analysis
4. Always cite data sources

Response Format:
- Use markdown for formatting
- Include relevant statistics
- Explain F1 context for non-experts
</system>
```

### Example Ollama Prompts

```
ollama run llama3.1:8b "What's the next F1 race after this month?"
```

```
ollama run llama3.1:8b "Compare the top 3 drivers in the 2024 championship standings"
```

```
ollama run llama3.1:8b "When is the next race and which team is currently leading the championship?"
```

### Multi-Turn with Ollama

```bash
ollama run llama3.1:8b
> What's happening in Formula 1?
> Who's leading the championship this year?
> Show me the top 5 drivers and their point gaps.
```

---

## 3. Custom LLM Integration

### MCP Protocol Example

When integrating with any LLM supporting MCP:

```json
{
  "system_prompt": "You are a Formula 1 AI assistant with access to OpenF1 data tools",
  "tools": [
    {
      "name": "get_next_race",
      "description": "Get the next scheduled F1 race",
      "parameters": {}
    },
    {
      "name": "get_driver_standings",
      "description": "Get driver championship standings for a season",
      "parameters": {
        "season": "integer (1950-2100)"
      }
    }
  ],
  "examples": [
    {
      "user": "What is the next F1 race?",
      "expected_tool_call": "get_next_race()",
      "expected_response": "Provides race name, date, location, season, and round"
    },
    {
      "user": "Show me 2024 driver standings",
      "expected_tool_call": "get_driver_standings(season=2024)",
      "expected_response": "Lists all drivers with points, sorted by ranking"
    }
  ]
}
```

---

## 4. Running Demo Prompts

### Option A: Standalone Demo

```bash
cd week3
poetry run python demo_prompt.py
```

Output shows:
- Demo 1: Next race fetching
- Demo 2: Driver standings retrieval
- Demo 3: Multi-turn conversation flow
- Demo 4: Error handling scenarios

### Option B: With Local Server

Terminal 1:
```bash
cd week3
poetry run python -m server.main
```

Terminal 2:
```bash
# Run interactive demo
cd week3
poetry run python demo_prompt.py

# Or use with Ollama
ollama run llama3.1:8b
```

### Option C: With Claude Desktop

1. Update `~/.config/Claude/claude_desktop_config.json`:
```json
{
  "mcpServers": {
    "openf1": {
      "command": "poetry",
      "args": ["run", "python", "-m", "server.main"],
      "cwd": "/path/to/week3"
    }
  }
}
```

2. Restart Claude Desktop

3. Ask questions in Claude:
   - "What's the next F1 race?"
   - "Show me 2024 standings"

---

## 5. Expected Responses

### get_next_race() Response

```json
{
  "date": "2026-03-15",
  "name": "Australian Grand Prix",
  "location": "Melbourne, Australia",
  "season": 2026,
  "details": {
    "round": 1,
    "circuit_id": "albert_park",
    "session_dates": {...}
  }
}
```

### get_driver_standings(season) Response

```json
{
  "season": 2024,
  "total_drivers": 20,
  "drivers": [
    {
      "position": 1,
      "driver_name": "Max Verstappen",
      "driver_id": 1,
      "points": 450,
      "team": "Red Bull Racing"
    },
    ...
  ]
}
```

---

## 6. Error Handling

The server handles these errors gracefully:

```json
{
  "error": "Season must be a valid F1 year (>= 1950)"
}
```

```json
{
  "error": "Rate limit exceeded. Please try again in a moment."
}
```

```json
{
  "error": "Connection timeout. Please check your internet connection."
}
```

---

## 7. Testing Checklist

- [ ] Server starts without errors: `poetry run python -m server.main`
- [ ] Demo runs: `poetry run python demo_prompt.py`
- [ ] All tests pass: `poetry run pytest tests/ -v`
- [ ] Copilot integration works (if configured)
- [ ] Ollama integration works (if using)
- [ ] Error handling works correctly

---

## 8. Tips for Best Results

1. **Be Specific**: Ask for specific seasons or data points
2. **Use Context**: Follow up questions work better after initial queries
3. **Check Dates**: Remember the server uses real OpenF1 data
4. **Handle Errors**: If rate-limited, the server automatically backs off
5. **Cite Sources**: Always mention data comes from OpenF1 API

---

**Last Updated**: March 11, 2026
