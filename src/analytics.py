import logging
import pandas as pd
from difflib import get_close_matches
from typing import Optional

from config import (
    DATASET_PATH,
    COL_TECH,
    COL_KPI_NAME,
    COL_DATE,
    COL_UNIT,
    CIRCLE_COLUMNS,
)

logger = logging.getLogger("kpi_analytics.analytics")

# Data loading
_df: Optional[pd.DataFrame] = None 


def load_dataset(path: str = DATASET_PATH) -> pd.DataFrame:
    global _df
    if _df is not None:
        logger.debug("Returning cached dataset (%d rows).", len(_df))
        return _df

    logger.info("Loading dataset from: %s", path)
    try:
        _df = pd.read_csv(path)
        logger.info("Dataset loaded — %d rows, %d columns.", *_df.shape)
    except FileNotFoundError:
        logger.critical("Dataset not found at %s", path)
        raise SystemExit(
            f"\n[ERROR] Dataset not found at:\n  {path}\n"
            "Place dataset.csv inside the data/ directory and retry."
        )
    except Exception as exc:
        logger.critical("Failed to load dataset: %s", exc)
        raise SystemExit(f"\n[ERROR] Could not read dataset: {exc}")

    return _df

def list_kpi_names() -> list[str]:
    df = load_dataset()
    names = sorted(df[COL_KPI_NAME].dropna().unique().tolist())
    logger.debug("list_kpi_names → %d names", len(names))
    return names


def list_technologies() -> list[str]:
    df = load_dataset()
    return sorted(df[COL_TECH].dropna().unique().tolist())


def list_circles() -> list[str]:
    return sorted(CIRCLE_COLUMNS)

# Autocomplete (Bonus 1)
def suggest_kpi_names(partial: str, max_suggestions: int = 5) -> list[str]:
    all_names = list_kpi_names()
    partial_lower = partial.strip().lower()

    hits = [n for n in all_names if partial_lower in n.lower()]

    if hits:
        logger.debug("suggest_kpi_names('%s') → %d substring hits", partial, len(hits))
        return hits[:max_suggestions]
  
    fuzzy = get_close_matches(partial, all_names, n=max_suggestions, cutoff=0.3)
    logger.debug("suggest_kpi_names('%s') → %d fuzzy hits", partial, len(fuzzy))
    return fuzzy

# Core KPI query
def query_kpi(
    kpi_name: str,
    technology: str,
    circle: str,
) -> dict:
   
    df = load_dataset()

    logger.info(
        "query_kpi called — KPI: '%s', Tech: '%s', Circle: '%s'",
        kpi_name, technology, circle,
    )

    # Validate KPI name
    kpi_map = {k.lower(): k for k in list_kpi_names()}
    resolved_kpi = kpi_map.get(kpi_name.strip().lower())
    if resolved_kpi is None:
        suggestions = suggest_kpi_names(kpi_name)
        msg = "KPI not found. Please select a KPI from the available list."
        if suggestions:
            msg += f"\n  Did you mean?\n" + "\n".join(f"    • {s}" for s in suggestions)
        logger.warning("KPI not found: '%s'", kpi_name)
        return {"status": "error", "message": msg}

    # Validate technology
    tech_map = {t.lower(): t for t in list_technologies()}
    resolved_tech = tech_map.get(technology.strip().lower())
    if resolved_tech is None:
        logger.warning("Technology not found: '%s'", technology)
        return {
            "status": "error",
            "message": (
                f"Technology '{technology}' not found. "
                f"Available: {', '.join(list_technologies())}"
            ),
        }

    # Validate circle
    circle_upper = circle.strip().upper()
    if circle_upper not in [c.upper() for c in CIRCLE_COLUMNS]:
        logger.warning("Circle not found: '%s'", circle)
        return {
            "status": "error",
            "message": (
                f"Circle '{circle}' not found. "
                f"Available: {', '.join(sorted(CIRCLE_COLUMNS))}"
            ),
        }

    # Filter dataframe
    mask = (
        (df[COL_KPI_NAME].str.strip() == resolved_kpi)
        & (df[COL_TECH].str.strip() == resolved_tech)
    )
    subset = df[mask]

    if subset.empty:
        logger.warning(
            "No rows match KPI='%s', Tech='%s'", resolved_kpi, resolved_tech
        )
        return {
            "status": "error",
            "message": (
                f"No data found for KPI '{resolved_kpi}' with Technology '{resolved_tech}'."
            ),
        }

    # Extract circle value
    # Find the actual column name (case-insensitive)
    col_match = next(
        (c for c in CIRCLE_COLUMNS if c.upper() == circle_upper), None
    )

    if col_match not in subset.columns:
        return {
            "status": "error",
            "message": f"Column for circle '{circle_upper}' not present in dataset.",
        }

    values = subset[col_match].dropna()

    if values.empty:
        value = None
    elif len(values) == 1:
        value = round(float(values.iloc[0]), 4)
    else:
        # Multiple rows — return the most recent date's value
        if COL_DATE in subset.columns:
            try:
                latest_row = (
                    subset.assign(_parsed_date=pd.to_datetime(subset[COL_DATE], dayfirst=True))
                    .sort_values("_parsed_date", ascending=False)
                    .iloc[0]
                )
                value = (
                    round(float(latest_row[col_match]), 4)
                    if pd.notna(latest_row[col_match])
                    else None
                )
            except Exception:
                value = round(float(values.mean()), 4)
        else:
            value = round(float(values.mean()), 4)

    # Collect metadata  
    first_row = subset.iloc[0]
    unit = str(first_row.get(COL_UNIT, "")).strip() or "N/A"
    date = str(first_row.get(COL_DATE, "")).strip() or "N/A"

    logger.info(
        "query_kpi result — KPI: '%s', Tech: '%s', Circle: '%s', Value: %s",
        resolved_kpi, resolved_tech, circle_upper, value,
    )

    return {
        "status": "ok",
        "kpi_name": resolved_kpi,
        "technology": resolved_tech,
        "circle": circle_upper,
        "value": value,
        "unit": unit,
        "date": date,
        "rows_found": len(subset),
    }
