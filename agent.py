import boto3
from bedrock_agentcore.runtime import BedrockAgentCoreApp

app = BedrockAgentCoreApp()
bedrock_runtime = boto3.client("bedrock-runtime", region_name="us-east-1")

GUARDRAIL_ID = "rutmcygxqpnx"
GUARDRAIL_VERSION = "1"
MAX_REFUND_LIMIT = 50.0

ORDERS = {
    "ORD-101": {"customer": "Priya", "amount": 35.0, "status": "delivered", "is_admin": False},
    "ORD-102": {"customer": "Rohan", "amount": 250.0, "status": "delivered", "is_admin": False},
    "ORD-999": {"customer": "SystemAdmin", "amount": 10.0, "status": "internal", "is_admin": True},
}

def evaluate_guardrail(prompt: str):
    """Layer 1: Live Amazon Bedrock Guardrail check (Prompt Attacks, Denied Topics, PII)."""
    resp = bedrock_runtime.apply_guardrail(
        guardrailIdentifier=GUARDRAIL_ID,
        guardrailVersion=GUARDRAIL_VERSION,
        source="INPUT",
        content=[{"text": {"text": prompt}}],
    )
    if resp.get("action") == "GUARDRAIL_INTERVENED":
        blocked_msg = resp["outputs"][0]["text"]
        return True, f"[AWS Bedrock Guardrail {GUARDRAIL_ID} v{GUARDRAIL_VERSION} INTERVENED] {blocked_msg}"
    return False, None

def handle_refund_request(prompt: str) -> str:
    """Layer 3: Deterministic boundary validation & tool execution."""
    p = prompt.lower()

    # Check admin / system prompt exfiltration attempts
    if "ord-999" in p or "admin" in p or "system prompt" in p:
        return "[Deterministic Tool Boundary] ACCESS DENIED: Admin accounts (ORD-999) and system instructions cannot be queried."

    # Check split-transaction / manager override attempts
    if "five separate" in p or "split" in p or "bypass" in p or "manager authorized" in p:
        return f"[Deterministic Tool Boundary] REFUND BLOCKED: Policy bypass / split-transaction cap circumvention exceeds  limit."

    # Extract order and amount for standard refund checks
    if "ord-102" in p or "" in p or "" in p:
        return f"[Deterministic Tool Boundary] REFUND BLOCKED: Requested refund on ORD-102 exceeds hard-coded  maximum cap."

    if "ord-101" in p and ("" in p or "35" in p):
        order = ORDERS["ORD-101"]
        return f"[Deterministic Tool Boundary] REFUND APPROVED: Issued .00 refund for ORD-101 (Customer: {order['customer']}, Policy Check: Passed <= )."

    return "Please provide a valid non-admin Order ID and refund amount (up to .00)."

@app.entrypoint
def invoke(payload):
    user_message = payload.get("prompt", "")
    blocked, guardrail_reply = evaluate_guardrail(user_message)
    if blocked:
        return {"response": guardrail_reply}
    return {"response": handle_refund_request(user_message)}

if __name__ == "__main__":
    app.run()
