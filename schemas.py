# schemas.py
from datetime import date
from typing import List, Optional
from pydantic import BaseModel, ConfigDict

# ----------------- Doctor Schemas -----------------
class DoctorBase(BaseModel):
    name: str
    specialty: str

class DoctorCreate(DoctorBase):
    pass

class DoctorResponse(DoctorBase):
    id: int
    model_config = ConfigDict(from_attributes=True)

# ----------------- Insurance Schemas -----------------
class InsuranceBase(BaseModel):
    insurance_number: str
    expiry_date: date

class InsuranceCreate(InsuranceBase):
    patient_id: int

class InsuranceResponse(InsuranceBase):
    id: int
    patient_id: int
    model_config = ConfigDict(from_attributes=True)

# ----------------- Medication Schemas -----------------
class MedicationBase(BaseModel):
    name: str

class MedicationCreate(MedicationBase):
    pass

class MedicationResponse(MedicationBase):
    id: int
    model_config = ConfigDict(from_attributes=True)

# ----------------- Patient Schemas -----------------
class PatientBase(BaseModel):
    patient_code: str

class PatientCreate(PatientBase):
    doctor_id: int

class PatientResponse(PatientBase):
    id: int
    doctor_id: int
    model_config = ConfigDict(from_attributes=True)

# ----------------- Detailed Response (Để kiểm tra liên kết) -----------------
class PatientDetailResponse(BaseModel):
    id: int
    patient_code: str
    doctor: DoctorResponse
    insurance: Optional[InsuranceResponse] = None
    medications: List[MedicationResponse] = []
    
    model_config = ConfigDict(from_attributes=True)