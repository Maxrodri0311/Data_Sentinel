import pytest
from unittest.mock import patch, MagicMock
from app.application.use_cases.reporting import generate_risk_report

def test_reporting_task_mock():
    with patch("time.sleep", return_value=None):
        mock_self = MagicMock()
        mock_self.request.id = "mock_task_id"
        
        result = generate_risk_report(mock_self, run_id="12345", admin_email="admin@sentinel.com")
        
        assert result["status"] == "COMPLETED"
        assert result["run_id"] == "12345"
        assert "mock_task_id" in result["download_url"]
