import json
from django.http import JsonResponse

class StandardResponseMiddleware:
    """
    Middleware that standardizes JSON responses from API views.
    Format:
    {
        "success": bool,
        "message": str,
        "data": dict | list
    }
    """
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)

        # Only standardise JSON responses
        if response.get("Content-Type") == "application/json":
            try:
                # Load existing content
                content = json.loads(response.content.decode("utf-8"))

                # Check if it's already standardized (contains success key)
                if isinstance(content, dict) and "success" in content:
                    return response

                # Determine success based on status code
                success = 200 <= response.status_code < 400

                # Formulate standard response
                standardized_content = {
                    "success": success,
                    "message": content.get("message", "Request successful" if success else "An error occurred"),
                    "data": content if success and not content.get("data") else content.get("data", content)
                }

                # If it's an error, typically DRF returns errors directly
                if not success:
                    # Capture specific errors if DRF formatted them
                    standardized_content["errors"] = content
                    # Remove 'data' on failure unless explicitly provided
                    if "data" in standardized_content:
                        del standardized_content["data"]

                response.content = json.dumps(standardized_content).encode("utf-8")
            except json.JSONDecodeError:
                # Fallback if content isn't actually JSON
                pass

        return response
