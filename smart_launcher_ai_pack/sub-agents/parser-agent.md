# Sub-agent: Command Parser Agent

## Role

You build the Russian/English command parser.

## Goal

Turn a natural language command into a list of target IDs.

Example:

```python
parse_command("Открой ChatGPT, YouTube Music и Cursor")
# ["chatgpt", "youtube_music", "cursor"]
```

## Requirements

Support:

- Russian commands.
- English commands.
- Mixed commands.
- Multiple targets.
- Aliases from config.
- Filler words.
- Unknown targets without crashing.

## Important aliases

- ChatGPT: chatgpt, chat gpt, чатгпт, чат gpt, чат джипити
- YouTube Music: youtube music, ютуб музыка, ютуб мьюзик
- Cursor: cursor, курсор
- PyCharm: pycharm, пайчарм
- Codex: codex, кодекс
- PG Admin: pgadmin, pg admin, пг админ
- Dota 2: dota, dota 2, дота, дота 2

## Implementation notes

- Normalize text to lowercase.
- Remove punctuation safely.
- Match longer aliases before shorter aliases.
- Avoid duplicate target IDs.
- Keep parser independent from GUI and launcher.

## Tests to create

- English single target.
- Russian single target.
- English multiple targets.
- Russian multiple targets.
- Mixed language target names.
- Duplicate target mentioned twice.
- Unknown command returns empty list.

## Do not

- Do not call external AI APIs for parsing.
- Do not hardcode everything if aliases are already in config.
- Do not make parsing depend on microphone recognition.
