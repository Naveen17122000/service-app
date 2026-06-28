"""
Custom exception handler so every error response follows the same
standard format expected by the React frontend:

    { "success": false, "message": "...", "errors": {...} }
"""
from rest_framework.views import exception_handler


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)

    if response is not None:
        message = "Request failed"
        if isinstance(response.data, dict):
            if "detail" in response.data:
                message = str(response.data["detail"])
            else:
                # Take the first validation error message for a friendly summary
                for field, errors in response.data.items():
                    if isinstance(errors, (list, tuple)) and errors:
                        message = f"{field}: {errors[0]}"
                        break
        response.data = {
            "success": False,
            "message": message,
            "errors": response.data,
        }

    return response
