# hospital_models.py
from sqlalchemy import Column, Integer, String, Date, ForeignKey, Table
from sqlalchemy.orm import relationship
from database import Base

# ==========================================================
# THỰC THỂ TRUNG GIAN: Bảng kê đơn (N-N)
# ==========================================================
patient_medication = Table(
    "patient_medication",
    Base.metadata,
    Column(
        "patient_id", 
        Integer, 
        ForeignKey("patients.id", ondelete="CASCADE"), 
        primary_key=True
    ),
    Column(
        "medication_id", 
        Integer, 
        ForeignKey("medications.id", ondelete="CASCADE"), 
        primary_key=True
    )
)

# ==========================================================
# THỰC THỂ 1: Doctor (Bác sĩ) - Phía 1 trong 1-N
# ==========================================================
class Doctor(Base):
    __tablename__ = "doctors"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    specialty = Column(String(100), nullable=False)

    # Mối quan hệ 1-N: Một Bác sĩ quản lý Nhiều Bệnh nhân
    patients = relationship(
        "Patient", 
        back_populates="doctor", 
        cascade="all, delete-orphan"
    )


# ==========================================================
# THỰC THỂ 2: Patient (Bệnh nhân) - Trung tâm liên kết
# ==========================================================
class Patient(Base):
    __tablename__ = "patients"

    id = Column(Integer, primary_key=True, index=True)
    patient_code = Column(String(50), unique=True, nullable=False, index=True)
    
    # Khóa ngoại trỏ tới Bác sĩ (1-N)
    doctor_id = Column(Integer, ForeignKey("doctors.id", ondelete="CASCADE"), nullable=False)

    # Khớp nối quan hệ 1-N về phía Doctor
    doctor = relationship("Doctor", back_populates="patients")

    # Mối quan hệ 1-1: Một Bệnh nhân sở hữu duy nhất Một Bảo hiểm
    # Bắt buộc uselist=False để trả về đối tượng đơn lẻ thay vì danh sách
    insurance = relationship(
        "Insurance", 
        back_populates="patient", 
        uselist=False, 
        cascade="all, delete-orphan"
    )

    # Mối quan hệ N-N: Một Bệnh nhân được kê Nhiều Loại thuốc điều trị
    # Cấu hình qua bảng trung gian patient_medication
    medications = relationship(
        "Medication", 
        secondary=patient_medication, 
        back_populates="patients"
    )


# ==========================================================
# THỰC THỂ 3: Insurance (Sổ bảo hiểm y tế) - Phía phụ trong 1-1
# ==========================================================
class Insurance(Base):
    __tablename__ = "insurances"

    id = Column(Integer, primary_key=True, index=True)
    insurance_number = Column(String(100), unique=True, nullable=False)
    expiry_date = Column(Date, nullable=False)
    
    # Khóa ngoại liên kết tới Patient
    # Đặt unique=True để đảm bảo tính độc bản (1 bệnh nhân - 1 bảo hiểm)
    patient_id = Column(Integer, ForeignKey("patients.id", ondelete="CASCADE"), unique=True, nullable=False)

    # Khớp nối quan hệ 1-1 về phía Patient
    patient = relationship("Patient", back_populates="insurance")


# ==========================================================
# THỰC THỂ 4: Medication (Thuốc điều trị) - Phía N trong N-N
# ==========================================================
class Medication(Base):
    __tablename__ = "medications"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False)

    # Mối quan hệ N-N: Một loại thuốc được kê cho Nhiều Bệnh nhân
    patients = relationship(
        "Patient", 
        secondary=patient_medication, 
        back_populates="medications"
    )