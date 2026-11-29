import ast
import re

import pandas as pd

MEAL_TAG_PATTERN = re.compile(
    r"\b(?:breakfasts?|brunch(?:es)?|lunch(?:es)?|dinners?|desserts?|suppers?)\b"
)


def _to_text(value):
    if value is None:
        return ""

    if isinstance(value, (list, tuple)):
        return " ".join(filter(None, (_to_text(item) for item in value)))

    if pd.isna(value):
        return ""

    if isinstance(value, str):
        stripped = value.strip()

        # Safely parse strings that represent lists, such as "['1 cup flour']".
        if stripped.startswith("[") and stripped.endswith("]"):
            try:
                parsed = ast.literal_eval(stripped)
            except (SyntaxError, ValueError):
                pass
            else:
                if isinstance(parsed, (list, tuple)):
                    return _to_text(parsed)

        return value

    return str(value)


def clean_recipe_text(title, description="", ingredients="", directions=""):
    title_text = _to_text(title)
    parts = [
        title_text,
        title_text,  # Repeat the title to give it extra weight.
        _to_text(description),
        _to_text(ingredients),
        _to_text(directions),
    ]

    text = " ".join(part for part in parts if part).lower()
    text = re.sub(r"[^\w\s]", " ", text)
    text = MEAL_TAG_PATTERN.sub(" ", text)
    return re.sub(r"\s+", " ", text).strip()