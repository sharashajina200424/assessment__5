from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from models.schema import Patient,Visit,Prescription,Insurance,Prompt
from database.db import get_db
from models.table_schema import PatientDb,PatientVisitDb,PrescriptionDb,InsuranceDb
from services.rag import healthcare_rag_pipeline

router = APIRouter()

@router.post("/add_patient")
def add_patient(data: Patient, db: Session = Depends(get_db)):
    db.add(PatientDb(**data.dict()))
    db.commit()
    return {"message": "Patient Added"}

@router.post("/visit")
def add_visit(data: Visit, db: Session = Depends(get_db)):
    db.add(PatientVisitDb(**data.dict()))
    db.commit()
    return {"message": "Visit Entered"}

@router.post("/prescription")
def prescription(data: Prescription, db: Session = Depends(get_db)):
    db.add(PrescriptionDb(**data.dict()))
    db.commit()
    return {"message": "Prescription Added"}

@router.post("/insurance")
def add_insurance(data: Insurance, db: Session = Depends(get_db)):
    db.add(InsuranceDb(**data.dict()))
    db.commit()
    return {"message": "Insurance added"}

@router.get("/patient/{patient_id}")
def get_patient(patient_id: str, db: Session = Depends(get_db)):
    patient = db.query(PatientDb).filter(PatientDb.patient_id == patient_id).first()
    if patient:
        return {
            "patient_id": patient.patient_id,
            "name": patient.name,
            "age": patient.age
        }
@router.post("/ask")
def ask_query(req: Prompt, db: Session = Depends(get_db)):
    return {"answer": healthcare_rag_pipeline(db, req.query)}

