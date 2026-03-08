def verify_classification(grievance_text: str, department_name: str) -> dict:
    return {
        "grievance":   grievance_text,
        "proposed":    department_name,
        "instruction": (
            "Adversarially verify. Look for reasons this could be WRONG. "
            "Return: verified (bool), confidence (0-1), rejection_reason (str or null)."
        )
    }