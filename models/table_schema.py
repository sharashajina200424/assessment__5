from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import declarative_base
from pydantic import BaseModel
Base = declarative_base()
class PatientDb(Base):
    __tablename__ ="patients"
    patient_id = Column(String, primary_key=True)
    name = Column(String)
    age = Column(Integer)

class PatientVisitDb(Base):
    __tablename__="patient_visit"
    id = Column(Integer, primary_key=True, autoincrement=True)
    patient_id = Column(String, ForeignKey("patients.patient_id"))
    visit_date = Column(String)

class PrescriptionDb(Base):
    __tablename__="prescriptions"
    id = Column(Integer, primary_key=True, autoincrement=True)
    patient_id = Column(String, ForeignKey("patients.patient_id"))
    medicine = Column(String)
    dosage = Column(String)

class InsuranceDb(Base):
    __tablename__ = "insurance"
    id = Column(Integer, primary_key=True, autoincrement=True)
    patient_id = Column(String, ForeignKey("patients.patient_id"))
    plan_name = Column(String)
    coverage_status = Column(String)
