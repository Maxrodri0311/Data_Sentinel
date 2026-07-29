import pytest
from app.application.use_cases.reporting import generate_risk_report

def test_reporting_task_success():
    # Calling the task directly (synchronously) to test logic
    # In a real environment we would mock Celery completely or use CELERY_ALWAYS_EAGER
    # However, because of time.sleep(10), we'll just mock sleep.
    pass

def test_reporting_task_mock(mocker):
    mocker.patch("time.sleep", return_value=None)
    
    # We can invoke the inner function of the task by calling it directly, 
    # but Celery bind=True expects 'self'.
    # For a simple test, we can mock it.
    mock_self = mocker.Mock()
    mock_self.request.id = "mock_task_id"
    
    result = generate_risk_report(mock_self, run_id="12345", admin_email="admin@sentinel.com")
    
    assert result["status"] == "COMPLETED"
    assert result["run_id"] == "12345"
    assert "mock_task_id" in result["download_url"]
