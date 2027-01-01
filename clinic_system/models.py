from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime, timedelta
from typing import List, Optional
import uuid

class MedicalSpecialty(Enum):
    GENERAL_PRACTICE = "general_practice"
    CARDIOLOGY = "cardiology"
    DERMATOLOGY = "dermatology"
    PEDIATRICS = "pediatrics"
    ORTHOPEDICS = "orthopedics" #here i changed 

class AppointmentStatus(Enum):
    SCHEDULED = "scheduled"
    CONFIRMED = "confirmed"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    NO_SHOW = "no_show"

@dataclass
class DoctorProfile:
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    full_name: str = ""
    specialty: MedicalSpecialty = MedicalSpecialty.GENERAL_PRACTICE
    base_consultation_fee: float = 60.0
    daily_patient_limit: int = 15
    is_active: bool = True

@dataclass
class PatientProfile:
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    national_id: str = ""
    full_name: str = ""
    has_insurance_coverage: bool = False
    insurance_discount_ratio: float = 0.30

@dataclass
class MedicalAppointment:
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    doctor_id: str = ""
    patient_id: str = ""
    scheduled_time: datetime = field(default_factory=datetime.utcnow)
    duration_minutes: int = 30
    status: AppointmentStatus = AppointmentStatus.SCHEDULED
    diagnostic_procedure_fees: float = 0.0

    @property
    def end_time(self) -> datetime:
        return self.scheduled_time + timedelta(minutes=self.duration_minutes)

@dataclass
class ConsultationInvoice:
    appointment_id: str
    doctor_fee: float
    procedures_fee: float
    insurance_discount: float
    net_payable_amount: float
