"""
Defensive Input Validation & Sanitization Module
Domain: Environment & Sustainability | DataSpark Challenge Project #44

Implements robust type validation, boundary checks, regular expression matching,
and non-crashing interactive console prompt loops with ANSI feedback.
"""

import re
import datetime
from typing import Optional, List, Dict, Any, Tuple


# ANSI Color Codes for terminal feedback
class TerminalColors:
    RESET = "\033[0m"
    BOLD = "\033[1m"
    RED = "\033[91m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    BLUE = "\033[94m"
    CYAN = "\033[96m"
    GRAY = "\033[90m"


def colored(text: str, color: str) -> str:
    return f"{color}{text}{TerminalColors.RESET}"


def prompt_string(
    prompt_text: str,
    min_len: int = 1,
    max_len: int = 80,
    allow_blank: bool = False,
    regex_pattern: Optional[str] = None,
    default: Optional[str] = None,
) -> str:
    """
    Prompts user for string input with defensive boundary and regex checks.
    Loops indefinitely until a compliant input is provided.
    """
    default_hint = f" [{default}]" if default is not None else ""
    full_prompt = f"{colored(prompt_text, TerminalColors.CYAN)}{default_hint}: "

    while True:
        try:
            val = input(full_prompt).strip()
        except (KeyboardInterrupt, EOFError):
            print(f"\n{colored('Input cancelled.', TerminalColors.YELLOW)}")
            return default if default is not None else ""

        if not val and default is not None:
            return default

        if not val and allow_blank:
            return ""

        if not val and not allow_blank:
            print(
                f"  {colored('✖ Error:', TerminalColors.RED)} Input cannot be blank. Please enter a valid value."
            )
            continue

        if len(val) < min_len:
            print(
                f"  {colored('✖ Error:', TerminalColors.RED)} Must be at least {min_len} character(s)."
            )
            continue

        if len(val) > max_len:
            print(
                f"  {colored('✖ Error:', TerminalColors.RED)} Must not exceed {max_len} characters."
            )
            continue

        if regex_pattern and not re.match(regex_pattern, val):
            print(
                f"  {colored('✖ Error:', TerminalColors.RED)} Value does not match required format."
            )
            continue

        return val


def prompt_int(
    prompt_text: str,
    min_val: Optional[int] = None,
    max_val: Optional[int] = None,
    default: Optional[int] = None,
) -> int:
    """
    Defensively prompts for an integer value within bounded range.
    """
    bounds_desc = []
    if min_val is not None and max_val is not None:
        bounds_desc.append(f"range: {min_val}–{max_val}")
    elif min_val is not None:
        bounds_desc.append(f"min: {min_val}")
    elif max_val is not None:
        bounds_desc.append(f"max: {max_val}")

    hint_parts = bounds_desc
    if default is not None:
        hint_parts.append(f"default: {default}")

    hint_str = f" ({', '.join(hint_parts)})" if hint_parts else ""
    full_prompt = f"{colored(prompt_text, TerminalColors.CYAN)}{hint_str}: "

    while True:
        try:
            raw = input(full_prompt).strip()
        except (KeyboardInterrupt, EOFError):
            print(f"\n{colored('Input cancelled.', TerminalColors.YELLOW)}")
            return default if default is not None else (min_val or 0)

        if not raw and default is not None:
            return default

        if not raw:
            print(
                f"  {colored('✖ Error:', TerminalColors.RED)} Please enter an integer value."
            )
            continue

        try:
            val = int(raw)
        except ValueError:
            print(
                f"  {colored('✖ Error:', TerminalColors.RED)} '{raw}' is not a valid whole number."
            )
            continue

        if min_val is not None and val < min_val:
            print(
                f"  {colored('✖ Error:', TerminalColors.RED)} Value {val} is below minimum allowed ({min_val})."
            )
            continue

        if max_val is not None and val > max_val:
            print(
                f"  {colored('✖ Error:', TerminalColors.RED)} Value {val} exceeds maximum allowed ({max_val})."
            )
            continue

        return val


def prompt_float(
    prompt_text: str,
    min_val: Optional[float] = None,
    max_val: Optional[float] = None,
    default: Optional[float] = None,
) -> float:
    """
    Defensively prompts for a floating point value within bounded range.
    """
    bounds_desc = []
    if min_val is not None and max_val is not None:
        bounds_desc.append(f"range: {min_val}–{max_val}")
    elif min_val is not None:
        bounds_desc.append(f"min: {min_val}")
    elif max_val is not None:
        bounds_desc.append(f"max: {max_val}")

    hint_parts = bounds_desc
    if default is not None:
        hint_parts.append(f"default: {default}")

    hint_str = f" ({', '.join(hint_parts)})" if hint_parts else ""
    full_prompt = f"{colored(prompt_text, TerminalColors.CYAN)}{hint_str}: "

    while True:
        try:
            raw = input(full_prompt).strip()
        except (KeyboardInterrupt, EOFError):
            print(f"\n{colored('Input cancelled.', TerminalColors.YELLOW)}")
            return default if default is not None else (min_val or 0.0)

        if not raw and default is not None:
            return default

        if not raw:
            print(
                f"  {colored('✖ Error:', TerminalColors.RED)} Please enter a numeric value."
            )
            continue

        try:
            val = float(raw)
        except ValueError:
            print(
                f"  {colored('✖ Error:', TerminalColors.RED)} '{raw}' is not a valid number."
            )
            continue

        if min_val is not None and val < min_val:
            print(
                f"  {colored('✖ Error:', TerminalColors.RED)} Value {val} is below minimum allowed ({min_val})."
            )
            continue

        if max_val is not None and val > max_val:
            print(
                f"  {colored('✖ Error:', TerminalColors.RED)} Value {val} exceeds maximum allowed ({max_val})."
            )
            continue

        return round(val, 2)


def prompt_choice(
    prompt_text: str,
    choices: List[str],
    choice_labels: Optional[Dict[str, str]] = None,
    default: Optional[str] = None,
) -> str:
    """
    Presents a numbered or typed list of choices, validating selection.
    """
    print(f"\n{colored(prompt_text, TerminalColors.BOLD)}")
    for idx, c in enumerate(choices, 1):
        label = choice_labels.get(c, c) if choice_labels else c
        is_def = " (Default)" if default and c.lower() == default.lower() else ""
        print(f"  [{colored(str(idx), TerminalColors.GREEN)}] {label}{colored(is_def, TerminalColors.GRAY)}")

    while True:
        try:
            raw = input(
                f"{colored('Select option', TerminalColors.CYAN)} (1–{len(choices)}): "
            ).strip()
        except (KeyboardInterrupt, EOFError):
            print(f"\n{colored('Input cancelled.', TerminalColors.YELLOW)}")
            return default if default else choices[0]

        if not raw and default is not None:
            return default

        # Check by numeric index
        if raw.isdigit():
            idx_chosen = int(raw)
            if 1 <= idx_chosen <= len(choices):
                return choices[idx_chosen - 1]

        # Check by exact string match (case-insensitive)
        for c in choices:
            if c.lower() == raw.lower():
                return c

        print(
            f"  {colored('✖ Error:', TerminalColors.RED)} Invalid choice '{raw}'. Enter a number from 1 to {len(choices)}."
        )


def prompt_bool(prompt_text: str, default: bool = True) -> bool:
    """
    Defensively prompts for a yes/no boolean decision.
    """
    def_str = "Y/n" if default else "y/N"
    full_prompt = f"{colored(prompt_text, TerminalColors.CYAN)} [{def_str}]: "

    while True:
        try:
            raw = input(full_prompt).strip().lower()
        except (KeyboardInterrupt, EOFError):
            return default

        if not raw:
            return default

        if raw in ("y", "yes", "true", "1"):
            return True
        elif raw in ("n", "no", "false", "0"):
            return False
        else:
            print(
                f"  {colored('✖ Error:', TerminalColors.RED)} Please enter 'y' for Yes or 'n' for No."
            )


def prompt_date(prompt_text: str, default_today: bool = True) -> str:
    """
    Defensively prompts for an ISO date (YYYY-MM-DD) with calendar validation.
    """
    today_str = datetime.date.today().isoformat()
    hint = f" [{today_str}]" if default_today else " (YYYY-MM-DD)"
    full_prompt = f"{colored(prompt_text, TerminalColors.CYAN)}{hint}: "

    while True:
        try:
            raw = input(full_prompt).strip()
        except (KeyboardInterrupt, EOFError):
            return today_str

        if not raw and default_today:
            return today_str

        if not raw:
            print(
                f"  {colored('✖ Error:', TerminalColors.RED)} Date cannot be blank."
            )
            continue

        try:
            parsed = datetime.date.fromisoformat(raw)
            # Boundary checks: date should be reasonable (e.g. 2000 to 2050)
            if parsed.year < 2000 or parsed.year > 2050:
                print(
                    f"  {colored('✖ Error:', TerminalColors.RED)} Year must be between 2000 and 2050."
                )
                continue
            return parsed.isoformat()
        except ValueError:
            print(
                f"  {colored('✖ Error:', TerminalColors.RED)} Invalid date '{raw}'. Please use format YYYY-MM-DD."
            )


# Schema validation specification for raw dictionaries (bulk import & persistence)
FIELD_CONSTRAINTS: Dict[str, Dict[str, Any]] = {
    "date": {"type": "date", "required": True},
    "household_name": {"type": "str", "min_len": 1, "max_len": 80, "required": True},
    "household_size": {"type": "int", "min": 1, "max": 30, "required": True},
    "shower_count": {"type": "int", "min": 0, "max": 50, "required": False, "default": 2},
    "shower_duration_min": {"type": "float", "min": 0.0, "max": 120.0, "required": False, "default": 8.0},
    "showerhead_type": {
        "type": "choice",
        "choices": ["low_flow", "standard", "high_pressure"],
        "required": False,
        "default": "standard",
    },
    "flush_count": {"type": "int", "min": 0, "max": 100, "required": False, "default": 8},
    "toilet_type": {
        "type": "choice",
        "choices": ["ultra_low_flow", "dual_flush", "standard"],
        "required": False,
        "default": "standard",
    },
    "faucet_runtime_min": {"type": "float", "min": 0.0, "max": 300.0, "required": False, "default": 12.0},
    "faucet_aerator": {"type": "bool", "required": False, "default": False},
    "dishwashing_method": {
        "type": "choice",
        "choices": ["dishwasher", "handwash"],
        "required": False,
        "default": "handwash",
    },
    "dishwashing_cycles": {"type": "float", "min": 0.0, "max": 20.0, "required": False, "default": 1.0},
    "laundry_loads_per_week": {"type": "float", "min": 0.0, "max": 50.0, "required": False, "default": 3.0},
    "washing_machine_type": {
        "type": "choice",
        "choices": ["high_efficiency", "front_load", "top_load"],
        "required": False,
        "default": "top_load",
    },
    "garden_irrigation_min": {"type": "float", "min": 0.0, "max": 480.0, "required": False, "default": 0.0},
    "irrigation_type": {
        "type": "choice",
        "choices": ["none", "drip", "hose", "sprinkler"],
        "required": False,
        "default": "none",
    },
    "car_wash_count_weekly": {"type": "float", "min": 0.0, "max": 20.0, "required": False, "default": 0.0},
    "cooking_drinking_liters": {"type": "float", "min": 0.0, "max": 200.0, "required": False, "default": 12.0},
}


def validate_record_dict(data: Dict[str, Any]) -> Tuple[bool, List[str], Dict[str, Any]]:
    """
    Validates a raw dictionary (e.g. from CSV or JSON row), performing type conversions
    and range enforcement. Returns (is_valid, list_of_error_strings, sanitized_dict).
    """
    errors: List[str] = []
    sanitized: Dict[str, Any] = {}

    for field, rule in FIELD_CONSTRAINTS.items():
        raw_val = data.get(field)
        if raw_val is None or (isinstance(raw_val, str) and not raw_val.strip()):
            if rule.get("required"):
                errors.append(f"Missing required field '{field}'.")
                continue
            else:
                sanitized[field] = rule.get("default")
                continue

        ftype = rule["type"]
        try:
            if ftype == "date":
                val_str = str(raw_val).strip()
                parsed = datetime.date.fromisoformat(val_str)
                sanitized[field] = parsed.isoformat()

            elif ftype == "str":
                val_str = str(raw_val).strip()
                if len(val_str) < rule.get("min_len", 0):
                    errors.append(f"'{field}' length {len(val_str)} is below min {rule.get('min_len')}.")
                elif len(val_str) > rule.get("max_len", 1000):
                    errors.append(f"'{field}' length {len(val_str)} exceeds max {rule.get('max_len')}.")
                else:
                    sanitized[field] = val_str

            elif ftype == "int":
                val_int = int(float(raw_val))
                if "min" in rule and val_int < rule["min"]:
                    errors.append(f"'{field}' value {val_int} is below min {rule['min']}.")
                elif "max" in rule and val_int > rule["max"]:
                    errors.append(f"'{field}' value {val_int} exceeds max {rule['max']}.")
                else:
                    sanitized[field] = val_int

            elif ftype == "float":
                val_flt = float(raw_val)
                if "min" in rule and val_flt < rule["min"]:
                    errors.append(f"'{field}' value {val_flt} is below min {rule['min']}.")
                elif "max" in rule and val_flt > rule["max"]:
                    errors.append(f"'{field}' value {val_flt} exceeds max {rule['max']}.")
                else:
                    sanitized[field] = round(val_flt, 2)

            elif ftype == "bool":
                if isinstance(raw_val, bool):
                    sanitized[field] = raw_val
                elif isinstance(raw_val, str):
                    sanitized[field] = raw_val.strip().lower() in ("true", "1", "yes", "y")
                else:
                    sanitized[field] = bool(raw_val)

            elif ftype == "choice":
                val_str = str(raw_val).strip().lower()
                valid_choices = [c.lower() for c in rule["choices"]]
                if val_str not in valid_choices:
                    errors.append(
                        f"'{field}' value '{raw_val}' is invalid. Allowed: {rule['choices']}."
                    )
                else:
                    sanitized[field] = val_str

        except (ValueError, TypeError) as e:
            errors.append(f"Invalid format for '{field}': '{raw_val}' ({e}).")

    # Pass through optional fields
    for opt_field in ["record_id", "postal_code", "notes"]:
        if opt_field in data:
            sanitized[opt_field] = str(data[opt_field]).strip()

    is_valid = len(errors) == 0
    return is_valid, errors, sanitized
