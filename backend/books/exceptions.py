from django.db import DatabaseError, OperationalError
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)
    if response is not None:
        return response

    if isinstance(exc, OperationalError):
        message = str(exc)
        if "Unknown column" in message:
            return Response(
                {
                    "detail": (
                        "Your database schema is out of date for the current Django models. "
                        "Run `python manage.py migrate` in the backend directory, then restart the server."
                    ),
                    "error_type": "database_schema_mismatch",
                    "raw_error": message,
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

        return Response(
            {
                "detail": "The backend could not complete the database operation.",
                "error_type": "database_operational_error",
                "raw_error": message,
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    if isinstance(exc, DatabaseError):
        return Response(
            {
                "detail": "A database error occurred while processing the request.",
                "error_type": "database_error",
                "raw_error": str(exc),
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    return None
