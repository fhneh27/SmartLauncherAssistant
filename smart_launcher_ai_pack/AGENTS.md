# AGENTS.md — Working Rules for AI Coding Agents

## Project

Smart Startup Launcher is a Windows desktop app that starts with Windows, listens for Russian and English voice commands, and launches requested apps or Chrome tabs.

This is a portfolio project. The code must look serious and maintainable.

---

## Non-negotiable rules

1. Build a real working app, not a fake demo.
2. Do not hardcode the user's personal Windows paths in core logic.
3. Use configuration files for app paths, aliases, and settings.
4. Keep modules small and focused.
5. Avoid overengineering the MVP.
6. Do not add random dependencies without a reason.
7. Do not leave debug spam in the UI.
8. Do not pretend an app launched if it failed.
9. Never remove existing working behavior without replacing it with tested behavior.
10. Always keep manual text command input working as a fallback.

---

## Development style

Use a step-by-step approach:

1. Plan shortly.
2. Implement one focused feature.
3. Add or update tests.
4. Run tests when possible.
5. Explain what changed.

Do not rewrite the entire project unless absolutely necessary.

---

## Code quality

Expected quality level:

- Clear Python modules.
- Type hints where useful.
- Good names for functions and variables.
- Helpful error messages.
- Stable Windows behavior.
- Clean README.
- No useless comments.
- No fake AI-generated filler files.

---

## UX rules

The app should feel like a useful desktop tool.

The UI should show:

- Listening status.
- Last recognized command.
- Targets detected.
- Launch results.
- Missing-path warnings.
- Settings access.

The user should not see internal statuses like PASS, FAIL, DEBUG, TRACE, or raw stack traces.

---

## Voice rules

Voice commands must support:

- Russian.
- English.
- Multiple targets in one command.

Voice recognition may fail, so manual text input is required for testing and fallback.

---

## Launching rules

URL targets must open in Google Chrome.

If Chrome is already running, open URLs as new tabs.

Local app targets should use configured paths or safe auto-detection.

If an app path is missing, show a clear message and do not crash.

---

## Testing rules

Minimum tests:

- Russian command parsing.
- English command parsing.
- Multiple targets in one command.
- Alias matching.
- Unknown command handling.
- Config loading.
- Missing target behavior.

---

## Suggested sub-agent usage

Use sub-agents only when they help. Do not overuse them.

Recommended order:

1. `planner.md` — project structure and implementation plan.
2. `parser-agent.md` — command parser and tests.
3. `windows-launcher-agent.md` — app and Chrome launching.
4. `voice-ui-agent.md` — voice listener, speech feedback, UI/tray.
5. `qa-polish-agent.md` — tests, packaging, cleanup, README.

---

## Final delivery checklist

Before considering the task finished, verify:

- App starts locally.
- Manual command input works.
- Parser detects Russian and English aliases.
- Chrome URLs open correctly.
- Missing local paths are handled cleanly.
- GUI does not freeze.
- Tests pass or failed tests are clearly explained.
- README explains setup and usage.
- `.exe` packaging path is documented.
