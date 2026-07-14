from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session, joinedload
from database import engine, Base, get_db
import hospital_models as models
import schemas

app = FastAPI(title="Hospital EHR Management System API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def startup_event():
    try:
        models.Base.metadata.create_all(bind=engine)
        print("--- ĐÃ KHỞI TẠO CÁC BẢNG TRONG MYSQL THÀNH CÔNG! ---")
    except Exception as e:
        print(f"Lỗi tạo bảng: {e}")

@app.get("/")
def root():
    return {"status": "Success", "message": "Hệ thống quản lý Bệnh án đang hoạt động!"}

@app.post("/doctors", response_model=schemas.DoctorResponse, status_code=status.HTTP_201_CREATED, tags=["Doctor"])
def create_doctor(doctor_data: schemas.DoctorCreate, db: Session = Depends(get_db)):
    db_doctor = models.Doctor(**doctor_data.model_dump())
    db.add(db_doctor)
    db.commit()
    db.refresh(db_doctor)
    return db_doctor

@app.post("/patients", response_model=schemas.PatientResponse, status_code=status.HTTP_201_CREATED, tags=["Patient"])
def create_patient(patient_data: schemas.PatientCreate, db: Session = Depends(get_db)):
    doctor = db.query(models.Doctor).filter(models.Doctor.id == patient_data.doctor_id).first()
    if not doctor:
        raise HTTPException(status_code=404, detail="Không tìm thấy bác sĩ điều trị!")
    
    existing = db.query(models.Patient).filter(models.Patient.patient_code == patient_data.patient_code).first()
    if existing:
        raise HTTPException(status_code=400, detail="Mã bệnh nhân đã tồn tại trên hệ thống!")

    db_patient = models.Patient(**patient_data.model_dump())
    db.add(db_patient)
    db.commit()
    db.refresh(db_patient)
    return db_patient

@app.post("/insurances", response_model=schemas.InsuranceResponse, status_code=status.HTTP_201_CREATED, tags=["Insurance"])
def create_insurance(insurance_data: schemas.InsuranceCreate, db: Session = Depends(get_db)):
    patient = db.query(models.Patient).filter(models.Patient.id == insurance_data.patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Không tìm thấy bệnh nhân tương ứng!")

    existing = db.query(models.Insurance).filter(models.Insurance.patient_id == insurance_data.patient_id).first()
    if existing:
        raise HTTPException(status_code=400, detail="Bệnh nhân này đã có sổ bảo hiểm y tế trên hệ thống!")

    db_insurance = models.Insurance(**insurance_data.model_dump())
    db.add(db_insurance)
    db.commit()
    db.refresh(db_insurance)
    return db_insurance

@app.post("/medications", response_model=schemas.MedicationResponse, status_code=status.HTTP_201_CREATED, tags=["Medication"])
def create_medication(med_data: schemas.MedicationCreate, db: Session = Depends(get_db)):
    existing = db.query(models.Medication).filter(models.Medication.name == med_data.name).first()
    if existing:
        raise HTTPException(status_code=400, detail="Tên loại thuốc này đã tồn tại trong danh mục!")

    db_med = models.Medication(**med_data.model_dump())
    db.add(db_med)
    db.commit()
    db.refresh(db_med)
    return db_med

@app.post("/patients/{patient_id}/prescribe-medication/{medication_id}", tags=["Medical Operations"])
def prescribe_medication(patient_id: int, medication_id: int, db: Session = Depends(get_db)):
    patient = db.query(models.Patient).filter(models.Patient.id == patient_id).first()
    medication = db.query(models.Medication).filter(models.Medication.id == medication_id).first()

    if not patient:
        raise HTTPException(status_code=404, detail="Không tìm thấy bệnh nhân!")
    if not medication:
        raise HTTPException(status_code=404, detail="Không tìm thấy thuốc điều trị!")

    if medication in patient.medications:
        return {"message": f"Bệnh nhân đã được kê thuốc {medication.name} từ trước!"}

    patient.medications.append(medication)
    db.commit()
    return {"message": f"Kê đơn thành công thuốc {medication.name} cho bệnh nhân {patient.patient_code}."}

@app.get("/patients/{patient_id}/ehr-record", response_model=schemas.PatientDetailResponse, tags=["Medical Operations"])
def get_patient_ehr_record(patient_id: int, db: Session = Depends(get_db)):
    patient = db.query(models.Patient).options(
        joinedload(models.Patient.doctor),
        joinedload(models.Patient.insurance),
        joinedload(models.Patient.medications)
    ).filter(models.Patient.id == patient_id).first()

    if not patient:
        raise HTTPException(status_code=404, detail="Không tìm thấy bệnh nhân yêu cầu!")
    return patient