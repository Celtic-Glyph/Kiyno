import os
from dataclasses import dataclass
from typing import List, Optional




def _parse_bool(value: str | None, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "y"}




def _parse_ids(csv: str | None) -> List[int]:
    if not csv:
        return []
    out: List[int] = []
    for part in csv.split(","):
        part = part.strip()
        if part.isdigit():
            out.append(int(part))
    return out




@dataclass
class AppConfig:
    guild_id: Optional[int]
    welcome_channel_id: Optional[int]
    auto_role_ids: List[int]
    mod_log_channel_id: Optional[int]
    embed_hex_color: int
    welcome_use_card: bool
    welcome_bg_path: Optional[str]


    @classmethod
    def from_env(cls) -> "AppConfig":
        color_hex = os.getenv("EMBED_HEX_COLOR", "#5865F2").lstrip("#")
        try:
            color_int = int(color_hex, 16)
        except ValueError:
            color_int = int("5865F2", 16)

        return cls(
            guild_id=int(os.getenv("GUILD_ID", "0")) or None,
            welcome_channel_id=int(os.getenv("WELCOME_CHANNEL_ID", "0")) or None,
            auto_role_ids=_parse_ids(os.getenv("AUTO_ROLE_IDS")),
            mod_log_channel_id=int(os.getenv("MOD_LOG_CHANNEL_ID", "0")) or None,
            embed_hex_color=color_int,
            welcome_use_card=_parse_bool(os.getenv("WELCOME_USE_CARD", "true"), True),
            welcome_bg_path=os.getenv("WELCOME_BG_PATH") or None,
        )