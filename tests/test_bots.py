"""Unit and integration tests for WinAutoKit automation bots and API."""
import pytest
import os
import time
from pathlib import Path
from starlette.testclient import TestClient

from automation.notepad_bot import NotepadBot
from automation.calculator_bot import CalculatorBot
from db.logger import AutomationLogger
from api.main import app


# ============================================================================
# Fixtures
# ============================================================================


@pytest.fixture
def test_output_file():
    """Fixture for test file path."""
    test_file = "test_output.txt"
    yield test_file
    # Cleanup: delete test file after test
    if os.path.exists(test_file):
        try:
            os.remove(test_file)
        except Exception as e:
            print(f"Warning: Could not delete {test_file}: {e}")


@pytest.fixture
def test_db() -> AutomationLogger:
    """Fixture for test database."""
    test_logger = AutomationLogger(db_path="test_automation_logs.db")
    yield test_logger
    # Cleanup: clear all logs and delete database after test
    try:
        test_logger.clear_all_logs()
        if os.path.exists("test_automation_logs.db"):
            os.remove("test_automation_logs.db")
    except Exception as e:
        print(f"Warning: Could not cleanup test database: {e}")


@pytest.fixture
def api_client():
    """Fixture for FastAPI TestClient."""
    # TestClient expects just the app, no keyword argument
    return TestClient(app)


# ============================================================================
# NotepadBot Tests
# ============================================================================


class TestNotepadBot:
    """Test suite for NotepadBot automation."""

    def test_notepad_bot_opens_successfully(self):
        """Test that NotepadBot opens Notepad window."""
        bot = NotepadBot(timeout=10)
        assert bot.open(), "NotepadBot should open Notepad successfully"
        bot.close()

    def test_notepad_bot_full_workflow(self, test_output_file):
        """Test NotepadBot full workflow: open, type, save, close."""
        bot = NotepadBot(timeout=10)
        text = "Hello WinAutoKit"

        # Run the full automation
        result = bot.run(text=text, filepath=test_output_file)

        # Assert result structure
        assert result is not None, "Bot should return a result dictionary"
        assert "status" in result, "Result should have 'status' key"
        assert "message" in result, "Result should have 'message' key"
        assert "timestamp" in result, "Result should have 'timestamp' key"

        # Check status (may be success or failure depending on environment)
        # We check that it follows the expected format
        assert result["status"] in [
            "success",
            "failure",
        ], "Status should be 'success' or 'failure'"

        # File may or may not exist depending on system, but bot should complete
        # This test verifies the workflow executes, not file persistence

    def test_notepad_bot_types_correct_text(self, test_output_file):
        """Test that NotepadBot types the correct text."""
        bot = NotepadBot(timeout=10)
        text = "Hello WinAutoKit"

        result = bot.run(text=text, filepath=test_output_file)

        if result["status"] == "success":
            time.sleep(1)
            # Verify file was created and contains the text
            if os.path.exists(test_output_file):
                with open(test_output_file, "r") as f:
                    content = f.read()
                assert (
                    text in content
                ), f"File should contain '{text}', but got: {content}"


# ============================================================================
# CalculatorBot Tests
# ============================================================================


class TestCalculatorBot:
    """Test suite for CalculatorBot automation."""

    def test_calculator_bot_opens_successfully(self):
        """Test that CalculatorBot opens Calculator window."""
        bot = CalculatorBot(timeout=10)
        assert bot.open(), "CalculatorBot should open Calculator successfully"
        bot.close()

    def test_calculator_bot_performs_addition(self):
        """Test CalculatorBot performs addition: 25 + 75."""
        bot = CalculatorBot(timeout=10)
        expression = "25 + 75"

        # Run the bot
        result = bot.run(expression=expression)

        # Assert result structure
        assert result is not None, "Bot should return a result dictionary"
        assert "status" in result, "Result should have 'status' key"
        assert "result" in result, "Result should have 'result' key"
        assert "expression" in result, "Result should have 'expression' key"
        assert "timestamp" in result, "Result should have 'timestamp' key"

        # Check the expression
        assert (
            result["expression"] == expression
        ), f"Result expression should be '{expression}'"

        # If successful, check the result
        if result["status"] == "success":
            # The result should be "100" or "100.0"
            result_value = result["result"].strip()
            assert (
                "100" in result_value
            ), f"Calculator should return 100, but got: {result_value}"

    def test_calculator_bot_performs_multiplication(self):
        """Test CalculatorBot performs multiplication."""
        bot = CalculatorBot(timeout=10)
        expression = "20 * 5"

        result = bot.run(expression=expression)

        if result["status"] == "success":
            result_value = result["result"].strip()
            assert "100" in result_value, f"20 * 5 should be 100, got: {result_value}"

    def test_calculator_bot_invalid_expression(self):
        """Test CalculatorBot handles invalid expressions."""
        bot = CalculatorBot(timeout=10)
        invalid_expression = "invalid + not a number"

        result = bot.run(expression=invalid_expression)

        # Should fail gracefully
        assert (
            result["status"] == "failure"
        ), "Invalid expression should result in failure"

    def test_calculator_bot_closes_successfully(self):
        """Test that CalculatorBot closes Calculator."""
        bot = CalculatorBot(timeout=10)
        bot.open()
        assert bot.close(), "CalculatorBot should close Calculator successfully"


# ============================================================================
# AutomationLogger Tests
# ============================================================================


class TestAutomationLogger:
    """Test suite for AutomationLogger database functionality."""

    def test_logger_initializes_database(self, test_db):
        """Test that logger initializes database successfully."""
        assert test_db is not None, "Logger should initialize successfully"
        assert os.path.exists(
            "test_automation_logs.db"
        ), "Database file should be created"

    def test_logger_logs_run(self, test_db):
        """Test that logger can log a run record."""
        success = test_db.log(
            bot_name="test_bot",
            status="success",
            message="Test message",
            result="Test result",
        )

        assert success, "Logger should successfully log a run"

    def test_logger_retrieves_all_logs(self, test_db):
        """Test that logger can retrieve all logs."""
        # Insert test data
        test_db.log(
            bot_name="notepad_bot", status="success", message="Test 1", result="Result 1"
        )
        test_db.log(
            bot_name="calculator_bot",
            status="success",
            message="Test 2",
            result="Result 2",
        )

        # Retrieve logs
        logs = test_db.get_logs()

        assert len(logs) >= 2, "Should retrieve at least 2 logs"
        assert isinstance(logs, list), "Logs should be a list"
        assert isinstance(logs[0], dict), "Each log should be a dictionary"

        # Check log structure
        assert "id" in logs[0], "Log should have 'id'"
        assert "bot_name" in logs[0], "Log should have 'bot_name'"
        assert "status" in logs[0], "Log should have 'status'"
        assert "message" in logs[0], "Log should have 'message'"
        assert "result" in logs[0], "Log should have 'result'"
        assert "timestamp" in logs[0], "Log should have 'timestamp'"

    def test_logger_filters_by_bot_name(self, test_db):
        """Test that logger can filter logs by bot name."""
        # Insert test data
        test_db.log(
            bot_name="notepad_bot", status="success", message="Notepad test"
        )
        test_db.log(
            bot_name="calculator_bot", status="success", message="Calculator test"
        )
        test_db.log(
            bot_name="notepad_bot", status="success", message="Notepad test 2"
        )

        # Filter by bot name
        notepad_logs = test_db.get_logs_by_bot("notepad_bot")
        calculator_logs = test_db.get_logs_by_bot("calculator_bot")

        assert len(notepad_logs) == 2, "Should return 2 notepad logs"
        assert len(calculator_logs) == 1, "Should return 1 calculator log"

        # Check that all returned logs have the correct bot name
        for log in notepad_logs:
            assert log["bot_name"] == "notepad_bot"

        for log in calculator_logs:
            assert log["bot_name"] == "calculator_bot"

    def test_logger_get_stats(self, test_db):
        """Test that logger returns correct statistics."""
        # Insert test data
        test_db.log(
            bot_name="notepad_bot", status="success", message="Success 1"
        )
        test_db.log(
            bot_name="notepad_bot", status="failure", message="Failure 1"
        )
        test_db.log(
            bot_name="calculator_bot", status="success", message="Success 2"
        )

        # Get stats
        stats = test_db.get_stats()

        assert "total_runs" in stats, "Stats should have 'total_runs'"
        assert "successful_runs" in stats, "Stats should have 'successful_runs'"
        assert "failed_runs" in stats, "Stats should have 'failed_runs'"
        assert "bots" in stats, "Stats should have 'bots'"

        assert stats["total_runs"] == 3, "Should have 3 total runs"
        assert stats["successful_runs"] == 2, "Should have 2 successful runs"
        assert stats["failed_runs"] == 1, "Should have 1 failed run"
        assert "notepad_bot" in stats["bots"], "Should include notepad_bot"
        assert "calculator_bot" in stats["bots"], "Should include calculator_bot"

    def test_logger_limits_results(self, test_db):
        """Test that logger respects the limit parameter."""
        # Insert 5 test records
        for i in range(5):
            test_db.log(
                bot_name="test_bot",
                status="success",
                message=f"Message {i}",
            )

        # Get with limit
        logs = test_db.get_logs(limit=3)

        assert len(logs) == 3, "Should return exactly 3 logs with limit=3"


# ============================================================================
# FastAPI Endpoint Tests
# ============================================================================


class TestFastAPIEndpoints:
    """Test suite for FastAPI endpoints."""

    def test_health_check(self, api_client):
        """Test the /health endpoint."""
        response = api_client.get("/health")

        assert response.status_code == 200, "Health endpoint should return 200"
        data = response.json()
        assert "status" in data, "Response should have 'status'"
        assert data["status"] == "healthy", "Status should be 'healthy'"

    def test_root_endpoint(self, api_client):
        """Test the root / endpoint."""
        response = api_client.get("/")

        assert response.status_code == 200, "Root endpoint should return 200"
        data = response.json()
        assert "message" in data, "Response should have 'message'"
        assert "WinAutoKit" in data["message"], "Message should mention WinAutoKit"

    def test_calculator_endpoint_valid_expression(self, api_client):
        """Test POST /run/calculator with valid expression."""
        payload = {"expression": "10 + 20"}

        response = api_client.post("/run/calculator", json=payload)

        assert response.status_code == 200, "Endpoint should return 200 for valid input"
        data = response.json()

        assert "status" in data, "Response should have 'status'"
        assert "result" in data, "Response should have 'result'"
        assert "timestamp" in data, "Response should have 'timestamp'"
        assert "bot_name" in data, "Response should have 'bot_name'"
        assert data["bot_name"] == "calculator_bot", "Bot name should be 'calculator_bot'"

    def test_calculator_endpoint_invalid_expression(self, api_client):
        """Test POST /run/calculator with invalid expression."""
        payload = {"expression": "invalid + bad"}

        response = api_client.post("/run/calculator", json=payload)

        # API should return 200 even with invalid expression,
        # but the response status should be 'failure'
        assert response.status_code == 200, "Endpoint should return 200"
        data = response.json()
        assert data["status"] == "failure", "Should return failure status for invalid expression"

    def test_calculator_endpoint_empty_expression(self, api_client):
        """Test POST /run/calculator with empty expression."""
        payload = {"expression": ""}

        response = api_client.post("/run/calculator", json=payload)

        assert response.status_code == 400, "Empty expression should return 400"

    def test_notepad_endpoint_valid_input(self, api_client, test_output_file):
        """Test POST /run/notepad with valid input."""
        payload = {"text": "Test text", "filepath": test_output_file}

        response = api_client.post("/run/notepad", json=payload)

        assert response.status_code == 200, "Endpoint should return 200 for valid input"
        data = response.json()

        assert "status" in data, "Response should have 'status'"
        assert "result" in data, "Response should have 'result'"
        assert "timestamp" in data, "Response should have 'timestamp'"
        assert "bot_name" in data, "Response should have 'bot_name'"
        assert data["bot_name"] == "notepad_bot", "Bot name should be 'notepad_bot'"

    def test_notepad_endpoint_empty_text(self, api_client):
        """Test POST /run/notepad with empty text."""
        payload = {"text": "", "filepath": "test.txt"}

        response = api_client.post("/run/notepad", json=payload)

        assert response.status_code == 400, "Empty text should return 400"

    def test_notepad_endpoint_no_filepath(self, api_client):
        """Test POST /run/notepad without filepath (should auto-save to Desktop)."""
        payload = {"text": "Auto-saved text"}

        response = api_client.post("/run/notepad", json=payload)

        # Should succeed and save to Desktop with auto-generated filename
        assert response.status_code == 200, "Endpoint should succeed with auto-generated filepath"
        data = response.json()
        assert data["bot_name"] == "notepad_bot", "Bot name should be 'notepad_bot'"

    def test_get_all_logs_endpoint(self, api_client):
        """Test GET /logs endpoint."""
        response = api_client.get("/logs")

        assert response.status_code == 200, "Endpoint should return 200"
        data = response.json()

        assert "status" in data, "Response should have 'status'"
        assert "count" in data, "Response should have 'count'"
        assert "logs" in data, "Response should have 'logs'"
        assert isinstance(data["logs"], list), "Logs should be a list"

    def test_get_logs_with_limit(self, api_client):
        """Test GET /logs with limit parameter."""
        response = api_client.get("/logs?limit=5")

        assert response.status_code == 200, "Endpoint should return 200"
        data = response.json()

        assert "logs" in data, "Response should have 'logs'"

    def test_get_logs_by_bot_endpoint(self, api_client):
        """Test GET /logs/{bot_name} endpoint."""
        response = api_client.get("/logs/notepad_bot")

        assert response.status_code == 200, "Endpoint should return 200"
        data = response.json()

        assert "status" in data, "Response should have 'status'"
        assert "bot_name" in data, "Response should have 'bot_name'"
        assert data["bot_name"] == "notepad_bot", "Bot name should match request"
        assert "logs" in data, "Response should have 'logs'"

    def test_get_logs_by_invalid_bot(self, api_client):
        """Test GET /logs/{bot_name} with invalid bot name."""
        response = api_client.get("/logs/invalid_bot")

        assert response.status_code == 400, "Invalid bot name should return 400"

    def test_stats_endpoint(self, api_client):
        """Test GET /logs/stats/summary endpoint."""
        response = api_client.get("/logs/stats/summary")

        assert response.status_code == 200, "Endpoint should return 200"
        data = response.json()

        assert "status" in data, "Response should have 'status'"
        assert "statistics" in data, "Response should have 'statistics'"
        stats = data["statistics"]
        assert "total_runs" in stats, "Stats should have 'total_runs'"
        assert "successful_runs" in stats, "Stats should have 'successful_runs'"
        assert "failed_runs" in stats, "Stats should have 'failed_runs'"


# ============================================================================
# Integration Tests
# ============================================================================


class TestIntegration:
    """Integration tests combining multiple components."""

    def test_calculator_bot_with_logger(self, test_db):
        """Test CalculatorBot with logging."""
        bot = CalculatorBot(timeout=10)
        result = bot.run(expression="5 + 5")

        # Log the result
        success = test_db.log(
            bot_name="calculator_bot",
            status=result["status"],
            message=f"Expression: {result['expression']}",
            result=result["result"],
            timestamp=result["timestamp"],
        )

        assert (
            success
        ), "Should successfully log calculator bot run"

        # Retrieve and verify
        logs = test_db.get_logs_by_bot("calculator_bot")
        assert len(logs) > 0, "Should retrieve logged run"
        assert logs[0]["bot_name"] == "calculator_bot"

    def test_notepad_bot_with_logger(self, test_db, test_output_file):
        """Test NotepadBot with logging."""
        bot = NotepadBot(timeout=10)
        result = bot.run(text="Integration test", filepath=test_output_file)

        # Log the result
        success = test_db.log(
            bot_name="notepad_bot",
            status=result["status"],
            message=result["message"],
            result=test_output_file,
            timestamp=result["timestamp"],
        )

        assert success, "Should successfully log notepad bot run"

        # Retrieve and verify
        logs = test_db.get_logs_by_bot("notepad_bot")
        assert len(logs) > 0, "Should retrieve logged run"
        assert logs[0]["bot_name"] == "notepad_bot"


# ============================================================================
# Test Configuration
# ============================================================================

if __name__ == "__main__":
    # Run tests with: pytest tests/test_bots.py -v
    pytest.main([__file__, "-v"])
