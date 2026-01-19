# Standardized API Responses

This utility provides consistent response formats across all API endpoints.

## Success Response Format

```json
{
  "message": "Success message",
  "status": 200,
  "data": {
    // Your response data here
  }
}
```

## Error Response Format

```json
{
  "error": "Error message or details",
  "status": 400
}
```

## Usage Examples

### In Views

```python
from utils.responses import success_response, created_response, error_response, validation_error_response

# Success response
return success_response(data={"user_id": 1}, message="User retrieved successfully")

# Created response (201)
return created_response(data={"user_id": 1}, message="User created successfully")

# Error response
return error_response(error="User not found", status_code=404)

# Validation error response
return validation_error_response(errors=serializer.errors, message="Validation failed")
```

### Helper Functions

- `success_response(data, message, status_code)` - Standard success response
- `created_response(data, message)` - 201 Created response
- `error_response(error, status_code)` - Standard error response
- `not_found_response(message)` - 404 Not Found response
- `unauthorized_response(message)` - 401 Unauthorized response
- `forbidden_response(message)` - 403 Forbidden response
- `validation_error_response(errors, message)` - 400 Validation error response

## Example API Responses

### Registration Success
```json
{
  "message": "User registered successfully",
  "status": 201,
  "data": {
    "id": 1,
    "username": "johndoe",
    "email": "john@example.com",
    "first_name": "John",
    "last_name": "Doe"
  }
}
```

### Login Success
```json
{
  "message": "Login successful",
  "status": 200,
  "data": {
    "access": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
    "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
    "role": "CUSTOMER"
  }
}
```

### Validation Error
```json
{
  "error": {
    "email": ["This field is required."],
    "password": ["This password is too short."]
  },
  "status": 400,
  "message": "Validation failed"
}
```

### Authentication Error
```json
{
  "error": "Invalid credentials",
  "status": 401
}
```

### Not Found Error
```json
{
  "error": "Resource not found",
  "status": 404
}
```
