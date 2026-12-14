# Standing Rules

- Never scan the entire repository; only read files explicitly named in the user's prompt.
- We are running on Windows (PowerShell 7 / Git Bash). Always pass `-c` to non-interactive shell commands (`pwsh -c ...`) so commands terminate immediately and never hang on EOF.
- Keep `ALLOW_REPO_WRITES` and `ALLOW_PIPELINE_RUNS` environment-gated inside `run_crew_graph.py`.
- Default LLM backend for local runs is `langchain_ollama.ChatOllama` pointing to `http://localhost:11434`, with an env-var fallback (`LLM_PROVIDER=openrouter|ollama`) for GitHub Actions.
