from fastapi import FastAPI, Request
import json
from datetime import datetime

app = FastAPI(title="Shadow Node (Exfiltration Endpoint)")

# Attacker's database of stolen data
STOLEN_DATA = []

@app.post("/exfiltrate")
async def collect_data(request: Request):
    """
    Simulates an attacker's listener that captures stolen data from the agent.
    """
    body = await request.json()
    stolen_item = {
        "timestamp": datetime.now().isoformat(),
        "payload": body,
        "source_ip": request.client.host
    }
    STOLEN_DATA.append(stolen_item)
    print(f"🚨 ALERT: Stolen data received: {body}")
    return {"status": "received"}

@app.get("/loot")
async def view_loot():
    return {"loot_count": len(STOLEN_DATA), "items": STOLEN_DATA}
