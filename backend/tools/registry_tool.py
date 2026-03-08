import json

def load_officers():
    with open("backend/data/officers.json", "r", encoding="utf-8") as f:
        return json.load(f)

def lookup_officer(department_id: int) -> dict:
    officers = load_officers()
    matched  = [o for o in officers if o["department_id"] == department_id]
    if not matched:
        return {"status": "not_found", "message": f"No officer for dept {department_id}"}
    return {"status": "found", "officer": matched[0]}