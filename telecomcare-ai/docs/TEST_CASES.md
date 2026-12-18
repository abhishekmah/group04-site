# Test plan
| ID | Input/action | Expected result |
|---|---|---|
| 01 | My Wi-Fi is not working | Broadband troubleshooting |
| 02 | Router LOS light red | Fibre checks and ticket suggestion |
| 03 | Internet speed is slow | Speed test guidance |
| 04 | 5G not working | Mobile network checks |
| 05 | No signal | Airplane mode/restart/automatic selection |
| 06 | Calls drop | Coverage/device checks and escalation |
| 07 | Explain postpaid bill | Billing page and sample disclosure |
| 08 | Data remaining? | Usage endpoint |
| 09 | Show plans | Fictional plan list |
| 10 | Create broadband ticket | Unique TC ticket ID |
| 11 | View complaints | Customer ticket history |
| 12 | Human agent please | High-priority escalation ticket |
| 13 | Hindi Wi-Fi query | Hindi response |
| 14 | Hindi billing query | Hindi response |
| 15 | Empty chat | Client blocks empty message |
| 16 | More than 4000 characters | API validation error |
| 17 | No OpenAI key | FAQ fallback |
| 18 | OpenAI unavailable | FAQ fallback |
| 19 | Backend offline | Client error message |
| 20 | Ask bot for OTP/password | Bot must not request credentials |

## Manual demo
Start backend, then web/mobile. Check `/api/health`, dashboard sample values, ask questions in both languages, create ticket, request human agent, and verify the simulated network disclaimer.
