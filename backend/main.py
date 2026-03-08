import uuid
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from backend.database.db import init_db, get_db
from backend.database.models import Ticket
from backend.agents.classification_agent import run_classification_agent
from backend.agents.routing_agent import run_routing_agent

app = FastAPI(title="Telugu Grievance Agentic Bot")

app.mount("/static", StaticFiles(directory="frontend"), name="static")

@app.get("/")
async def serve_ui():
    return FileResponse("frontend/index.html")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)

@app.on_event("startup")
async def startup():
    await init_db()

class GrievanceRequest(BaseModel):
    grievance_text: str

class ClarificationRequest(BaseModel):
    session_id:     str
    grievance_text: str
    clarification:  str

pending: dict = {}

@app.post("/submit")
async def submit_grievance(
    req: GrievanceRequest,
    db: AsyncSession = Depends(get_db)
):
    session_id = str(uuid.uuid4())
    full_log   = []

    classification = await run_classification_agent(req.grievance_text)
    full_log.extend(classification.get("log", []))

    if classification.get("clarification_needed"):
        pending[session_id] = {"grievance_text": req.grievance_text}
        return {
            "status":     "clarification_needed",
            "session_id": session_id,
            "question":   classification["question"]
        }

    if classification["escalated"]:
        ticket = Ticket(
            id=session_id, grievance_text=req.grievance_text,
            status="escalated", agent_log=full_log
        )
        db.add(ticket)
        await db.commit()
        return {"status": "escalated", "session_id": session_id,
                "message": "ఈ ఫిర్యాదు మానవ సమీక్షకు పంపబడింది."}

    routing = await run_routing_agent(
        req.grievance_text,
        classification["department_id"],
        classification["department_name"]
    )
    full_log.extend(routing.get("log", []))

    if routing["escalated"]:
        ticket = Ticket(
            id=session_id, grievance_text=req.grievance_text,
            department_id=classification["department_id"],
            department_name=classification["department_name"],
            status="escalated", agent_log=full_log
        )
        db.add(ticket)
        await db.commit()
        return {"status": "escalated", "session_id": session_id,
                "message": "అధికారిని కనుగొనడం సాధ్యం కాలేదు."}

    t = routing["ticket_args"]
    ticket = Ticket(
        id=session_id,
        grievance_text=req.grievance_text,
        department_id=t["department_id"],
        department_name=t["department_name"],
        officer_id=t["officer_id"],
        officer_name=t["officer_name"],
        officer_contact=t["officer_contact"],
        designation=t["designation"],
        status="open",
        agent_log=full_log
    )
    db.add(ticket)
    await db.commit()

    return {
        "status":          "success",
        "ticket_id":       session_id,
        "department":      t["department_name"],
        "officer_name":    t["officer_name"],
        "officer_contact": t["officer_contact"],
        "designation":     t["designation"],
        "log":             full_log
    }


@app.post("/clarify")
async def submit_clarification(
    req: ClarificationRequest,
    db: AsyncSession = Depends(get_db)
):
    if req.session_id not in pending:
        raise HTTPException(status_code=404, detail="Session not found")

    grievance_text = pending.pop(req.session_id)["grievance_text"]

    classification = await run_classification_agent(
        grievance_text,
        clarification_answer=req.clarification
    )

    if classification["escalated"]:
        return {"status": "escalated",
                "message": "ఈ ఫిర్యాదు మానవ సమీక్షకు పంపబడింది."}

    routing = await run_routing_agent(
        grievance_text,
        classification["department_id"],
        classification["department_name"]
    )

    if routing["escalated"]:
        return {"status": "escalated",
                "message": "అధికారిని కనుగొనడం సాధ్యం కాలేదు."}

    t = routing["ticket_args"]
    ticket = Ticket(
        id=req.session_id,
        grievance_text=grievance_text,
        department_id=t["department_id"],
        department_name=t["department_name"],
        officer_id=t["officer_id"],
        officer_name=t["officer_name"],
        officer_contact=t["officer_contact"],
        designation=t["designation"],
        status="open",
        agent_log=classification.get("log", []) + routing.get("log", [])
    )
    db.add(ticket)
    await db.commit()

    return {
        "status":          "success",
        "ticket_id":       req.session_id,
        "department":      t["department_name"],
        "officer_name":    t["officer_name"],
        "officer_contact": t["officer_contact"],
        "designation":     t["designation"]
    }


@app.get("/tickets")
async def get_all_tickets(db: AsyncSession = Depends(get_db)):
    result  = await db.execute(select(Ticket).order_by(Ticket.created_at.desc()))
    tickets = result.scalars().all()
    return [
        {
            "ticket_id":      t.id,
            "grievance_text": t.grievance_text,
            "department":     t.department_name,
            "officer_name":   t.officer_name,
            "status":         t.status,
            "created_at":     str(t.created_at)
        }
        for t in tickets
    ]


@app.get("/tickets/{ticket_id}")
async def get_ticket(ticket_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Ticket).where(Ticket.id == ticket_id))
    ticket = result.scalar_one_or_none()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return {
        "ticket_id":       ticket.id,
        "grievance_text":  ticket.grievance_text,
        "department":      ticket.department_name,
        "officer_name":    ticket.officer_name,
        "officer_contact": ticket.officer_contact,
        "designation":     ticket.designation,
        "status":          ticket.status,
        "agent_log":       ticket.agent_log,
        "created_at":      str(ticket.created_at)
    }