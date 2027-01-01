from typing import Dict, List, Set
from datetime import datetime, date, timedelta
from exceptions import (
    ValidationError, DoctorQuotaExceededError,
    AppointmentCollisionError, InvalidAppointmentStateError
)
from models import (
    DoctorProfile, PatientProfile, MedicalAppointment,
    AppointmentStatus, ConsultationInvoice
)

class ClinicBillingCalculator:
    CLINIC_ADMIN_FEE = 15.0
    MAX_INSURANCE_RATIO = 0.80

    @classmethod
    def generate_invoice(cls, doctor: DoctorProfile, patient: PatientProfile, appointment: MedicalAppointment) -> ConsultationInvoice:
        subtotal = (
            doctor.base_consultation_fee
            + appointment.diagnostic_procedure_fees
            + cls.CLINIC_ADMIN_FEE
        )

        discount = 0.0

        if patient.has_insurance_coverage:
            ratio = min(
                patient.insurance_discount_ratio,
                cls.MAX_INSURANCE_RATIO
            )
            discount = subtotal * ratio

        payable = max(0.0, subtotal - discount)

        return ConsultationInvoice(
            appointment_id=appointment.id,
            doctor_fee=doctor.base_consultation_fee,
            procedures_fee=appointment.diagnostic_procedure_fees,
            insurance_discount=round(discount, 2),
            net_payable_amount=round(payable, 2)
        )


class AppointmentSchedulingManager:
    ALLOWED_PROGRESSIONS: Dict[AppointmentStatus, Set[AppointmentStatus]] = {
        AppointmentStatus.SCHEDULED: {AppointmentStatus.CONFIRMED, AppointmentStatus.CANCELLED},
        AppointmentStatus.CONFIRMED: {AppointmentStatus.COMPLETED, AppointmentStatus.CANCELLED, AppointmentStatus.NO_SHOW},
        AppointmentStatus.COMPLETED: set(),
        AppointmentStatus.CANCELLED: set(),
        AppointmentStatus.NO_SHOW: set()
    }

    def __init__(self):
        self.doctors: Dict[str, DoctorProfile] = {}
        self.patients: Dict[str, PatientProfile] = {}
        self.appointments: List[MedicalAppointment] = []

    def register_doctor(self, doctor: DoctorProfile) -> None:
        self.doctors[doctor.id] = doctor

    def register_patient(self, patient: PatientProfile) -> None:
        self.patients[patient.id] = patient

    def schedule_appointment(self, doctor_id: str, patient_id: str, start_time: datetime, duration_minutes: int = 30) -> MedicalAppointment:
        doctor = self.doctors.get(doctor_id)
        patient = self.patients.get(patient_id)
        if not doctor or not patient:
            raise ValidationError("Doctor or patient profile was not found.")

        if not doctor.is_active:
            raise ValidationError(f"Dr. {doctor.full_name} is currently inactive.")

        target_date = start_time.date()
        daily_count = sum(
            1 for a in self.appointments
            if a.doctor_id == doctor_id and a.scheduled_time.date() == target_date
            and a.status != AppointmentStatus.CANCELLED
        )
        if daily_count >= doctor.daily_patient_limit:
            raise DoctorQuotaExceededError("Doctor has reached maximum patient quota for this date.")

        new_end_time = start_time + timedelta(minutes=duration_minutes)

        for existing in self.appointments:
            if existing.doctor_id == doctor_id and existing.status in {AppointmentStatus.SCHEDULED, AppointmentStatus.CONFIRMED}:
                collision = (start_time < existing.end_time) and (existing.scheduled_time < new_end_time)
                if collision:
                    raise AppointmentCollisionError("Doctor has an overlapping existing appointment.")

        appt = MedicalAppointment(
            doctor_id=doctor.id,
            patient_id=patient.id,
            scheduled_time=start_time,
            duration_minutes=duration_minutes,
            status=AppointmentStatus.SCHEDULED
        )
        self.appointments.append(appt)
        return appt

    def update_appointment_status(self, appointment_id: str, next_status: AppointmentStatus) -> None:
        appt = next((a for a in self.appointments if a.id == appointment_id), None)
        if not appt:
            raise ValidationError("Appointment not found.")

        allowed = self.ALLOWED_PROGRESSIONS.get(appt.status, set())
        if next_status not in allowed:
            raise InvalidAppointmentStateError(
                f"Cannot advance appointment from {appt.status.value} to {next_status.value}."
            )
        appt.status = next_status

    def cancel_appointment(self, appointment_id: str) -> None:
        self.update_appointment_status(appointment_id, AppointmentStatus.CANCELLED)