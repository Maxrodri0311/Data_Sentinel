import os

try:
    from celery import Celery
    REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    celery_app = Celery("data_sentinel", broker=REDIS_URL, backend=REDIS_URL)
    celery_app.conf.update(
        task_serializer="json",
        accept_content=["json"],
        result_serializer="json",
        timezone="UTC",
        enable_utc=True,
    )
except ImportError:
    # Lightweight fallback mock for environments without Celery installed
    class MockCeleryTask:
        def __init__(self, fn, **kwargs):
            self.fn = fn
            self.kwargs = kwargs
        def __call__(self, *args, **kwargs):
            return self.fn(*args, **kwargs)
        def delay(self, *args, **kwargs):
            return self.fn(*args, **kwargs)

    class MockCelery:
        def task(self, *args, **kwargs):
            def decorator(fn):
                return MockCeleryTask(fn, **kwargs)
            return decorator

    celery_app = MockCelery()
