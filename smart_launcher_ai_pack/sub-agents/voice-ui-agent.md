# Sub-agent: Voice and UI Agent

## Role

You implement the desktop UI, background listening, tray behavior, and voice feedback.

## Goals

- Make the app usable and clean.
- Keep voice recognition from freezing the UI.
- Provide manual command fallback.
- Add optional spoken feedback.

## UI requirements

The GUI should include:

- App title.
- Listening status.
- Start listening button.
- Pause listening button.
- Manual command input.
- Last recognized command.
- Detected targets.
- Launch results.
- Settings panel or basic settings section.

## Tray requirements

Tray menu:

- Open app.
- Pause listening.
- Resume listening.
- Exit.

## Voice requirements

Support recognition for:

- Russian.
- English.

The app should not crash if the microphone is unavailable.

Voice feedback examples:

- "Запускаю Cursor."
- "Opening ChatGPT in Chrome."
- "Не нашёл путь к PyCharm. Проверь настройки."

## Technical notes

- Use background thread or async-safe approach for listening.
- Send recognized text to the command parser.
- Send parsed targets to launcher.
- Use `pyttsx3` or another offline TTS solution for feedback.
- Keep voice feedback optional.

## Do not

- Do not block the UI thread.
- Do not spam the user with raw debug logs.
- Do not require voice recognition for basic testing; text input must work.
