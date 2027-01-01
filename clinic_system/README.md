# Outpatient Clinic & Medical Appointment Scheduling Platform

A standalone healthcare operations platform managing physician shift calendars, appointment slots, insurance co-payments, and patient clinical records.

## Architecture
* `models.py`: Doctors, specialties, patients, appointments, and consultation invoices.
* `exceptions.py`: Doctor daily quotas, appointment collisions, and status machine exceptions.
* `services.py`: Clinical service invoice calculator and appointment coordinator.
* `tests/`: Automated unit, time-collision, and parameterized test suite.

## Quick Start
```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pytest
