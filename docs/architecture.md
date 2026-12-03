# Part 2: Extending the agent to OpenText Service Management

Today the agent answers questions from public support content and is read-only. The next step is to let it work with OpenText Service Management (OSM): read a customer's tickets and knowledge articles, and later create or update tickets. That moves it from public data and answers to private data and actions, so most of this design is about access and control.

## Architecture

```mermaid
flowchart LR
  U[User<br/>support portal or Teams] -->|signs in| SSO[Single sign-on]
  SSO -->|user token| U
  U <-->|question / answer + sources| APP[Agent service]
  subgraph OpenText["OpenText environment (trusted)"]
    APP <-->|tool call / results| T[Tools]
    T <-->|query / documents| IDX[(Support content index<br/>refreshed on a schedule)]
    T <-->|request as the user / tickets, KB| OSM[Service Management API]
    APP -->|traces, metrics| LOG[Logs, metrics, eval sampling]
  end
  APP <-->|prompt + retrieved text / tool calls, answer| LLM[Model provider]
```

**Components**
- **Agent service:** the tool-calling loop from Part 1, deployed as a container.
- **Tools:** `search_support` (index), `get_ticket`, `search_kb`, and later `create_ticket`. Each tool states whether it only reads or also writes.
- **Support content index:** replaces live search; an automated pipeline refreshes it on a schedule.
- **Model provider:** reached only through the agent service, never directly from the browser.

**Identity and access**
- Users sign in with single sign-on. The agent calls OSM **as that user**, so it can never see or change more than the user can.
- The service's own credentials (model API key, index access) live in a secret store, not in code.
- No shared admin account for user data.

**Data flow**
1. The user asks a question. 2. The agent searches the index and, if needed, OSM with the user's access. 3. Results go to the model as data, never as instructions. 4. The answer comes back with citations, which the code checks (as in Part 1). 5. Any write action is shown to the user for confirmation first.

**Trust boundaries**
- **User to agent:** questions can contain prompt injection. Inputs are checked and the system prompt never treats them as instructions.
- **Tickets and articles to model:** anyone who can write a ticket can try to inject instructions. Retrieved text is data only, and write actions always need user confirmation.
- **Agent to model provider:** customer data leaves OpenText here. Use a provider with no data retention, and send only what the question needs.

**Deployment:** containers built and tested in CI (as in Part 1), separate test and production environments, and the evaluation must pass before a prompt or model change goes live.

**Monitoring:** errors and latency; cost per question; expired or failed credentials; a weekly sample of answers re-scored with the Part 1 evaluation plus human labels.

**Support ownership:** support knowledge team owns content quality; the agent's engineering team owns code, prompts and the evaluation; the OSM team owns the OSM API and permissions; security reviews access before each phase.

## Decisions

| Decision | Why | Trade-off |
| --- | --- | --- |
| Agent acts as the signed-in user | OSM keeps enforcing its own permissions and audit trail | Needs OpenText to support delegated access |
| Index plus scheduled refresh | Faster and more controllable than live search; can be evaluated offline | Pipeline to build and run |
| User confirms every write | Limits damage from model mistakes or injected instructions | Slower for users |
| Evaluation gates every change | Prompt and model changes caused regressions in Part 1 | Takes time per release |

## Security and privacy
- Least privilege per tool; read and write tools separated.
- Logs mask personal data and are kept for a fixed period.
- Users are told they are talking to an AI, and every answer has sources and a path to a human agent.

## Assumptions
- OSM has an API that accepts the user's own sign-in.
- An approved model provider with no data retention is available.

## Risks
| Risk | Mitigation |
| --- | --- |
| Prompt injection through ticket text | Data-only handling, user confirmation for writes, injection cases in the evaluation |
| Confident but wrong answers | Citation checks, answer only from retrieved text, weekly human review |
| Index out of date | Scheduled refresh, with the document date shown in sources |
| Cost growth | Search cap per question, cost monitoring |

## Production-readiness gaps (from Part 1)
- Personal session cookie instead of an API key or delegated access.
- No index; live search only.
- Small evaluation (12 questions, one run).
- No hosted deployment, alerting or runbook.

## Path to production
1. **Proof of concept (done):** public support content, read-only, single user.
2. **Internal pilot:** support engineers, OSM read-only with single sign-on, index in place, weekly evaluation.
3. **Assisted actions:** draft and create tickets with user confirmation.
4. **Customer-facing:** signed-in customers on the support portal, after a security review and load test.
