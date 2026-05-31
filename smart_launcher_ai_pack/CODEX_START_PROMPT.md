# Prompt to paste into Codex

Read `README.md` and `AGENTS.md` first.

Then build the Smart Startup Launcher project step by step.

Use the sub-agent instructions from `sub-agents/` when relevant:

- planner.md
- parser-agent.md
- windows-launcher-agent.md
- voice-ui-agent.md
- qa-polish-agent.md

Start with a real MVP:

1. Create the Python project structure.
2. Add config loading and example config.
3. Implement Russian/English command parser.
4. Add tests for parser.
5. Implement launching URLs in Chrome and launching configured apps.
6. Add a clean CustomTkinter GUI with manual command input.
7. Add background voice listening.
8. Add optional voice feedback.
9. Add Windows autostart support.
10. Add tray behavior.
11. Add packaging script for `.exe`.
12. Polish README and make the repository portfolio-ready.

Important rules:

- Do not hardcode personal Windows paths.
- Do not fake features.
- Do not build a messy prototype.
- Keep the MVP working at every stage.
- Add tests where possible.
- Explain any limitation clearly.
