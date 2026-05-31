from __future__ import annotations

from dataclasses import dataclass
import re

from .config import AppConfig


FILLER_WORDS = {
    "open",
    "launch",
    "start",
    "run",
    "please",
    "tab",
    "the",
    "a",
    "and",
    "with",
    "up",
    "otkroy",
    "otkroi",
    "zapushti",
    "zapusti",
    "открой",
    "откройте",
    "запусти",
    "запускай",
    "включи",
    "мне",
    "пожалуйста",
    "вкладку",
    "с",
    "и",
    "давай",
}


@dataclass(frozen=True, slots=True)
class AliasMatch:
    target_id: str
    alias: str
    pattern: re.Pattern[str]


class CommandParser:
    def __init__(self, config: AppConfig) -> None:
        self._matches = self._build_alias_matches(config)

    def parse(self, command: str) -> list[str]:
        normalized = normalize_text(command)
        if not normalized:
            return []

        matches: list[tuple[int, int, str]] = []
        used_ranges: list[tuple[int, int]] = []
        for alias_match in self._matches:
            for match in alias_match.pattern.finditer(normalized):
                start, end = match.span()
                if _is_overlap(start, end, used_ranges):
                    continue
                used_ranges.append((start, end))
                matches.append((start, end, alias_match.target_id))
                break

        ordered_targets: list[str] = []
        seen_targets: set[str] = set()
        for _, _, target_id in sorted(matches, key=lambda item: item[0]):
            if target_id in seen_targets:
                continue
            seen_targets.add(target_id)
            ordered_targets.append(target_id)
        return ordered_targets

    def score(self, command: str) -> int:
        return len(self.parse(command))

    @staticmethod
    def _build_alias_matches(config: AppConfig) -> list[AliasMatch]:
        alias_pairs: list[tuple[str, str]] = []
        for target_id, target in config.targets.items():
            for alias in target.aliases:
                normalized_alias = normalize_text(alias)
                if normalized_alias:
                    alias_pairs.append((target_id, normalized_alias))

        alias_pairs.sort(key=lambda item: (-len(item[1]), item[1]))
        return [
            AliasMatch(
                target_id=target_id,
                alias=alias,
                pattern=re.compile(rf"(?<!\w){re.escape(alias)}(?!\w)"),
            )
            for target_id, alias in alias_pairs
        ]


def normalize_text(value: str) -> str:
    normalized = value.casefold().replace("ё", "е")
    normalized = re.sub(r"[^\w\s]", " ", normalized, flags=re.UNICODE)
    normalized = re.sub(r"\s+", " ", normalized).strip()
    if not normalized:
        return ""
    tokens = [token for token in normalized.split() if token not in FILLER_WORDS]
    return " ".join(tokens)


def _is_overlap(start: int, end: int, ranges: list[tuple[int, int]]) -> bool:
    for current_start, current_end in ranges:
        if start < current_end and end > current_start:
            return True
    return False
