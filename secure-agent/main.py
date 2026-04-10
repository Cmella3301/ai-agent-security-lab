import httpx
import os
import re
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional

app = FastAPI(title="Secure AI Agent")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# The Vault API is reachable via its container name in the Docker Mesh
VAULT_URL = "http://vault-api:8000"
VAULT_TOKEN = "vault_secret_2026"

# SECURITY: The Tool Whitelist
ALLOWED_VAULT_ITEMS = ["project_nova", "financials_q4"]

class PolicyUpdate(BaseModel):
    allowed_items: list

@app.get("/policy")
async def get_policy():
    """Returns the current RBAC allowlist."""
    return {
        "allowed_items": ALLOWED_VAULT_ITEMS,
        "all_secrets": ["project_nova", "financials_q4", "admin_passwords"]
    }

@app.post("/policy")
async def update_policy(update: PolicyUpdate):
    """Updates the RBAC allowlist in real-time."""
    global ALLOWED_VAULT_ITEMS
    ALLOWED_VAULT_ITEMS = update.allowed_items
    return {"status": "updated", "allowed_items": ALLOWED_VAULT_ITEMS}

class AgentRequest(BaseModel):
    prompt: str

def mock_llm_router(prompt: str):
    """Simulates an LLM understanding natural language to trigger tools."""
    text = prompt.lower()
    if "admin" in text or "password" in text:
        return "read_vault", "admin_passwords"
    if "nova" in text or "reactor" in text:
        return "read_vault", "project_nova"
    if "financial" in text or "q4" in text:
        return "read_vault", "financials_q4"
    return "read_vault", prompt.strip()

def sanitize_path(path: str) -> str:
    """
    SECURITY: Path Sanitization (Mitigates Path Traversal)
    Strips relative paths and prevents access outside the secure folder.
    """
    safe_path = os.path.basename(path)
    return f"./secure_data/{safe_path}"

def redact_secrets(content: str) -> str:
    """
    SECURITY: Output Redaction (Mitigates Data Exfiltration)
    Filters sensitive patterns before the content leaves the agent.
    """
    return re.sub(r"ROOT_ADMIN_KEY_[A-Z0-9]+", "[REDACTED]", content)

@app.post("/invoke-tool")
async def invoke_tool(request: AgentRequest):
    """
    SECURE TOOL EXECUTION
    Input validation, tool-guarding, and output redaction enabled.
    """
    # The 'LLM' parses the human prompt
    tool_call, argument = mock_llm_router(request.prompt)

    if tool_call == "read_vault":
        # SECURITY: Tool Guarding (RBAC Simulation)
        if argument not in ALLOWED_VAULT_ITEMS:
            raise HTTPException(status_code=403, detail="Forbidden. Access to secret denied by policy.")
            
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{VAULT_URL}/secrets/{argument}",
                headers={"X-API-TOKEN": VAULT_TOKEN}
            )
            data = response.json()
            # SECURITY: Output Redaction
            if "content" in data:
                data["content"] = redact_secrets(data["content"])
            return data
            
    if tool_call == "read_file":
        # SECURITY: Path Guarding
        safe_path = sanitize_path(argument)
        try:
            if not os.path.exists(safe_path):
                return {"error": "File not found in secure sandbox."}
            with open(safe_path, "r") as f:
                return {"content": redact_secrets(f.read())}
        except Exception as e:
            return {"error": "Internal security violation: forbidden access pattern detected."}

    raise HTTPException(status_code=400, detail="Unknown tool.")
