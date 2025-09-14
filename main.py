from fastapi import FastAPI, Path, HTTPException, Query
import json
from pydantic import BaseModel, Field, computed_field
from typing import Annotated, Literal, Optional
from fastapi.responses import JSONResponse

app = FastAPI()

class Patient(BaseModel):

    id: Annotated[str, Field(...,description = 'Id of patient', example="P001")]
    name: Annotated[str, Field(...,description = 'Name of the patient')]
    city: Annotated[str, Field(...,description = 'city where patient is living')]
    age: Annotated[int, Field(...,description = 'age of patient')]
    gender: Annotated[Literal['male','female','others'], Field(...,description = 'gender of the patient')]
    height: Annotated[float, Field(...,description ='Height of the patient in meters', gt=0)]
    weight: Annotated[float, Field(...,description ='Weight of the patient in meters', gt=0)]


    @computed_field
    @property
    def bmi(self) -> float:
        bmi = round(self.weight/(self.height**2),2)
        return bmi

    @computed_field
    @property
    def verdict(self) -> str:
        if self.bmi<18.5:
            return 'Underweight'
        elif self.bmi<25:
            return 'Normal'
        elif self.bmi < 30:
            return 'Normal'
        else:
            return 'Obese'
    
class PatientUpdate(BaseModel):

    name: Annotated[Optional[str], Field(default=None)]
    city: Annotated[Optional[str], Field(default=None)]
    age: Annotated[Optional[int], Field(default=None,gt=0)]
    gender: Annotated[Optional[Literal['male','female','others']], Field(default=None)]
    height: Annotated[Optional[float], Field(default=None,gt=0)]
    weight: Annotated[Optional[float], Field(default=None,gt=0)]



def load_data():
    with open('patients.json','r')  as f:
        data = json.load(f)
    return data

def save_Data(data):
    with open('patients.json','w') as f:
        json.dump(data,f)

@app.get("/")
def read_root():
    # return {"message": "Hello, World!"}
    return {"message": "Patient Management  System API"}


@app.get("/about")
def read_about():
    return {"message": "About page for the FastAPI tutorial"}

@app.get("/view")
def view():
    data = load_data()
    return data

@app.get("/patient/{patient_id}")
def view_patient(patient_id: str = Path(...,description= "Id of the Patient in DB", example="P001")):
    data = load_data()
    if patient_id in data:
        return data[patient_id]
    else:
        raise HTTPException(status_code= 404, detail="patient not found")
        # return { "message": "patient doesn't exist"}
    

@app.get("/sort")
def sort_patients(sortBy: str = Query(...,description="sort on the basis of height, weight, or BMI"), orderBy: str = Query('asc',description="asc or desc order")):
    
    validate_fields = ['height', 'weight', 'bmi']
    if sortBy.lower() not in validate_fields:
        raise HTTPException(status_code= 400, detail="wrong sortBy value") 
    if orderBy.lower() not in ['asc','desc']:
        raise HTTPException(status_code=400, detail='wrong orderBy value')
    
    data = load_data()

    sort_order = True if orderBy=='desc' else False

    sorted_data = sorted(data.values(),key=lambda x:x.get(sortBy,0),reverse= sort_order)
    return sorted_data


@app.post('/create')
def create_patient(patient: Patient):
    # load the data
    data = load_data()

    #check if patient already exist
    if patient.id in data:
        raise HTTPException(status_code=400,detail=' data already exist in database')

    # if not then add ne wpatient
    data[patient.id] = patient.model_dump(exclude=['id'])
    save_Data(data)
    
    return JSONResponse(status_code=201, content={'message':'New patient has added'})

@app.put('/edit/{patient_id}')
def update_patient(patient_id : str, request_body:PatientUpdate):

    data = load_data()

    if patient_id not in data:
        raise HTTPException(status_code= 404, detail="Patient not found")
    
    existing_patient_info = data[patient_id]

    dict_of_updatd_fields = request_body.model_dump(exclude_unset=True)

    for key,value in dict_of_updatd_fields.items():
        existing_patient_info[key] = value
    

    existing_patient_info['id'] = patient_id
    patient_pydantic_object = Patient(**existing_patient_info)

    existing_patient_info=patient_pydantic_object.model_dump(exclude=['id'])

    data[patient_id] = existing_patient_info

    save_Data(data)

    return JSONResponse(status_code=200, content={'message':'patient data updated'})



@app.delete('/delete/{patient_id}')
def remove_patient(patient_id : str):
    data = load_data()

    try:
        del data[patient_id]
    except KeyError:
        raise HTTPException(status_code=404, detail = "key not found")            

    save_Data(data)

    return JSONResponse(status_code=200, content={'message' : 'record deleted'})

    