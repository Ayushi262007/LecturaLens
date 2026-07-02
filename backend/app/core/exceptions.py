from fastapi import HTTPException, status

class BaseAPIException(HTTPException):
    """Base exception for all custom API exceptions."""
    def __init__(self, detail: str, status_code: int = status.HTTP_400_BAD_REQUEST):
        super().__init__(status_code=status_code, detail=detail)

class InvalidVideoFormatError(BaseAPIException):
    def __init__(self, detail: str = "Unsupported video format"):
        super().__init__(detail=detail, status_code=status.HTTP_400_BAD_REQUEST)

class FileTooLargeError(BaseAPIException):
    def __init__(self, detail: str = "File size exceeds the maximum allowed limit"):
        super().__init__(detail=detail, status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE)

class VideoProcessingError(BaseAPIException):
    def __init__(self, detail: str = "An error occurred during video processing"):
        super().__init__(detail=detail, status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

class DependencyMissingError(BaseAPIException):
    def __init__(self, detail: str = "Required system dependency is missing"):
        super().__init__(detail=detail, status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
