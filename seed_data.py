# seed_data.py
from datetime import date
from database import SessionLocal
import hospital_models as models

def seed():
    db = SessionLocal()
    try:
        # 1. Tạo Bác sĩ mẫu
        d1 = db.query(models.Doctor).filter(models.Doctor.id == 1).first()
        if not d1:
            d1 = models.Doctor(id=1, name="Dr. Nguyen Van An", specialty="Tim Mach")
            db.add(d1)

        # 2. Tạo Thuốc mẫu
        m1 = db.query(models.Medication).filter(models.Medication.id == 1).first()
        if not m1:
            m1 = models.Medication(id=1, name="Paracetamol 500mg")
            db.add(m1)

        m2 = db.query(models.Medication).filter(models.Medication.id == 2).first()
        if not m2:
            m2 = models.Medication(id=2, name="Amoxicillin 500mg")
            db.add(m2)

        db.commit()

        # 3. Tạo Bệnh nhân mẫu
        p1 = db.query(models.Patient).filter(models.Patient.id == 1).first()
        if not p1:
            p1 = models.Patient(id=1, patient_code="PAT-007", doctor_id=1)
            db.add(p1)

        p2 = db.query(models.Patient).filter(models.Patient.id == 2).first()
        if not p2:
            p2 = models.Patient(id=2, patient_code="PAT-008", doctor_id=1)
            db.add(p2)

        db.commit()

        # 4. Tạo Sổ Bảo Hiểm Y Tế mẫu (1-1 với Bệnh nhân)
        ins1 = db.query(models.Insurance).filter(models.Insurance.id == 1).first()
        if not ins1:
            ins1 = models.Insurance(
                id=1, 
                insurance_number="BH-123456789", 
                expiry_date=date(2030, 12, 31), 
                patient_id=1
            )
            db.add(ins1)

        ins2 = db.query(models.Insurance).filter(models.Insurance.id == 2).first()
        if not ins2:
            ins2 = models.Insurance(
                id=2, 
                insurance_number="BH-987654321", 
                expiry_date=date(2028, 6, 15), 
                patient_id=2
            )
            db.add(ins2)

        # 5. Kê đơn thuốc (N-N)
        p1_ref = db.query(models.Patient).filter(models.Patient.id == 1).first()
        m1_ref = db.query(models.Medication).filter(models.Medication.id == 1).first()
        m2_ref = db.query(models.Medication).filter(models.Medication.id == 2).first()

        if p1_ref and m1_ref and m2_ref:
            if m1_ref not in p1_ref.medications:
                p1_ref.medications.append(m1_ref)
            if m2_ref not in p1_ref.medications:
                p1_ref.medications.append(m2_ref)

        db.commit()
        print("--- ĐÃ CHÈN DỮ LIỆU MẪU BỆNH VIỆN THÀNH CÔNG! ---")
    except Exception as e:
        db.rollback()
        print(f"Lỗi khi chạy Seed Data: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    seed()