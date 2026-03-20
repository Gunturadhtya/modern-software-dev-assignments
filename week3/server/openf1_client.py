"""HTTP client for OpenF1 API with error handling and rate-limit awareness."""

import asyncio
import httpx
import logging
from typing import Any, Dict, List, Optional
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

OPENF1_BASE_URL = "https://api.openf1.org/v1"
DEFAULT_TIMEOUT = 10.0
RATE_LIMIT_RETRY_AFTER = 2.0


class OpenF1Error(Exception):
    """Base exception for OpenF1 client errors."""
    pass


class OpenF1APIError(OpenF1Error):
    """Exception raised for API errors (4xx, 5xx)."""
    pass


class OpenF1RateLimitError(OpenF1Error):
    """Exception raised when rate limit is hit."""
    pass


class OpenF1TimeoutError(OpenF1Error):
    """Exception raised on timeout."""
    pass


class OpenF1Client:
    """Async HTTP client for OpenF1 API."""

    def __init__(self, base_url: str = OPENF1_BASE_URL, timeout: float = DEFAULT_TIMEOUT):
        self.base_url = base_url
        self.timeout = timeout
        self.client: Optional[httpx.AsyncClient] = None

    async def __aenter__(self):
        """Enter async context manager."""
        self.client = httpx.AsyncClient(base_url=self.base_url, timeout=self.timeout)
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Exit async context manager and cleanup."""
        if self.client:
            await self.client.aclose()
        return False

    async def close(self) -> None:
        """Close the HTTP client."""
        if self.client:
            await self.client.aclose()

    async def _request(
        self, method: str, endpoint: str, params: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any] | List[Dict[str, Any]]:
        """
        Make an HTTP request to the OpenF1 API with error handling and retry logic.

        Args:
            method: HTTP method (GET, POST, etc.)
            endpoint: API endpoint (e.g., '/races/next')
            params: Query parameters

        Returns:
            Parsed JSON response

        Raises:
            OpenF1TimeoutError: On request timeout
            OpenF1RateLimitError: When rate limited (429)
            OpenF1APIError: On other API errors
        """
        if not self.client:
            raise OpenF1Error("Client not initialized. Use 'async with' context manager.")
        
        try:
            response = await self.client.request(method, endpoint, params=params)
            
            if response.status_code == 429:
                logger.warning("Rate limit hit. Backing off...")
                await asyncio.sleep(RATE_LIMIT_RETRY_AFTER)
                raise OpenF1RateLimitError("Rate limit exceeded. Please try again in a moment.")
            
            if response.status_code >= 500:
                logger.error(f"Server error: {response.status_code}")
                raise OpenF1APIError(f"OpenF1 API server error: {response.status_code}")
            
            if response.status_code >= 400:
                logger.error(f"Client error: {response.status_code} - {response.text}")
                raise OpenF1APIError(f"OpenF1 API error: {response.status_code}")
            
            data = response.json()
            return data
        
        except httpx.TimeoutException as e:
            logger.error(f"Request timeout after {self.timeout}s")
            raise OpenF1TimeoutError(f"Request timed out after {self.timeout}s") from e
        except httpx.RequestError as e:
            logger.error(f"Network error: {e}")
            raise OpenF1APIError(f"Network error: {e}") from e

    async def get_next_race(self) -> Dict[str, Any]:
        """
        Fetch the next scheduled Formula 1 race.

        Returns:
            Meeting object with fields: date_start, meeting_name, location, etc.

        Raises:
            OpenF1APIError, OpenF1TimeoutError, OpenF1RateLimitError
        """
        # Get all meetings (races)
        result = await self._request("GET", "/meetings", params={})
        
        if not isinstance(result, list):
            raise OpenF1APIError(f"Unexpected response format: {type(result)}")
        
        if not result:
            raise OpenF1APIError("No meetings found in OpenF1 data")
        
        # Sort by date and find next race
        from datetime import timezone
        now = datetime.now(timezone.utc)
        print(f"Current time: {now.isoformat()}")

        # Parse race dates and find first future race
        future_races = []
        for race in result:
            try:
                race_date = datetime.fromisoformat(race.get("date_start", "").replace("Z", "+00:00"))
                if race_date >= now:
                    future_races.append((race_date, race))
            except (ValueError, AttributeError, TypeError):
                continue
        
        if future_races:
            future_races.sort(key=lambda x: x[0])
            return future_races[0][1]
        
        # If no future races, return the closest past race
        past_races = [(datetime.fromisoformat(r.get("date_start", "").replace("Z", "+00:00")), r) 
                      for r in result 
                      if r.get("date_start")]
        if past_races:
            past_races.sort(key=lambda x: x[0], reverse=True)
            return past_races[0][1]
        
        raise OpenF1APIError("No valid races found in OpenF1 data")

    async def get_driver_standings(self, season: int) -> Dict[str, Any]:
        """
        Fetch driver championship standings for a given season.
        
        For a specific year, fetches the last race session of that year and gets standings.
        For the current year, uses "latest" session key.

        Args:
            season: F1 season year (e.g., 2024)

        Returns:
            Dictionary with season, total_drivers, and drivers list sorted by points.

        Raises:
            OpenF1APIError, OpenF1TimeoutError, OpenF1RateLimitError
        """
        if not isinstance(season, int) or season < 1950:
            raise ValueError("Season must be a valid F1 year (>= 1950)")
        
        # Determine session key based on season
        session_key = "latest"
        
        # For historical seasons, fetch all sessions and get the last one
        if season < datetime.now().year:
            logger.info(f"Fetching last race session for season {season}...")
            try:
                sessions = await self._request("GET", "/sessions", params={"year": season})
                
                if not isinstance(sessions, list) or not sessions:
                    raise OpenF1APIError(f"No sessions found for season {season}")
                
                # Filter for race sessions and sort by date
                race_sessions = [
                    s for s in sessions 
                    if isinstance(s, dict) and s.get("session_type") == "Race"
                ]
                
                if not race_sessions:
                    raise OpenF1APIError(f"No race sessions found for season {season}")
                
                # Sort by date_start and get the last one
                race_sessions.sort(
                    key=lambda x: x.get("date_start", ""),
                    reverse=True
                )
                
                session_key = race_sessions[0].get("session_key")
                if not session_key:
                    raise OpenF1APIError(f"No session key found for season {season}")
                
                logger.info(f"Using session_key {session_key} for season {season}")
            
            except OpenF1APIError:
                raise
            except Exception as e:
                logger.warning(f"Could not fetch specific season session, falling back to latest: {e}")
                session_key = "latest"
        
        # Get championship standings for the session
        logger.info(f"Fetching driver standings for session_key={session_key}...")
        standings = await self._request("GET", "/championship_drivers", params={"session_key": session_key})
        
        if not isinstance(standings, list):
            raise OpenF1APIError(f"Unexpected response format: {type(standings)}")
        
        if not standings:
            raise OpenF1APIError(f"No driver standings found for season {season}")
        
        # Get driver information for enrichment
        try:
            drivers_info = await self._request("GET", "/drivers", params={"session_key": session_key})
            driver_map = {d.get("driver_number"): d for d in drivers_info if isinstance(drivers_info, list) and isinstance(d, dict)}
        except Exception as e:
            logger.warning(f"Could not enrich driver info: {e}")
            driver_map = {}
        
        # Combine standings with driver info
        enriched_standings = []
        for standing in standings:
            driver_number = standing.get("driver_number")
            driver_info = driver_map.get(driver_number, {})
            
            enriched = {
                **standing,
                "driver_name": driver_info.get("full_name", "Unknown"),
                "team": driver_info.get("team_name", "Unknown"),
                "position": standing.get("position_current", standing.get("position_start", 0))
            }
            enriched_standings.append(enriched)
        
        # Sort by position
        enriched_standings.sort(key=lambda x: x.get("position", 999))
        
        return {
            "season": season,
            "total_drivers": len(enriched_standings),
            "drivers": enriched_standings
        }

    async def get_season_drivers(self, season: int) -> List[Dict[str, Any]]:
        """
        Fetch all drivers for a given season.

        Args:
            season: F1 season year (e.g., 2024)

        Returns:
            List of driver objects with name, number, team, etc.

        Raises:
            OpenF1APIError, OpenF1TimeoutError, OpenF1RateLimitError
        """
        if not isinstance(season, int) or season < 1950:
            raise ValueError("Season must be a valid F1 year (>= 1950)")
        
        result = await self._request("GET", "/drivers", params={"season": season})
        
        if isinstance(result, list):
            if not result:
                raise OpenF1APIError(f"No drivers found for season {season}")
            return result
        else:
            raise OpenF1APIError(f"Unexpected response format: {type(result)}")
