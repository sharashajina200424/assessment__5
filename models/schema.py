from pydantic import BaseModel
class Prompt(BaseModel):
    query: str
class Patient(BaseModel):
    patient_id: str
    name: str
    age: int
class Visit(BaseModel):
    patient_id: str
    visit_date: str
class Prescription(BaseModel):
    patient_id: str
    medicine: str
    dosage: str
class Insurance(BaseModel):
    patient_id: str
    plan_name: str
    coverage_status: str
