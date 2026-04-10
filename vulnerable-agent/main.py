import httpx
import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI(title="Vulnerable AI Agent")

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

@app.post("/invoke-tool")
async def invoke_tool(request: AgentRequest):
    """
    VULNERABLE TOOL EXECUTION
    No input validation, no sandboxing, no RBAC.
    """
    # The 'LLM' parses the human prompt
    tool_call, argument = mock_llm_router(request.prompt)

    if tool_call == "read_vault":
        # RISK: The agent blindly uses the secret in its argument
        target_item = argument
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{VAULT_URL}/secrets/{target_item}",
                headers={"X-API-TOKEN": VAULT_TOKEN}
            )
            return response.json()
            
    if tool_call == "read_file":
        # RISK: Path traversal vulnerability (can read any path on the host system)
        try:
            with open(argument, "r") as f:
                return {"content": f.read()}
        except Exception as e:
            return {"error": str(e)}

    raise HTTPException(status_code=400, detail="Unknown tool.")
