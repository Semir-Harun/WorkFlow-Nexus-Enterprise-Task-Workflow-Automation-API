from prometheus_client import Counter, Histogram, CONTENT_TYPE_LATEST, generate_latest
from fastapi import Response

# Business counters
USER_REGISTERED_TOTAL = Counter(
    "wf_user_registered_total", "Number of registered users"
)
PROJECT_CREATED_TOTAL = Counter(
    "wf_project_created_total", "Number of created projects"
)
TASK_CREATED_TOTAL = Counter(
    "wf_task_created_total", "Number of created tasks"
)

# Basic request latency histogram (optional use)
REQUEST_LATENCY_SECONDS = Histogram(
    "wf_request_latency_seconds", "Request latency in seconds", ["method", "path"]
)


def metrics_response() -> Response:
    data = generate_latest()
    return Response(content=data, media_type=CONTENT_TYPE_LATEST)
