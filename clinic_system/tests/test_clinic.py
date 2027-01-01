import pytest
from datetime import datetime, timedelta
from exceptions import (
    ValidationError,
    DoctorQuotaExceededError,
    AppointmentCollisionError,
    InvalidAppointmentStateError,
)
from models import MedicalAppointment, AppointmentStatus
from services import ClinicBillingCalculator, AppointmentSchedulingManager


@pytest.mark.unit
@pytest.mark.parametrize(
    "base_fee, proc_fee, insured, discount_ratio, expected_payable",
    [
        (100.0, 50.0, False, 0.0, 150.0),
        (100.0, 50.0, True, 0.50, 82.5),
        (80.0, 0.0, True, 0.25, 71.25),
        (200.0, 100.0, True, 0.40, 189.0),
    ],
)
def test_generate_invoice_parametrized(
    base_fee,
    proc_fee,
    insured,
    discount_ratio,
    expected_payable,
    cardiologist_doctor,
    insured_patient,
):
    cardiologist_doctor.base_consultation_fee = base_fee
    insured_patient.has_insurance_coverage = insured
    insured_patient.insurance_discount_ratio = discount_ratio

    appt = MedicalAppointment(diagnostic_procedure_fees=proc_fee)
    invoice = ClinicBillingCalculator.generate_invoice(
        cardiologist_doctor, insured_patient, appt
    )
    assert invoice.net_payable_amount == expected_payable


@pytest.mark.unit
def test_appointment_collision_raises_error(cardiologist_doctor, uninsured_patient):
    manager = AppointmentSchedulingManager()
    manager.register_doctor(cardiologist_doctor)
    manager.register_patient(uninsured_patient)

    start_slot = datetime(2025, 5, 10, 10, 0, 0)
    manager.schedule_appointment(
        cardiologist_doctor.id, uninsured_patient.id, start_slot, duration_minutes=30
    )

    overlapping_slot = datetime(2025, 5, 10, 10, 15, 0)
    with pytest.raises(AppointmentCollisionError):
        manager.schedule_appointment(
            cardiologist_doctor.id,
            uninsured_patient.id,
            overlapping_slot,
            duration_minutes=30,
        )


@pytest.mark.unit
def test_daily_quota_blocks_fourth_appointment(cardiologist_doctor, uninsured_patient):
    cardiologist_doctor.daily_patient_limit = 3
    manager = AppointmentSchedulingManager()
    manager.register_doctor(cardiologist_doctor)
    manager.register_patient(uninsured_patient)

    day = datetime(2025, 6, 1, 9, 0, 0)
    for offset in range(3):
        manager.schedule_appointment(
            cardiologist_doctor.id,
            uninsured_patient.id,
            day + timedelta(hours=offset),
            duration_minutes=30,
        )

    with pytest.raises(DoctorQuotaExceededError):
        manager.schedule_appointment(
            cardiologist_doctor.id,
            uninsured_patient.id,
            day + timedelta(hours=3),
            duration_minutes=30,
        )


@pytest.mark.unit
def test_completed_appointment_cannot_return_to_scheduled(
    cardiologist_doctor, uninsured_patient
):
    manager = AppointmentSchedulingManager()
    manager.register_doctor(cardiologist_doctor)
    manager.register_patient(uninsured_patient)

    appt = manager.schedule_appointment(
        cardiologist_doctor.id,
        uninsured_patient.id,
        datetime(2025, 6, 2, 9, 0, 0),
        duration_minutes=30,
    )
    manager.update_appointment_status(appt.id, AppointmentStatus.CONFIRMED)
    manager.update_appointment_status(appt.id, AppointmentStatus.COMPLETED)

    with pytest.raises(InvalidAppointmentStateError):
        manager.update_appointment_status(appt.id, AppointmentStatus.SCHEDULED)


@pytest.mark.unit
def test_inactive_doctor_and_missing_entities(cardiologist_doctor, uninsured_patient):
    manager = AppointmentSchedulingManager()

    with pytest.raises(ValidationError):
        manager.schedule_appointment(
            "missing-doc", "missing-pat", datetime(2025, 6, 3, 9, 0, 0), 30
        )

    cardiologist_doctor.is_active = False
    manager.register_doctor(cardiologist_doctor)
    manager.register_patient(uninsured_patient)

    with pytest.raises(ValidationError):
        manager.schedule_appointment(
            cardiologist_doctor.id,
            uninsured_patient.id,
            datetime(2025, 6, 3, 9, 0, 0),
            30,
        )

    with pytest.raises(ValidationError):
        manager.update_appointment_status("non-existent-id", AppointmentStatus.CONFIRMED)