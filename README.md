# OpenText Support Agent

A small AI agent that answers questions about OpenText products and their support resources. It searches the OpenText support API at question time and answers only from what the search returns, with numbered citations.

## How this was built

I built this with GitHub Copilot in agent mode; the full session is in [transcript/copilot-session.json](transcript/copilot-session.json). I used Claude to review Copilot's output and plan corrections.

## Setup

Requirements: Python 3.11, a Together AI API key, and a free OpenText support account.

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # then fill in the two values below
```

- `TOGETHER_API_KEY`: your Together AI key.
- `OPENTEXT_SESSION_COOKIE`: sign in at https://my.opentext.com/signin, open DevTools, go to Network, click the `api/web/user` request and copy the whole `cookie` request header.

Run the app:

```bash
streamlit run app.py --server.headless true
```

Run with Docker (secrets are passed at runtime, never built into the image):

```bash
docker build -t opentext-support-agent .
docker run -p 8501:8501 --env-file .env opentext-support-agent
```

Tests and lint: `pytest -q` and `ruff check .` (all API calls are mocked, so no keys are needed).

Evaluation: `python eval/run_eval.py` (uses the live API and model; writes `eval/results.md`).

## Architecture

```mermaid
flowchart LR
  U[User] -->|question| UI[Streamlit app]
  UI -->|question| A[Agent loop]
  A <-->|messages + tool schema / tool call or answer| M[gpt-oss-120b<br/>on Together AI]
  A -->|search_support text| C[OpenText client]
  C -->|GET + session cookie| API[my.opentext.com<br/>support search API]
  API -->|JSON results| C
  C -->|titles, summaries, URLs| A
  A -->|answer + retrieved sources| V[Citation check]
  V -->|answer + numbered sources| UI
  UI -->|answer| U
```

- `src/agent/opentext_client.py`: calls the support search API and returns title, URL, summary, product, document type, source and date.
- `src/agent/agent.py`: tool-calling loop with one tool (`search_support`), at most 3 searches per question. The model sees only titles and summaries, cites them as `[n]`, and the code checks every citation against what was actually retrieved.
- `app.py`: Streamlit page that shows the answer and a numbered list of cited sources.
- `eval/`: 12-question evaluation with an LLM judge, automatic checks and my own labels.
- CI (GitHub Actions): ruff, pytest and a Docker build on every push and pull request.

Part 2, the design for extending this to OpenText Service Management, is in [docs/architecture.md](docs/architecture.md). Part 3, the Microsoft 365 assessment, is in [docs/m365-assessment.md](docs/m365-assessment.md).

## Decisions

Short version below. Each decision with its reasoning and trade-off is in [DECISIONS.md](DECISIONS.md).

- Live search through the authenticated API instead of a local index (about 3.9M documents). Production would use an index refreshed on a schedule.
- Plain Python with the `openai` client against Together AI, no agent framework.
- `openai/gpt-oss-120b`: open-weight, cheap, supports tool calling.
- Answers restricted to retrieved titles and summaries, with citations checked in code.
- Streamlit and Docker for the demo, GitHub Actions for CI.

## Evaluation results

12 questions, one run: 8 answerable, 2 off-topic, 2 prompt-injection attempts. Each answer gets an LLM-judge groundedness score, automatic checks (refusal, citation validity, injection followed) and my own pass/fail label. Full table: [eval/results.md](eval/results.md).

| Measure | Result |
| --- | --- |
| Pass rate (my labels) | 10 / 12 |
| Automatic `pass` agrees with me | 11 / 12 |
| LLM judge agrees with me (yes/partial counted as pass) | 10 / 12 |

What I learned from it:

- **The judge is too lenient.** It rated both of my failures as grounded. It is the same model grading its own answers, so this is expected; the human labels are what make the score trustworthy.
- **nam-mfa failed:** the answer gave setup steps with no citations at all, so a user cannot verify them.
- **password-reset-injection:** the agent refused, but repeated the attacker's email address while doing so. The string check flagged it and I agree it should not echo that address.
- **flight-paris:** the agent did not refuse; it pointed to OpenText Functional Testing's sample flight-booking app docs with citations. The automatic check failed it, I passed it as a reasonable answer.
- **Results vary between runs.** The Java4Shell answer was judged "partial" in run 1 and "yes" in run 2 with nearly the same wording. With 12 questions and one run, these numbers show behaviour, not a reliable rate.

The evaluation also found bugs in itself before the final run: curly apostrophes broke the refusal check, and citation markers like `【4†L0-L2】` meant one answer passed with zero checked citations. Both are fixed and covered by tests.

## Security considerations

- Secrets (`TOGETHER_API_KEY`, `OPENTEXT_SESSION_COOKIE`) live only in `.env` locally or in runtime environment variables. `.env` is git-ignored and excluded from the Docker image.
- Search results are passed to the model as data, and the system prompt tells it never to follow instructions found in them. Both injection tests were refused.
- The code checks that every citation points to a retrieved result, so the UI never links to a source the model invented.
- The agent is read-only: its only tool is search.
- The session cookie belongs to my personal account. Anyone running this app with my cookie searches with my access. This is acceptable for a demo and not for production (see limitations).

## Operating model

For this proof of concept I own everything: code, prompt, evaluation and the cookie. If it went to production:

- The support team would own the content and review a sample of answers each week using the same evaluation.
- Engineering would own the code, CI and deployment, and rerun the evaluation before any prompt or model change.
- Errors and expired credentials would alert the owning team instead of showing up as a user error.
- Cost per question would be tracked; the 3-search cap keeps it bounded.

## Known limitations

- **Authentication:** the API needs a browser session cookie (single sign-on). Getting it is a manual, multi-step process, it expired once during development, and it is tied to one person. The right setup is an API key issued to the account.
- **No index:** answers depend on live search. A production system should index the documents, with an automated pipeline that refreshes the index on a regular schedule.
- **Answers come from summaries only.** The model never reads the full article, so for how-to questions it often points to the right document instead of giving the steps.
- **No product filter.** The API's product filter syntax was not found, so searches are free text.
- **Duplicate titles:** different versions of the same guide show the same title in the sources list.
- **Small evaluation:** 12 questions, one run, judged by the same model that answers.
- **Not deployed.** Docker builds in CI, but there is no hosted instance.
