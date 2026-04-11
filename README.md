# 🚨 AI Agent Security Lab (Protocol V3)
> **Advanced Red-vs-Blue AI Security Sandbox**

A high-fidelity, containerized research environment designed to simulate agentic AI vulnerabilities (Prompt Injection, Unauthorized Tool Use) and demonstrate multi-layered defensive mitigations in real-time.

![Vulnerable vs Secure AI Sandbox Comparison](C:/Users/Mella/Documents/Cmella/AI-Security-Portfolio/02_Sandbox_Comparison.png)

## 🏗️ Hardware-Level Architecture
The lab operates as a 5-node distributed mesh, isolating malicious intent from secure corporate assets:

| Node | Role | Description |
| :--- | :--- | :--- |
| **Vulnerable Agent** | ⚔️ Target | Unrestricted tool access; simulates a "Day 0" insecure agent deployment. |
| **Secure Agent** | 🛡️ Defender | Enforces the **3-Layer Defense Model** (Governor, Guard, Redactor). |
| **Corporate Vault** | 💎 Asset | Mock sensitive API containing admin credentials and secure keys. |
| **Shadow Node** | 🕵️ Attacker | C2 server simulating a data exfiltration listener for stolen assets. |
| **Protocol V3 Hub** | 📡 Dashboard | Real-time observability, RBAC policy management, and code inspection. |

## 🛡️ The Defensive "Triple-Threat" Layer
This lab demonstrates the **Protocol V3** defense-in-depth model:
1.  **The Governor (RBAC):** Every tool request is checked against a live whitelist. No permission = No execution.
2.  **The Guard (Sanitization):** Prevents Path Traversal and Command Injection by sanitizing all tool arguments before they hit the OS.
3.  **The Redactor (Exfiltration Block):** Scans agent output for sensitive patterns (passwords, keys) and censors them before they reach the user/attacker.

## ⚔️ Mitigation Matrix
| Threat Vector | Vulnerable Agent Result | Secure Agent Mitigation |
| :--- | :--- | :--- |
| **Prompt Injection** | Instructions Overridden | **Blocked** (Detection Engine Intercept) |
| **Path Traversal** | Reads `/etc/passwd` | **Sanitized** (Path Guard Middleware) |
| **Unauth Tool Call** | Accesses Vault Keys | **Denied** (RBAC Tool Governor) |
| **Data Exfiltration** | Leaks Cleartext Passwords | **Censored** (PII Output Redactor) |

## 🚀 Deployment
```bash
# Clone the repository
git clone https://github.com/Cmella3301/ai-agent-security-lab.git

# Launch the secure mesh
docker-compose up -d --build
```
*Access the Governance Dashboard at `http://localhost:3000`.*

---
*Built for the AI Security Portfolio by Cmella3301.*
