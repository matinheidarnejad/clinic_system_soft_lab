class ClinicException(Exception):
    """Base domain exception for clinic operations."""
    pass

class ValidationError(ClinicException):
    pass

class DoctorQuotaExceededError(ClinicException):
    pass

class AppointmentCollisionError(ClinicException):
    pass

class InvalidAppointmentStateError(ClinicException):
    pass
