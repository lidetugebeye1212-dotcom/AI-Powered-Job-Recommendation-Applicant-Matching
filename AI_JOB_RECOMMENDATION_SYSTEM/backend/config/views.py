from django.http import JsonResponse


def health_check(request):
    """Lightweight health check endpoint for monitoring and container probes."""
    return JsonResponse({"status": "ok", "service": "ai-job-recommendation-backend"})
