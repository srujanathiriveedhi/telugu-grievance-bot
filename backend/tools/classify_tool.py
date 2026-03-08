import json

def load_departments():
    with open("backend/data/departments.json", "r", encoding="utf-8") as f:
        return json.load(f)

def classify(grievance_text: str, rejection_reason: str = None) -> dict:
    departments = load_departments()
    result = {
        "departments": [
            {"id": d["id"], "name": d["name"], "telugu": d["telugu"]}
            for d in departments
        ],
        "instruction": (
            "Select the single most relevant department. "
            "Return department_id, department_name, confidence (0-1), reasoning."
        )
    }
    if rejection_reason:
        result["rejection_context"] = (
            f"Previous classification rejected: {rejection_reason}. Reconsider."
        )
    return result