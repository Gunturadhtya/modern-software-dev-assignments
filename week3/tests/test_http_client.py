"""Unit tests for OpenF1 HTTP client."""

import pytest
import pytest_asyncio
from unittest.mock import AsyncMock, patch
import httpx
from server.openf1_client import (
    OpenF1Client,
    OpenF1APIError,
    OpenF1TimeoutError,
    OpenF1RateLimitError,
)


@pytest_asyncio.fixture
async def client():
    """Fixture providing an OpenF1Client instance."""
    c = OpenF1Client()
    yield c
    await c.close()


class TestOpenF1ClientNextRace:
    """Tests for get_next_race method."""

    @pytest.mark.asyncio
    async def test_get_next_race_success(self, client):
        """Test successful next race fetch."""
        mock_race = {
            "date": "2024-03-15",
            "name": "Australian Grand Prix",
            "location": "Melbourne",
            "year": 2024,
            "round": 1,
        }
        
        with patch.object(client, '_request', new_callable=AsyncMock) as mock_req:
            mock_req.return_value = mock_race
            race = await client.get_next_race()
            assert race["name"] == "Australian Grand Prix"
            assert race["date"] == "2024-03-15"

    @pytest.mark.asyncio
    async def test_get_next_race_empty_result(self, client):
        """Test next race with empty result."""
        with patch.object(client, '_request', new_callable=AsyncMock) as mock_req:
            mock_req.return_value = []
            with pytest.raises(OpenF1APIError, match="No races found"):
                await client.get_next_race()

    @pytest.mark.asyncio
    async def test_get_next_race_rate_limit(self, client):
        """Test next race with rate limit error."""
        with patch.object(client, '_request', new_callable=AsyncMock) as mock_req:
            mock_req.side_effect = OpenF1RateLimitError("Rate limit exceeded")
            with pytest.raises(OpenF1RateLimitError):
                await client.get_next_race()

    @pytest.mark.asyncio
    async def test_get_next_race_server_error(self, client):
        """Test next race with 500 server error."""
        with patch.object(client, '_request', new_callable=AsyncMock) as mock_req:
            mock_req.side_effect = OpenF1APIError("OpenF1 API server error: 500")
            with pytest.raises(OpenF1APIError, match="server error"):
                await client.get_next_race()

    @pytest.mark.asyncio
    async def test_get_next_race_client_error(self, client):
        """Test next race with 404 client error."""
        with patch.object(client, '_request', new_callable=AsyncMock) as mock_req:
            mock_req.side_effect = OpenF1APIError("OpenF1 API error: 404")
            with pytest.raises(OpenF1APIError, match="API error"):
                await client.get_next_race()


class TestOpenF1ClientDriverStandings:
    """Tests for get_driver_standings method."""

    @pytest.mark.asyncio
    async def test_get_driver_standings_success(self, client):
        """Test successful driver standings fetch."""
        mock_standings = [
            {"driver_id": 1, "driver_name": "Max Verstappen", "points": 100, "position": 1},
            {"driver_id": 2, "driver_name": "Lewis Hamilton", "points": 85, "position": 2},
        ]
        
        with patch.object(client, '_request', new_callable=AsyncMock) as mock_req:
            mock_req.return_value = mock_standings
            standings = await client.get_driver_standings(2024)
            assert len(standings) == 2
            assert standings[0]["driver_name"] == "Max Verstappen"

    @pytest.mark.asyncio
    async def test_get_driver_standings_invalid_season(self, client):
        """Test driver standings with invalid season."""
        with pytest.raises(ValueError, match="valid F1 year"):
            await client.get_driver_standings(1800)

    @pytest.mark.asyncio
    async def test_get_driver_standings_empty_result(self, client):
        """Test driver standings with empty result."""
        with patch.object(client, '_request', new_callable=AsyncMock) as mock_req:
            mock_req.return_value = []
            with pytest.raises(OpenF1APIError, match="No standings data found"):
                await client.get_driver_standings(2024)

    @pytest.mark.asyncio
    async def test_get_driver_standings_timeout(self, client):
        """Test driver standings with timeout."""
        with patch.object(client, '_request', new_callable=AsyncMock) as mock_req:
            mock_req.side_effect = OpenF1TimeoutError("Request timed out")
            with pytest.raises(OpenF1TimeoutError):
                await client.get_driver_standings(2024)


class TestOpenF1ClientSeasonDrivers:
    """Tests for get_season_drivers method."""

    @pytest.mark.asyncio
    async def test_get_season_drivers_success(self, client):
        """Test successful season drivers fetch."""
        mock_drivers = [
            {"driver_id": 1, "driver_name": "Max Verstappen", "team": "Red Bull"},
            {"driver_id": 2, "driver_name": "Lewis Hamilton", "team": "Mercedes"},
        ]
        
        with patch.object(client, '_request', new_callable=AsyncMock) as mock_req:
            mock_req.return_value = mock_drivers
            drivers = await client.get_season_drivers(2024)
            assert len(drivers) == 2
            assert drivers[0]["driver_name"] == "Max Verstappen"

    @pytest.mark.asyncio
    async def test_get_season_drivers_empty_result(self, client):
        """Test season drivers with empty result."""
        with patch.object(client, '_request', new_callable=AsyncMock) as mock_req:
            mock_req.return_value = []
            with pytest.raises(OpenF1APIError, match="No drivers found"):
                await client.get_season_drivers(2024)

    @pytest.mark.asyncio
    async def test_get_season_drivers_invalid_season(self, client):
        """Test season drivers with invalid season."""
        with pytest.raises(ValueError, match="valid F1 year"):
            await client.get_season_drivers(1800)
