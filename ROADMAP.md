# POS System Master Roadmap

## Phase 1: Architectural Foundation
- [ ] Initialize Python virtual environment.
- [ ] Deploy PostgreSQL master schema.
- [ ] Deploy SQLite edge schema.

## Phase 2: Core Transaction Engine & UI
- [ ] Build the UI for cashier operations.
- [ ] Program the logic controllers for dynamic wholesale/retail pricing step-functions.
- [ ] Write and deploy the PostgreSQL mass-balance trigger (trg_deduct_inventory).
- [ ] Milestone: System accurately processes cash transactions and deducts inventory in real-time.

## Phase 3: M-Pesa Daraja STK Push
- [ ] Register the application on the Safaricom Daraja Developer Portal.
- [ ] Implement the OAuth generation token logic.
- [ ] Build the CustomerBuyGoodsOnline STK Push request payload, prompting the customer's phone for their PIN.
- [ ] Engineer an asynchronous, idempotent HTTPS callback webhook to confirm payment before authorizing the receipt.
- [ ] Milestone: Seamless mobile payment integration with zero manual entry.

## Phase 4: AI Business Intelligence Module
- [ ] Create a secure, role-based access dashboard (Owner Level Only).
- [ ] Integrate an LLM API (e.g., Gemini or OpenAI) configured with a strict system prompt to act as a financial auditor.
- [ ] Build an intermediate SQL agent that translates the AI's natural language queries into read-only SQL queries against the PostgreSQL transaction log.
- [ ] Milestone: AI successfully identifies top-moving SKUs and generates predictive restocking models.