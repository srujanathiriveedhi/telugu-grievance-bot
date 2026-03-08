import json
import re
from mistralai import Mistral
from backend.config import MISTRAL_API_KEY, MODEL_NAME
from backend.tools.classify_tool import load_departments

client = Mistral(api_key=MISTRAL_API_KEY)

async def run_classification_agent(
    grievance_text: str,
    clarification_answer: str = None
) -> dict:

    departments = load_departments()
    dept_list   = "\n".join(
        [f"{d['id']}. {d['name']} ({d['telugu']})" for d in departments]
    )

    context = ""
    if clarification_answer:
        context = f"\nAdditional context from citizen: {clarification_answer}"

    prompt = f"""You are a Telugu grievance classification agent.

Grievance: {grievance_text}{context}

Departments:
{dept_list}

Instructions:
1. Read the grievance carefully
2. Select the single most relevant department
3. Verify your choice — could it belong to another department?
4. If confident, return JSON with needs_clarification as false
5. If genuinely ambiguous, set needs_clarification to true

Return ONLY a valid JSON object. No explanation, no markdown, no extra text.

If confident:
{{
  "department_id": <int>,
  "department_name": "<string>",
  "confidence": <float 0-1>,
  "reasoning": "<one sentence>",
  "needs_clarification": false,
  "clarification_question": null
}}

If ambiguous:
{{
  "department_id": null,
  "department_name": null,
  "confidence": 0.0,
  "reasoning": "<why ambiguous>",
  "needs_clarification": true,
  "clarification_question": "<one question in Telugu>"
}}"""

    log = []

    try:
        response = client.chat.complete(
            model=MODEL_NAME,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=400
        )

        raw = response.choices[0].message.content.strip()
        print(f"[CLASSIFICATION] RAW RESPONSE: {raw}")

        # Extract JSON from anywhere in the response
        json_match = re.search(r'\{.*\}', raw, re.DOTALL)
        if not json_match:
            raise ValueError(f"No JSON found in response: {raw}")

        result = json.loads(json_match.group())
        log.append({"step": "classify_and_verify", "result": result})

        # Clarification needed
        if result.get("needs_clarification"):
            return {
                "department_id":        None,
                "department_name":      None,
                "log":                  log,
                "escalated":            False,
                "clarification_needed": True,
                "question":             result.get("clarification_question", "మీ సమస్య గురించి మరింత వివరించగలరా?")
            }

        # Low confidence — escalate
        if not result.get("department_id") or result.get("confidence", 0) < 0.5:
            return {
                "department_id":     None,
                "department_name":   None,
                "log":               log,
                "escalated":         True,
                "escalation_reason": f"Low confidence: {result.get('confidence')} — {result.get('reasoning')}"
            }

        return {
            "department_id":   result["department_id"],
            "department_name": result["department_name"],
            "log":             log,
            "escalated":       False
        }

    except json.JSONDecodeError as e:
        log.append({"step": "json_error", "error": str(e), "raw": raw})
        print(f"[CLASSIFICATION] JSON ERROR: {e} | RAW: {raw}")
        return {
            "department_id":     None,
            "department_name":   None,
            "log":               log,
            "escalated":         True,
            "escalation_reason": f"JSON parse error: {str(e)}"
        }

    except Exception as e:
        log.append({"step": "error", "error": str(e)})
        print(f"[CLASSIFICATION] ERROR: {e}")
        return {
            "department_id":     None,
            "department_name":   None,
            "log":               log,
            "escalated":         True,
            "escalation_reason": str(e)
        }