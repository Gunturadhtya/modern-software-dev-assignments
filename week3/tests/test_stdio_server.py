"""End-to-end tests for MCP server STDIO transport."""

import pytest
import subprocess
import json
import sys
import os


class TestMCPServerStdio:
    """End-to-end tests for STDIO MCP server transport."""

    @pytest.fixture
    def server_cwd(self):
        """Get the week3 directory path."""
        return "/home/data/04_University/04_Semester 4/rekayasa_perangkat_lunak/laporan/101_CS146S_The_Modern_Software_Developer/modern-software-dev-assignments/week3"

    def test_server_module_exists(self):
        """Test that server module can be imported."""
        try:
            import server.main
            assert hasattr(server.main, 'main'), "main function not found"
            assert hasattr(server.main, 'OpenF1Client'), "OpenF1Client not found"
        except ImportError as e:
            pytest.fail(f"Failed to import server.main: {e}")

    def test_server_starts_without_error(self, server_cwd):
        """Test that the server starts and initializes properly."""
        try:
            # Try to start server with a short timeout
            result = subprocess.run(
                [sys.executable, "-m", "server.main"],
                input=b'',
                capture_output=True,
                timeout=3,
                cwd=server_cwd,
            )
            # If we get here without exception, server started fine
            assert result.returncode in [0, -15, -9], "Server crashed"  # 0 or kill signals are ok
        except subprocess.TimeoutExpired:
            # Timeout is GOOD - means server is running and listening
            pass
        except FileNotFoundError:
            pytest.skip("poetry not found in PATH")
        except Exception as e:
            pytest.fail(f"Server failed to start: {e}")

    def test_demo_interactive_script_exists(self, server_cwd):
        """Test that the interactive demo script exists and is valid Python."""
        demo_path = os.path.join(server_cwd, "demo_interactive.py")
        assert os.path.exists(demo_path), f"Demo script not found at {demo_path}"
        
        # Try to compile it
        with open(demo_path, 'r') as f:
            code = f.read()
        try:
            compile(code, demo_path, 'exec')
        except SyntaxError as e:
            pytest.fail(f"Demo script has syntax error: {e}")
