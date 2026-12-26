# Project guidance

## Purpose and architecture

This Python 3.13+ command-line project searches Google News RSS, uses a local Ollama model for headline sentiment analysis, and stores sentiment history in JSON.

- `main.py` is the interactive entry point and calls `tool_agent.py`.
- `tool_agent.py` defines the LLM tools, dispatches tool calls, and runs the iterative agent loop.
- `agent.py` is a separate sequential workflow that summarizes headlines and writes a Markdown report.
- `llm.py` contains the shared Ollama chat request helper.
- `tools/news_search.py`, `tools/sentiment.py`, `tools/memory_tool.py`, and `tools/report_writer.py` implement news search, sentiment analysis, JSON-backed memory, and report writing.
- `memory/memory.json` is tracked persistent application data. Generated reports under `outputs/` are Git-ignored.

## Preserve the two execution flows

`main.py` / `tool_agent.py` and `agent.py` are distinct flows. Do not assume functionality in one is available in the other, or merge/change them without an explicit task.

In particular, the interactive request asks to save a report, but the tool-enabled flow does not currently expose report writing. Verify the code path before claiming a report is saved or changing the workflow.

## Python and dependencies

- Preserve the Python requirement in `pyproject.toml` (`>=3.13`).
- Manage dependencies through `pyproject.toml` and `uv.lock`; keep them synchronized when dependencies change.
- Avoid adding dependencies unless there is a clear need and the change is justified.
- No `.env` loading or other external configuration mechanism is currently implemented. Do not imply otherwise.

## Working practices and code conventions

- Inspect the relevant existing code and its callers before proposing or making changes.
- Before significant changes, explain the implementation plan, affected modules, and intended validation; wait for user direction if the scope is unclear.
- Keep changes focused and preserve existing behavior unless the task requests a behavior change.
- Follow the existing four-space indentation and `snake_case` naming.
- Add type hints to new or substantially changed functions. Give public functions concise docstrings describing purpose, inputs, outputs, and expected failures.
- Keep imports explicit. Avoid `sys.path` modifications.
- Do not claim a function, tool, or user-visible behavior exists unless verified in the specific execution path in the code.

## Testing and validation

- There is currently no tracked test suite or configured test framework. Do not claim tests passed or coverage exists unless tests were actually run.
- When adding tests, isolate filesystem state with temporary directories/files and mock HTTP and LLM calls. Never mutate tracked `memory/memory.json` or generated repository outputs during tests.
- Do not run the interactive application or module demos as a validation shortcut: they may prompt, access services, or write persistent data.
- Ruff linting is configured in CI with `ruff check .`. No formatter or type checker is configured; do not claim either was run unless it is added/configured and actually executed.
- Before finishing, inspect the Git diff and check that only task-relevant files changed. Report the tests and validation performed, plus anything not run.

## Integrations, errors, and agent behavior

- External integrations are Google News RSS and the local Ollama chat endpoint. Keep network calls within the existing integration boundaries.
- For changed network code, use explicit timeouts, check HTTP status, and validate response structure before consuming it.
- Handle expected network, XML/JSON parsing, missing-field, and file errors with actionable messages; do not silently suppress failures.
- Validate LLM tool names, arguments, scores, and response content before use. Keep tool dispatch allowlisted and bound iterative loops.
- The application currently uses `print` for CLI progress and has no logging configuration. Do not describe logging as configured or introduce a logging system incidentally.

## Security, data, and filesystem safety

- Treat RSS headlines, user input, and model output as untrusted. They must not control unrestricted tool execution or filesystem paths.
- Validate company names before using them in filenames, and ensure report paths remain inside `outputs/`.
- Preserve the distinction between tracked persistent memory and ignored generated reports. Tests and validation must not alter repository data.
- Do not commit credentials or private configuration. `.env` files are ignored, but the application does not currently load them.
- Do not put secrets into prompts, logs, reports, or test fixtures.
- Clearly identify model-generated analysis as such; do not present it as verified fact or financial advice.
