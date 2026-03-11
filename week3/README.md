# OpenF1 MCP Server

A Model Context Protocol (MCP) server that wraps the **OpenF1 REST API** to expose Formula 1 data and statistics as MCP tools. This server runs locally using STDIO transport and integrates seamlessly with Claude Desktop or other MCP clients.

## Features

- **Two Core Tools:**
  - `get_next_race` – Fetch the next scheduled Formula 1 race with date, location, and metadata.
  - `get_driver_standings` – Retrieve driver championship standings for any F1 season (1950 onwards).

- **Robust Error Handling:**
  - Graceful handling of HTTP failures (5xx, 4xx), timeouts, and rate limits.
  - Clear error messages returned to the client.
  - Automatic backoff on rate-limit (429) responses.

- **Professional Logging:**
  - All logs sent to stderr (no stdout pollution for STDIO transport).
  - Structured logging with timestamps and severity levels.

- **Type Safety:**
  - Pydantic models for all request/response schemas.
  - Input validation for season parameters (1950–2100).

---

## Prerequisites

- **Python 3.11+** (tested with Python 3.11 and 3.13)
- **Poetry** for dependency management
- **Internet access** (to reach OpenF1 API)

---

## Setup

### 1. Install Dependencies

Navigate to the `week3/` directory and install the project with Poetry:

```bash
cd week3
poetry install
```

This installs:
- `mcp` – Model Context Protocol SDK
- `httpx` – Async HTTP client
- `pydantic` – Data validation
- `pytest`, `responses` – Testing tools

### 2. Configure Environment (Optional)

No environment variables are required for basic operation. The server uses the public OpenF1 API without authentication.

### 3. Run the Server Locally

Start the STDIO MCP server:

```bash
poetry run openf1-mcp
```

Or use the direct Python invocation:

```bash
poetry run python -m server.main
```

The server will log startup messages to stderr and await MCP requests on stdin.

---

## Integration with Claude Desktop

To use this server with Claude Desktop, add it to your `claude_desktop_config.json`:

### macOS/Linux

Edit `~/.config/Claude/claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "openf1": {
      "command": "poetry",
      "args": [
        "run",
        "python",
        "-m",
        "server.main"
      ],
      "cwd": "/path/to/week3"
    }
  }
}
```

### Windows

Edit `%APPDATA%\Claude\claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "openf1": {
      "command": "poetry",
      "args": [
        "run",
        "python",
        "-m",
        "server.main"
      ],
      "cwd": "C:\\path\\to\\week3"
    }
  }
}
```

After updating the config, restart Claude Desktop. The OpenF1 tools will now be available.

---

## Tool Reference

### 1. `get_next_race`

**Description:**  
Fetch the next scheduled Formula 1 race with date, location, and additional metadata.

**Parameters:**  
None required.

**Example Input:**
```json
{
  "name": "get_next_race"
}
```

**Example Output:**
```json
{
  "date": "2024-03-15",
  "name": "Australian Grand Prix",
  "location": "Melbourne, Australia",
  "season": 2024,
  "details": {
    "round": 1,
    "circuit_id": "albert_park",
    "session_dates": {...}
  }
}
```

**Error Example:**
```json
{
  "error": "Rate limit exceeded. Please try again in a moment."
}
```

---

### 2. `get_driver_standings`

**Description:**  
Retrieve the driver championship standings for a specific F1 season. Results are sorted by points (descending).

**Parameters:**
- `season` (integer, required) – F1 season year (e.g., 2024). Valid range: 1950–2100.

**Example Input:**
```json
{
  "name": "get_driver_standings",
  "arguments": {
    "season": 2024
  }
}
```

**Example Output:**
```json
{
  "season": 2024,
  "total_drivers": 20,
  "drivers": [
    {
      "position": 1,
      "driver_name": "Max Verstappen",
      "driver_id": 1,
      "points": 100,
      "team": "Red Bull Racing"
    },
    {
      "position": 2,
      "driver_name": "Lewis Hamilton",
      "driver_id": 2,
      "points": 85,
      "team": "Mercedes"
    }
  ]
}
```

**Error Example (Invalid Season):**
```json
{
  "error": "Season must be a valid F1 year (>= 1950)"
}
```

---

## Example Invocation Flows

### Via Claude Desktop

1. **Open Claude Desktop** and select the OpenF1 tools from the available tools list.
2. **Example prompt:**
   ```
   "What is the next Formula 1 race and when does it take place?"
   ```
   Claude will call `get_next_race` automatically.

3. **Another example:**
   ```
   "Show me the 2024 driver standings sorted by points."
   ```
   Claude will call `get_driver_standings` with `season: 2024`.

### Via CLI / Custom Client

Use the `modelcontextprotocol` CLI inspector:

```bash
mcp run poetry run python -m server.main
```

Then send MCP requests directly:

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "tools/call",
  "params": {
    "name": "get_next_race",
    "arguments": {}
  }
}
```

---

## Testing

The project includes a comprehensive test suite covering:
- **Unit tests** (`test_http_client.py`) – OpenF1 HTTP client with mocked API responses
- **Integration tests** (`test_tools.py`) – Tool functions with various scenarios
- **E2E tests** (`test_stdio_server.py`) – STDIO server startup and tool listing

### Run All Tests

```bash
poetry run pytest week3/tests -v
```

### Run Specific Test File

```bash
poetry run pytest week3/tests/test_http_client.py -v
```

### Run Tests with Coverage

```bash
poetry run pytest week3/tests --cov=server --cov-report=html
```

---

## Architecture

### Directory Structure

```
week3/
├── server/
│   ├── __init__.py              # Package marker
│   ├── main.py                  # MCP server, tool definitions, and handlers
│   └── openf1_client.py         # OpenF1 API HTTP client with error handling
├── tests/
│   ├── __init__.py
│   ├── test_http_client.py      # Unit tests for OpenF1 client
│   ├── test_tools.py            # Integration tests for tool logic
│   └── test_stdio_server.py     # E2E tests for STDIO transport
├── pyproject.toml               # Poetry project configuration
└── README.md                    # This file
```

### Error Handling Strategy

1. **HTTP-level errors** (timeouts, connection failures) are caught and translated to `OpenF1*Error` exceptions.
2. **API errors** (4xx, 5xx status codes) are wrapped in `OpenF1APIError` or `OpenF1RateLimitError`.
3. **Tool-level handlers** catch all exceptions and return a structured error object instead of crashing.
4. **Rate limiting** (429) triggers a 2-second backoff and returns a user-friendly message.

### Logging

- All logs are emitted to **stderr** to avoid polluting STDIO transport.
- Log format: `TIMESTAMP - Logger - LEVEL - Message`
- Levels: DEBUG, INFO, WARNING, ERROR, EXCEPTION

---

## Troubleshooting

### Tools Not Appearing in Claude Desktop

1. **Verify the config path:**
   - macOS/Linux: `~/.config/Claude/claude_desktop_config.json`
   - Windows: `%APPDATA%\Claude\claude_desktop_config.json`

2. **Check the server path** in the config matches your actual `week3/` directory.

3. **Restart Claude Desktop** after editing the config.

4. **View logs:**
   ```bash
   # Manually start the server to see stderr logs
   poetry run python -m server.main 2>&1 | head -20
   ```

### API Rate Limiting

If you see `"error": "Rate limit exceeded..."`:
- The OpenF1 API has rate limits. The client automatically backs off for 2 seconds.
- Retry your request after the error message is displayed.

### Timeout Errors

If requests consistently timeout:
- Check your internet connection.
- Verify the OpenF1 API is reachable: `curl https://api.openf1.org/v1/races`

---

## Future Enhancements

- **Additional tools:**
  - `get_race_results` – Fetch results from past races.
  - `get_team_standings` – Constructor championship standings.
  - `get_circuit_info` – Details about a specific circuit.

- **HTTP transport mode** (extra credit) – Deploy as a remote HTTP server callable by agents.

- **Caching** – Add in-memory or Redis caching for frequently accessed data.

- **Authentication** (extra credit) – Support API-key-based authentication if OpenF1 adds restrictions.

---

## License

This project is created as part of CS146S: The Modern Software Developer course.

---

## References

- **OpenF1 API:** https://api.openf1.org/v1
- **MCP Specification:** https://modelcontextprotocol.io/
- **MCP Server Quickstart:** https://modelcontextprotocol.io/quickstart/server
- **Claude Desktop Config:** https://claude.ai/docs/overview

---

**Last Updated:** March 11, 2026
