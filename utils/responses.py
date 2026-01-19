"""
Standardized API response utilities for consistent response format across all endpoints.
"""
from rest_framework import status
from rest_framework.response import Response


def success_response(data=None, message="Success", status_code=status.HTTP_200_OK):
    """
    Returns a standardized success response.

    Args:
        data: The response data (dict, list, or any serializable object)
        message: Success message string
        status_code: HTTP status code (default: 200)

    Returns:
        Response: DRF Response object with format:
        {
            "message": "Success",
            "status": 200,
            "data": {...}
        }
    """
    return Response(
        {
            "message": message,
            "status": status_code,
            "data": data,
        },
        status=status_code,
    )


def error_response(error, status_code=status.HTTP_400_BAD_REQUEST):
    """
    Returns a standardized error response.

    Args:
        error: Error message string or dict/list of errors
        status_code: HTTP status code (default: 400)

    Returns:
        Response: DRF Response object with format:
        {
            "error": "Error message",
            "status": 400
        }
    """
    return Response(
        {
            "error": error,
            "status": status_code,
        },
        status=status_code,
    )


def created_response(data=None, message="Created successfully"):
    """
    Returns a standardized 201 Created response.

    Args:
        data: The response data
        message: Success message string

    Returns:
        Response: DRF Response object with status 201
    """
    return success_response(data=data, message=message, status_code=status.HTTP_201_CREATED)


def not_found_response(message="Resource not found"):
    """
    Returns a standardized 404 Not Found response.

    Args:
        message: Error message string

    Returns:
        Response: DRF Response object with status 404
    """
    return error_response(error=message, status_code=status.HTTP_404_NOT_FOUND)


def unauthorized_response(message="Unauthorized"):
    """
    Returns a standardized 401 Unauthorized response.

    Args:
        message: Error message string

    Returns:
        Response: DRF Response object with status 401
    """
    return error_response(error=message, status_code=status.HTTP_401_UNAUTHORIZED)


def forbidden_response(message="Forbidden"):
    """
    Returns a standardized 403 Forbidden response.

    Args:
        message: Error message string

    Returns:
        Response: DRF Response object with status 403
    """
    return error_response(error=message, status_code=status.HTTP_403_FORBIDDEN)


def validation_error_response(errors, message="Validation error"):
    """
    Returns a standardized 400 Bad Request response for validation errors.

    Args:
        errors: Validation errors (dict or list)
        message: Error message string

    Returns:
        Response: DRF Response object with status 400
    """
    return Response(
        {
            "error": errors if isinstance(errors, (dict, list)) else {"detail": str(errors)},
            "status": status.HTTP_400_BAD_REQUEST,
            "message": message,
        },
        status=status.HTTP_400_BAD_REQUEST,
    )
