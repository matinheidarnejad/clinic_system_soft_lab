import pytest
from datetime import datetime, timedelta
from models import DoctorProfile, PatientProfile, MedicalSpecialty

@pytest.fixture
def cardiologist_doctor():
    return DoctorProfile(
        full_name="Gregory House",
        specialty=MedicalSpecialty.CARDIOLOGY,
        base_consultation_fee=120.0,
        daily_patient_limit=3,
        is_active=True
    )

@pytest.fixture
def insured_patient():
    return PatientProfile(
        national_id="0011223344",
        full_name="John Dorian",
        has_insurance_coverage=True,
        insurance_discount_ratio=0.40
    )

@pytest.fixture
def uninsured_patient():
    return PatientProfile(
        national_id="9988776655",
        full_name="Christopher Turk",
        has_insurance_coverage=False
    )
