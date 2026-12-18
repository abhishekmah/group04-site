# TelecomCare AI – Academic Project Report

## Abstract
TelecomCare AI is a bilingual GenAI telecom support prototype for a hypothetical telecom provider. It combines Wi-Fi/broadband troubleshooting, mobile network guidance, postpaid billing, data usage, complaints and human-agent escalation in web and mobile interfaces.

## Organization and problem
Organization: TelecomCare Communications (hypothetical). Customers frequently navigate separate channels for broadband, mobile connectivity, billing and complaints. The proposed assistant accepts natural-language queries, guides safe troubleshooting and routes account actions through backend APIs.

## Why customized GenAI
A telecom-specific system instruction and FAQ knowledge base help keep responses relevant, match Hindi/English language, avoid asking for OTPs/passwords and disclose simulated data. Trusted account facts remain in backend services rather than being invented by the model.

## Architecture
React/Vite web and Expo React Native clients call Python FastAPI. The backend uses OpenAI Responses API when configured and deterministic FAQ fallback otherwise. Firebase Admin/Firestore persistence is optional; an in-memory demo store is available without credentials. Simulated network, billing, usage, plan and complaint APIs support demonstration.

## Modules
AI chat; Wi-Fi/broadband troubleshooting; mobile network support; postpaid billing; data/plan information; network status simulation; customer dashboard; ticket creation/tracking; human-agent escalation.

## Data model
Customer: customer_id, masked contact details, service_type, plan, monthly_rent, data_used_gb, data_limit_gb, bill_amount, bill_due_date. Ticket: ticket_id, customer_id, category, description, priority, status, created_at, assigned_to. Chat record: customer_id, message, reply, source, created_at.

## API list
GET /api/health; GET /api/dashboard; GET /api/network/status; POST /api/network/diagnose; GET /api/billing; GET /api/usage; GET /api/plans; POST /api/chat; POST /api/tickets; GET /api/tickets; POST /api/escalate. Interactive API docs: /docs.

## Security and ethics
Use synthetic data for demos. Production must verify Firebase Authentication ID tokens, enforce Firestore security rules, use least-privilege service accounts, TLS, secret management, input validation, rate limits, audit logs, retention/deletion controls and consent/privacy notices. Never collect OTPs, passwords or full card details in chat. Review obligations under India's Digital Personal Data Protection Act, 2023 and applicable rules, the IT Act and relevant telecom-sector directions with qualified counsel.

Risks: hallucinated outage/billing facts, language bias, sensitive-data exposure, unsafe troubleshooting, prompt injection and service downtime. Mitigations: backend source-of-truth APIs, clear simulated labels, Hindi/English testing, masking, safe troubleshooting, human escalation, validation and FAQ fallback.

## Testing
Test Wi-Fi down/slow, red LOS light, mobile no-signal, slow 4G/5G, call drops, bill explanation, usage, plans, ticket creation/retrieval, agent escalation, Hindi and English prompts, empty/oversized input, OpenAI key missing, backend unavailable and OTP/password safety.

## Limitations and future work
Carrier network telemetry, real billing, payment, CRM and operator ticket APIs are not provided. Real integration requires authorized operator APIs and credentials. Future work: Firebase login, RAG over approved manuals, agent console, outage APIs, payment sandbox, notifications, analytics and multilingual evaluation.

## Conclusion
The prototype demonstrates domain-specific GenAI support while separating conversational assistance from trusted operational data. It is suitable as an academic live-demo foundation, not a production carrier system.
