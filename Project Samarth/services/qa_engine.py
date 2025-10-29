import re
import pandas as pd
from typing import Optional, Tuple, Dict, Any


def _extract_n(q: str, default_top: int = 5) -> Tuple[Optional[int], Optional[str]]:
    top = re.search(r"\btop\s+(\d+)", q)
    low = re.search(r"\b(?:lowest|bottom)\s+(\d+)", q)
    if low:
        return int(low.group(1)), 'lowest'
    if top:
        return int(top.group(1)), 'top'
    if re.search(r"\b(lowest|bottom)\b", q):
        return default_top, 'lowest'
    if re.search(r"\btop\b", q):
        return default_top, 'top'
    return None, None


def _find_district(q_norm: str, df: pd.DataFrame) -> Optional[pd.Series]:
    for d in df['district_norm'].unique():
        if d and d in q_norm:
            # If multiple rows share a district name across states, prefer exact match;
            # otherwise just return the first occurrence.
            rows = df[df['district_norm'] == d]
            return rows.iloc[0]
    return None


_STATE_PATTERN = re.compile(
    r"\b(andhra pradesh|arunachal pradesh|assam|bihar|chhattisgarh|goa|gujarat|haryana|himachal pradesh|jharkhand|karnataka|kerala|madhya pradesh|maharashtra|manipur|meghalaya|mizoram|nagaland|odisha|punjab|rajasthan|sikkim|tamil nadu|telangana|tripura|uttar pradesh|uttarakhand|west bengal|jammu(?: and)? kashmir|ladakh|delhi)\b",
    re.IGNORECASE,
)


def _extract_state(q_norm: str) -> Optional[str]:
    m = _STATE_PATTERN.search(q_norm)
    if not m:
        return None
    return m.group(1).casefold().strip()


def get_answer(question: str, df: pd.DataFrame, meta: Dict[str, Any]) -> Tuple[str, Optional[Dict[str, Any]]]:
    """
    Return (answer, chart) given a user question, dataframe and meta info.
    Chart is an optional payload for Chart.js with keys: type, labels, values, title.
    """
    if not isinstance(question, str) or not question.strip():
        return "Please type a question about rainfall.", None

    q = question.strip()
    q_norm = q.casefold()
    annual_col = meta.get('annual_col', 'Annual_Rainfall_mm')
    source = meta.get('source_note', '')
    states_available = [str(s).casefold() for s in meta.get('states_available', [])]
    state_in_q = _extract_state(q_norm)

    # If a specific state is mentioned but isn't in the dataset, inform user
    if state_in_q and states_available and state_in_q not in states_available:
        pretty_state = state_in_q.title()
        pretty_avail = ', '.join(sorted({s.title() for s in states_available if s and s != 'unknown'})) or 'Unknown'
        return (
            f"Sorry, I couldn't find data for {pretty_state} in this dataset. Available states: {pretty_avail}. {source}".strip(),
            None,
        )

    # District-specific rainfall query
    district_row = _find_district(q_norm, df)
    if district_row is not None and re.search(r"\b(rain|rainfall|mm|amount|total)\b", q_norm):
        value = float(district_row[annual_col])
        st = district_row.get('State', 'Unknown')
        ans = f"{district_row['District']} ({st}): {value:.1f} mm total annual rainfall."
        return f"{ans} {source}".strip(), None

    # Average queries
    if re.search(r"\b(avg|average|mean)\b", q_norm):
        if state_in_q:
            sub = df[df['state_norm'] == state_in_q]
            if sub.empty:
                pretty_state = state_in_q.title()
                return f"No rows found for {pretty_state} in this dataset. {source}".strip(), None
            mean_val = float(sub[annual_col].mean())
            return f"Average annual rainfall in {state_in_q.title()}: {mean_val:.1f} mm. {source}".strip(), None
        else:
            mean_val = float(df[annual_col].mean())
            return f"Average annual rainfall across available districts: {mean_val:.1f} mm. {source}".strip(), None

    # Highest rainfall district
    if re.search(r"\b(highest|max|maximum)\b", q_norm):
        target = df[df['state_norm'] == state_in_q] if state_in_q else df
        if target.empty:
            return f"No matching data for that request. {source}".strip(), None
        row = target.loc[target[annual_col].idxmax()]
        st = row.get('State', 'Unknown')
        return f"Highest annual rainfall: {row['District']} ({st}) with {float(row[annual_col]):.1f} mm. {source}".strip(), None

    # Lowest rainfall district (not the top/bottom list query)
    if re.search(r"\b(lowest|min|minimum)\b", q_norm) and not re.search(r"\b(top|bottom)\s*\d+", q_norm):
        target = df[df['state_norm'] == state_in_q] if state_in_q else df
        if target.empty:
            return f"No matching data for that request. {source}".strip(), None
        row = target.loc[target[annual_col].idxmin()]
        st = row.get('State', 'Unknown')
        return f"Lowest annual rainfall: {row['District']} ({st}) with {float(row[annual_col]):.1f} mm. {source}".strip(), None

    # Top/Lowest N lists
    n, mode = _extract_n(q_norm)
    if n and mode:
        n = max(1, min(int(n), 25))
        target = df[df['state_norm'] == state_in_q] if state_in_q else df
        if target.empty:
            return f"No matching data for that request. {source}".strip(), None
        if mode == 'top':
            ranked = target.sort_values(annual_col, ascending=False).head(n)
            title = f"Top {n} districts by annual rainfall (mm)" + (f" — {state_in_q.title()}" if state_in_q else "")
        else:
            ranked = target.sort_values(annual_col, ascending=True).head(n)
            title = f"Lowest {n} districts by annual rainfall (mm)" + (f" — {state_in_q.title()}" if state_in_q else "")

        labels = ranked['District'].tolist()
        values = [float(v) for v in ranked[annual_col].tolist()]
        # Include state in text list to avoid ambiguity
        listing = '; '.join([f"{d} ({s}): {v:.1f} mm" for d, s, v in zip(labels, ranked['State'].tolist(), values)])
        answer = f"{title}: {listing}. {source}".strip()
        chart = {
            'type': 'bar',
            'labels': labels,
            'values': values,
            'title': title,
        }
        return answer, chart

    # Help fallback
    help_text = (
        "Try questions like: "
        "'What is the average rainfall in Maharashtra?', "
        "'Which district had the highest rainfall in Karnataka?', "
        "'Top 5 districts with lowest rainfall in Maharashtra', "
        "'Rainfall in Pune'."
    )
    return f"{help_text} {source}".strip(), None


__all__ = ["get_answer"]