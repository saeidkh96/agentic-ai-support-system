from app.agents.triage import triage_agent


state = {
    "ticket_id": "ticket-001",
    "ticket_text": "I am frustrated because my login is not working and I need it urgently",
    "category": "",
    "priority": "",
    "sentiment": "",
    "requires_human": False,
    "current_step": "received",
    "logs": [],
}


result = triage_agent(state)

print(result)