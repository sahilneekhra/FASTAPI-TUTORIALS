from fastapi import FastAPI, Path, HTTPException, Query
import json

app = FastAPI()

def load_data():
    with open('patients.json','r')  as f:
        data = json.load(f)
    return data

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

