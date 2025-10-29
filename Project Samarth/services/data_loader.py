import os
import pandas as pd
from typing import Tuple, Dict


def load_rainfall_data(file_path: str) -> Tuple[pd.DataFrame, Dict[str, str]]:
    """
    Load and normalize the rainfall dataset.

    - Drops summary rows like 'Average'
    - Drops obvious index column (e.g., 'S.No') if present
    - Coerces numeric columns to numeric
    - Derives 'Annual_Rainfall_mm' from the "Total Actual Rainfall ..." column if not present
    - Adds a 'State' column as 'Tamil Nadu' if missing (dataset provided is TN districts)
    - Adds helper normalized columns 'district_norm' and 'state_norm' for matching

    Returns: (df, meta)
        df: cleaned DataFrame
        meta: dict with keys: 'source_note', 'annual_col'
    """
    df = pd.read_csv(file_path)

    # Strip whitespace from column names
    df.columns = [c.strip() for c in df.columns]

    # Remove summary rows (e.g., 'Average') if any
    if 'District' in df.columns:
        summary_mask = df['District'].astype(str).str.contains('Average', case=False, na=False)
        df = df[~summary_mask].copy()

    # Drop obvious index columns if present
    for idx_col in ('S.No', 'S No', 'S_No', 'SNo'):
        if idx_col in df.columns:
            df.drop(columns=[idx_col], inplace=True)

    # Determine the annual rainfall column
    annual_col = None
    # If already present with expected name
    if 'Annual_Rainfall_mm' in df.columns:
        annual_col = 'Annual_Rainfall_mm'
    else:
        # Try to find a column that starts with 'Total Actual Rainfall'
        candidates = [c for c in df.columns if c.lower().startswith('total actual rainfall')]
        if candidates:
            annual_col = candidates[0]
            df['Annual_Rainfall_mm'] = pd.to_numeric(df[annual_col], errors='coerce')
            annual_col = 'Annual_Rainfall_mm'
        else:
            # Fallback: try common names
            for c in df.columns:
                if c.lower() in {'annual_rainfall', 'annual rainfall', 'annual_rainfall_mm'}:
                    df['Annual_Rainfall_mm'] = pd.to_numeric(df[c], errors='coerce')
                    annual_col = 'Annual_Rainfall_mm'
                    break
    if annual_col is None:
        raise ValueError("Could not determine the annual rainfall column from the CSV.")

    # Ensure numeric columns are numeric where possible
    non_num_cols = {'District', 'State'}
    for c in df.columns:
        if c not in non_num_cols:
            df[c] = pd.to_numeric(df[c], errors='coerce')

    # Add State if missing
    if 'State' not in df.columns:
        df['State'] = 'Unknown'

    # Add normalized helper columns
    df['district_norm'] = df['District'].astype(str).str.strip().str.casefold()
    df['state_norm'] = df['State'].astype(str).str.strip().str.casefold()

    meta = {
        'source_note': f"Source: {os.path.basename(file_path)} (IMD Data - data.gov.in).",
        'annual_col': 'Annual_Rainfall_mm',
        'states_available': sorted(df['State'].dropna().unique().tolist()),
    }

    return df.reset_index(drop=True), meta


__all__ = ["load_rainfall_data"]