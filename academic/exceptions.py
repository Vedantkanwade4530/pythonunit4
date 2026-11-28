"""Custom exception hierarchy - lets callers catch one base class or a specific error."""


class AcademicError(Exception):
    """Base class for every error raised by the system."""


class InvalidMarksError(AcademicError):
    """Marks are not a number or fall outside 0..max_marks."""


class InvalidAttendanceError(AcademicError):
    """Attendance status or date is invalid."""


class RecordNotFoundError(AcademicError):
    """Requested student / subject / record does not exist."""


class DuplicateRecordError(AcademicError):
    """A record with the same key already exists."""


class StorageError(AcademicError):
    """A file could not be read, written or parsed."""
