# Decisions

One line each: what I chose, why, and the trade-off.

1. **Authenticated search API instead of the public product feed.** The assignment names this API, and it covers about 3.9M support documents versus 1,302 products in the public feed. Trade-off: access is through a browser session cookie. Getting it is a multi-step manual process, and the session expired once while I was building this. The right setup would be an API key issued to the account.
2. **Live search at question time instead of a local index.** Indexing 3.9M documents is not realistic for a proof of concept, and live search is always current. Trade-off: each answer depends on the API being up and on its ranking. In a production system I would index the documents instead, with an automated pipeline that refreshes the index on a regular schedule so it stays up to date.
3. **No agent framework.** A plain tool-calling loop (agent.py is under 200 lines) is easy to read, test and explain. Trade-off: no built-in memory or tracing.
4. **Together AI with `openai/gpt-oss-120b`.** Open-weight, cheap, supports tool calling, and works with the standard `openai` client. Trade-off: it makes more mistakes than frontier models, which I handle with checks in code.
5. **One tool, at most 3 searches per question.** Enough to refine a query, and keeps cost and latency bounded. Trade-off: some multi-part questions get less coverage.
6. **Answer only from titles and summaries, cite as [n].** Early runs invented install steps that were not in the results. Restricting the model removed that. Trade-off: for how-to questions it often points to the right article instead of giving the steps.
7. **Check citations in code, not in the prompt.** The model cannot be trusted to cite correctly, so the code maps every [n] to a retrieved URL and flags anything else. Trade-off: extra parsing code that had its own bugs (fixed and tested).
8. **Streamlit for the UI.** I have shipped Streamlit apps before, and it keeps the demo small. Trade-off: not built for production traffic.
9. **Docker plus GitHub Actions.** The assignment asks for deployment configuration and CI; a Dockerfile is the simplest portable option, and CI builds it on every push. Trade-off: no hosted deployment yet.
10. **Mocked tests.** CI never needs real keys or the cookie. Trade-off: the tests do not catch API changes; the evaluation does.
11. **Small evaluation with my own labels.** An LLM judge alone is not enough, especially when it grades its own model. Labelling 12 answers myself shows where the judge is wrong. Trade-off: small sample, one run.
