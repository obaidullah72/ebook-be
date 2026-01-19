"""
Custom exception handler for DRF to return standardized error responses.
"""
from rest_framework.views import exception_handler
from rest_framework import status
from utils.responses import error_response, validation_error_response


def custom_exception_handler(exc, context):
    """
    Custom exception handler that returns standardized error responses.

    Returns:
        Response: Standardized error response with format:
        {
            "error": "Error message or details",
            "status": 400
        }
    """
    # Call REST framework's default exception handler first
    response = exception_handler(exc, context)

    if response is not None:
        # Customize the response data structure
        if isinstance(response.data, dict):
            # Handle validation errors
            if "detail" in response.data:
                error_message = response.data["detail"]
            else:
                # Flatten validation errors
                error_message = response.data
        elif isinstance(response.data, list):
            error_message = response.data[0] if response.data else "An error occurred"
        else:
            error_message = str(response.data)

        return error_response(error=error_message, status_code=response.status_code)

    return response
