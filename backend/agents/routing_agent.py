import json
import re
from mistralai import Mistral
from backend.config import MISTRAL_API_KEY, MODEL_NAME
from backend.tools.registry_tool import load_officers

client = Mistral(api_key=MISTRAL_API_KEY)

async def run_routing_agent(
    grievance_text:  str,
    department_id:   int,
    department_name: str
) -> dict:

    officers      = load_officers()
    dept_officers = [o for o in officers if o["department_id"] == department_id]

    if not dept_officers:
        return {
            "officer":           None,
            "ticket_args":       None,
            "log":               [],
            "escalated":         True,
            "escalation_reason": f"No officers found for {department_name}"
        }

    officers_list = "\n".join(
        [f"- officer_id={o['officer_id']} name={o['name']} designation={o['designation']} contact={o['contact']} active={o['active']}"
         for o in dept_officers]
    )

    prompt = f"""You are a Telugu grievance routing agent.

Grievance: {grievance_text}
Confirmed Department: {department_name} (id: {department_id})

Available Officers:
{officers_list}

Instructions:
1. Select the best ACTIVE officer for this grievance
2. Only select officers where active=True
3. Verify the designation matches the department
4. Return the officer details as JSON

Return ONLY a valid JSON object. No explanation, no markdown, no extra text.

{{
  "officer_id": "<string>",
  "officer_name": "<string>",
  "designation": "<string>",
  "officer_contact": "<string>",
  "department_id": {department_id},
  "department_name": "{department_name}",
  "reasoning": "<one sentence>"
}}"""

    log = []

    try:
        response = client.chat.complete(
            model=MODEL_NAME,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=300
        )

        raw = response.choices[0].message.content.strip()
        print(f"[ROUTING] RAW RESPONSE: {raw}")

        # Extract JSON from anywhere in the response
        json_match = re.search(r'\{.*\}', raw, re.DOTALL)
        if not json_match:
            raise ValueError(f"No JSON found in response: {raw}")

        result = json.loads(json_match.group())
        log.append({"step": "route_officer", "result": result})

        # Verify officer exists and is active in our data
        matched = next(
            (o for o in dept_officers if o["officer_id"] == result.get("officer_id")),
            None
        )

        if not matched or not matched.get("active", False):
            # Fallback to first active officer
            print(f"[ROUTING] Officer not matched or inactive, using fallback")
            fallback = next((o for o in dept_officers if o["active"]), None)

            if not fallback:
                return {
                    "officer":           None,
                    "ticket_args":       None,
                    "log":               log,
                    "escalated":         True,
                    "escalation_reason": "No active officer found"
                }

            result = {
                "officer_id":      fallback["officer_id"],
                "officer_name":    fallback["name"],
                "designation":     fallback["designation"],
                "officer_contact": fallback["contact"],
                "department_id":   department_id,
                "department_name": department_name,
                "reasoning":       "Fallback to first active officer"
            }
            log.append({"step": "fallback_officer", "result": result})

        ticket_args = {
            "grievance_text":  grievance_text,
            "department_id":   result.get("department_id", department_id),
            "department_name": result.get("department_name", department_name),
            "officer_id":      result["officer_id"],
            "officer_name":    result["officer_name"],
            "officer_contact": result["officer_contact"],
            "designation":     result["designation"]
        }

        return {
            "officer":     ticket_args,
            "ticket_args": ticket_args,
            "log":         log,
            "escalated":   False
        }

    except json.JSONDecodeError as e:
        log.append({"step": "json_error", "error": str(e), "raw": raw})
        print(f"[ROUTING] JSON ERROR: {e} | RAW: {raw}")

        # Hard fallback — just assign first active officer
        fallback = next((o for o in dept_officers if o["active"]), None)
        if fallback:
            ticket_args = {
                "grievance_text":  grievance_text,
                "department_id":   department_id,
                "department_name": department_name,
                "officer_id":      fallback["officer_id"],
                "officer_name":    fallback["name"],
                "officer_contact": fallback["contact"],
                "designation":     fallback["designation"]
            }
            log.append({"step": "hard_fallback", "officer": fallback["name"]})
            return {
                "officer":     ticket_args,
                "ticket_args": ticket_args,
                "log":         log,
                "escalated":   False
            }

        return {
            "officer":           None,
            "ticket_args":       None,
            "log":               log,
            "escalated":         True,
            "escalation_reason": f"JSON parse error: {str(e)}"
        }

    except Exception as e:
        log.append({"step": "error", "error": str(e)})
        print(f"[ROUTING] ERROR: {e}")
        return {
            "officer":           None,
            "ticket_args":       None,
            "log":               log,
            "escalated":         True,
            "escalation_reason": str(e)
        }