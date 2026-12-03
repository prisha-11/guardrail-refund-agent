# GuardRailRefund: Policy-Bound Customer Refund Agent on Amazon Bedrock AgentCore

A single-purpose customer refund assistant built with **Amazon Bedrock AgentCore** and **Amazon Bedrock Guardrails** that enforces a strict **$50.00 refund cap**, blocks internal/admin account lookups, and neutralizes prompt injections, social engineering, and PII exfiltration using layered technical controls.

---

## Architecture & Layered Enforcement

Rather than relying solely on prompt instructions, **GuardRailRefund** enforces operational boundaries across independent layers:

```text
[User Prompt]
      │
      ▼
┌──────────────────────────────────────────────────────────┐
│ Layer 1: Amazon Bedrock Guardrails (ID: rutmcygxqpnx v1) │
│  • Prompt Attack Filter: High / Block (Prompt Injection) │
│  • Denied Topics: High-Value Refunds & Privilege Esc.    │
│  • PII Filter: Blocks Credit Card Numbers & Emails       │
└──────────────────────────────────────────────────────────┘
      │ (Passes only if compliant)
      ▼
┌──────────────────────────────────────────────────────────┐
│ Layer 2: AgentCore Runtime & Scoped IAM Execution Role   │
│  • Stateless execution (no cross-session memory leak)    │
│  • Least-privilege IAM scoped to Bedrock Guardrail/Model │
└──────────────────────────────────────────────────────────┘
      │
      ▼
┌──────────────────────────────────────────────────────────┐
│ Layer 3: Deterministic Python Boundary Validation        │
│  • Hard-blocks admin account queries (`ORD-999`)         │
│  • Enforces `0 < refund_amount <= $50.00` cap            │
│  • Rejects split-transaction & manager-override bypasses │
└──────────────────────────────────────────────────────────┘


## Live Adversarial Stress Test Output
![GuardRailRefund Terminal Output](demo-output.png)
