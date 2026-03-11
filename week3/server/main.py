"""MCP server for OpenF1 API integration."""

import asyncio
import json
import logging
import sys
from typing import Any, Dict, List

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent
from pydantic import BaseModel, Field

from server.openf1_client import (
    OpenF1Client,
    OpenF1APIError,
    OpenF1TimeoutError,
    OpenF1RateLimitError,
)

# Configure logging to stderr only (no stdout pollution for STDIO transport)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    stream=sys.stderr,
)
logger = logging.getLogger(__name__)

# Initialize MCP server
server = Server("openf1-mcp-server")


# ============================================================================
# Pydantic Models for Tool Parameters and Responses
# ============================================================================


class NextRaceRequest(BaseModel):
    """No parameters required for next race."""
    pass


class NextRaceResponse(BaseModel):
    """Response for next race tool."""
    date: str = Field(..., description="Race date in ISO format")
    name: str = Field(..., description="Race name")
    location: str = Field(..., description="Race location")
    season: int = Field(..., description="Season year")
    details: Dict[str, Any] = Field(default_factory=dict, description="Additional race details")


class DriverStandingsRequest(BaseModel):
    """Parameters for driver standings tool."""
    season: int = Field(..., description="F1 season year (e.g., 2024)", ge=1950, le=2100)


class DriverStandingsResponse(BaseModel):
    """Response for driver standings tool."""
    season: int = Field(..., description="Season year")
    drivers: List[Dict[str, Any]] = Field(..., description="List of driver standings")
    total_drivers: int = Field(..., description="Total number of drivers in standings")


# ============================================================================
# Tool Implementations (will be moved to main() for client access)
# ============================================================================


# ============================================================================
# Server Lifecycle
# ============================================================================


async def main() -> None:
    """Run the MCP server with STDIO transport."""
    logger.info("OpenF1 MCP server starting on STDIO transport...")
    
    async with OpenF1Client() as client:
        logger.info("OpenF1 HTTP client initialized...")
        
        # Define tool implementations with access to client
        async def get_next_race_impl() -> Dict[str, Any]:
            """Fetch the next scheduled Formula 1 race."""
            try:
                logger.info("Fetching next race...")
                race = await client.get_next_race()
                
                response = NextRaceResponse(
                    date=race.get("date", "Unknown"),
                    name=race.get("name", "Unknown"),
                    location=race.get("location", "Unknown"),
                    season=race.get("year", 0),
                    details={
                        k: v for k, v in race.items()
                        if k not in ["date", "name", "location", "year"]
                    },
                )
                return response.model_dump()
            
            except OpenF1TimeoutError as e:
                logger.error(f"Timeout fetching next race: {e}")
                return {"error": str(e)}
            except OpenF1RateLimitError as e:
                logger.error(f"Rate limit hit: {e}")
                return {"error": str(e)}
            except OpenF1APIError as e:
                logger.error(f"API error: {e}")
                return {"error": str(e)}
            except Exception as e:
                logger.exception(f"Unexpected error: {e}")
                return {"error": f"Unexpected error: {str(e)}"}

        async def get_driver_standings_impl(season: int) -> Dict[str, Any]:
            """Fetch driver championship standings for a given season."""
            try:
                logger.info(f"Fetching driver standings for season {season}...")
                standings = await client.get_driver_standings(season)
                
                if standings and "points" in standings[0]:
                    standings = sorted(standings, key=lambda x: x.get("points", 0), reverse=True)
                
                response = DriverStandingsResponse(
                    season=season,
                    drivers=standings,
                    total_drivers=len(standings),
                )
                return response.model_dump()
            
            except ValueError as e:
                logger.error(f"Invalid input: {e}")
                return {"error": str(e)}
            except OpenF1TimeoutError as e:
                logger.error(f"Timeout fetching standings: {e}")
                return {"error": str(e)}
            except OpenF1RateLimitError as e:
                logger.error(f"Rate limit hit: {e}")
                return {"error": str(e)}
            except OpenF1APIError as e:
                logger.error(f"API error: {e}")
                return {"error": str(e)}
            except Exception as e:
                logger.exception(f"Unexpected error: {e}")
                return {"error": f"Unexpected error: {str(e)}"}

        @server.list_tools()
        async def list_tools() -> List[Tool]:
            """List available MCP tools."""
            return [
                Tool(
                    name="get_next_race",
                    description="Fetch the next scheduled Formula 1 race with date, location, and other details.",
                    inputSchema={
                        "type": "object",
                        "properties": {},
                        "required": [],
                    },
                ),
                Tool(
                    name="get_driver_standings",
                    description="Fetch driver championship standings for a specific F1 season.",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "season": {
                                "type": "integer",
                                "description": "F1 season year (e.g., 2024)",
                                "minimum": 1950,
                                "maximum": 2100,
                            },
                        },
                        "required": ["season"],
                    },
                ),
            ]

        @server.call_tool()
        async def call_tool(name: str, arguments: Dict[str, Any]) -> List[TextContent]:
            """Handle tool calls from MCP clients."""
            logger.info(f"Tool called: {name} with arguments: {arguments}")
            
            try:
                if name == "get_next_race":
                    result = await get_next_race_impl()
                    return [TextContent(type="text", text=json.dumps(result, indent=2))]
                
                elif name == "get_driver_standings":
                    season = arguments.get("season")
                    if season is None:
                        return [TextContent(
                            type="text",
                            text=json.dumps({"error": "Missing required parameter: season"}, indent=2),
                        )]
                    result = await get_driver_standings_impl(season)
                    return [TextContent(type="text", text=json.dumps(result, indent=2))]
                
                else:
                    return [TextContent(
                        type="text",
                        text=json.dumps({"error": f"Unknown tool: {name}"}, indent=2),
                    )]
            
            except Exception as e:
                logger.exception(f"Error calling tool {name}: {e}")
                return [TextContent(
                    type="text",
                    text=json.dumps({"error": f"Tool execution failed: {str(e)}"}, indent=2),
                )]

        logger.info("Server ready and listening on STDIO...")
        
        # Use MCP's built-in stdio server transport
        async with stdio_server() as (read_stream, write_stream):
            await server.run(read_stream, write_stream, server.create_initialization_options())


if __name__ == "__main__":
    asyncio.run(main())
