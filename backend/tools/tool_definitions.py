CLASSIFICATION_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "classify",
            "description": (
                "Classify the Telugu grievance into one of 15 departments. "
                "Call this first. Include rejection_reason if retrying."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "grievance_text":  { "type": "string" },
                    "rejection_reason": { "type": "string" }
                },
                "required": ["grievance_text"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "verify_classification",
            "description": (
                "Adversarially verify the classification. "
                "Always call after classify. Look for reasons it could be WRONG."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "grievance_text":  { "type": "string" },
                    "department_name": { "type": "string" }
                },
                "required": ["grievance_text", "department_name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "ask_clarification",
            "description": (
                "When classification cannot converge after retries, "
                "ask citizen one targeted Telugu question."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "question": { "type": "string" }
                },
                "required": ["question"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "escalate_classification",
            "description": "Call when classification loop cannot converge. Flags for human.",
            "parameters": {
                "type": "object",
                "properties": {
                    "reason": { "type": "string" }
                },
                "required": ["reason"]
            }
        }
    }
]

ROUTING_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "lookup_officer",
            "description": "Look up designated officer for a confirmed department.",
            "parameters": {
                "type": "object",
                "properties": {
                    "department_id": { "type": "integer" }
                },
                "required": ["department_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "validate_officer",
            "description": (
                "Validate officer is correct match for this grievance. "
                "Always call after lookup_officer."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "grievance_text":  { "type": "string" },
                    "officer_name":    { "type": "string" },
                    "designation":     { "type": "string" },
                    "department_name": { "type": "string" },
                    "active":          { "type": "boolean" }
                },
                "required": [
                    "grievance_text", "officer_name",
                    "designation", "department_name", "active"
                ]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "escalate_routing",
            "description": "Call when no valid officer found after retries.",
            "parameters": {
                "type": "object",
                "properties": {
                    "reason": { "type": "string" }
                },
                "required": ["reason"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "create_ticket",
            "description": (
                "Call ONLY after classification and routing are both confirmed. "
                "Creates and saves the final ticket."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "grievance_text":  { "type": "string" },
                    "department_id":   { "type": "integer" },
                    "department_name": { "type": "string" },
                    "officer_id":      { "type": "string" },
                    "officer_name":    { "type": "string" },
                    "officer_contact": { "type": "string" },
                    "designation":     { "type": "string" }
                },
                "required": [
                    "grievance_text", "department_id", "department_name",
                    "officer_id", "officer_name", "officer_contact", "designation"
                ]
            }
        }
    }
]