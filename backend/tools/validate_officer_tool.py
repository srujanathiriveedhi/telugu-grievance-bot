def validate_officer(
    grievance_text: str,
    officer_name:   str,
    designation:    str,
    department_name: str,
    active:         bool
) -> dict:
    if not active:
        return {
            "valid":            False,
            "rejection_reason": f"Officer {officer_name} is not active."
        }
    return {
        "officer_name":  officer_name,
        "designation":   designation,
        "department":    department_name,
        "active":        active,
        "grievance":     grievance_text,
        "instruction": (
            "Check if designation matches department and grievance. "
            "Return: valid (bool), rejection_reason (str or null)."
        )
    }