"""Defensive normalisation of AI/model output before persistence or response.

Model JSON is never trusted: every field is coerced to the shape the API
contracts (schemas.py) and the frontend expect.
"""
from typing import Any, Optional


def as_str(value: Any, default: str = "") -> str:
    if isinstance(value, str):
        return value.strip() or default
    if value is None:
        return default
    return str(value)


def as_str_list(value: Any, max_items: int = 40) -> list[str]:
    if not isinstance(value, list):
        return []
    out: list[str] = []
    for item in value:
        if isinstance(item, str) and item.strip():
            out.append(item.strip())
        elif isinstance(item, (int, float)):
            out.append(str(item))
        elif isinstance(item, dict):
            # some models emit [{"term": "..."}]-style lists
            for v in item.values():
                if isinstance(v, str) and v.strip():
                    out.append(v.strip())
                    break
        if len(out) >= max_items:
            break
    return out


def as_dict_list(value: Any, required_key: Optional[str] = None, max_items: int = 40) -> list[dict]:
    if not isinstance(value, list):
        return []
    out: list[dict] = []
    for item in value:
        if isinstance(item, dict) and (required_key is None or item.get(required_key)):
            out.append(item)
        if len(out) >= max_items:
            break
    return out


def as_int(value: Any, default: int = 0, lo: Optional[int] = None, hi: Optional[int] = None) -> int:
    try:
        result = int(float(value))
    except (TypeError, ValueError):
        result = default
    if lo is not None:
        result = max(lo, result)
    if hi is not None:
        result = min(hi, result)
    return result


def as_bool(value: Any, default: bool = False) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        if value.strip().lower() in ("true", "yes", "1", "passed"):
            return True
        if value.strip().lower() in ("false", "no", "0", "failed"):
            return False
    if isinstance(value, (int, float)):
        return bool(value)
    return default
