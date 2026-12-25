"""
01_clean_heatcrd.py
Step 1 of the coral-recovery pipeline: clean the HeatCRD summary table.
Run from the repository root:  python scripts/01_clean_heatcrd.py

What it does
  1. Reads the raw CSV (the first line of the file is a title, so we skip it).
  2. Removes clear ERRORS   -> heatcrd_errors_removed.csv
  3. Removes statistical OUTLIERS from the errors-removed data
                            -> heatcrd_no_outliers.csv
  4. Logs every removed row and the reason -> removed_rows_log.csv

The raw file is never changed. Re-run the script after changing any rule
below and everything is rebuilt, so the cleaning is reproducible.
"""
import pandas as pd
from global_land_mask import globe   # pip install global-land-mask

# ---------------------------------------------------------------- settings
RAW_CSV = "data/raw/DATA_SET_UN_CLEANED__csv_.csv"
OUT_DIR = "data/processed"

IQR_K = 1.5          # outlier fence: Q1 - K*IQR and Q3 + K*IQR (1.5 = standard, 3 = "extreme only")
OUTLIER_COLUMNS = [  # numeric columns tested for outliers
    "Depth", "Distance_to_shore", "Turbidity", "Windspeed",
    "SSTA_DHWMax", "TSA_DHWMax",
    "Percent_Hard_Coral_Cover", "Percent_Macroalgal_Cover",
]
INLAND_STEP = 0.05   # ~5 km. A point counts as "clearly inland" only if it AND its
                     # 8 neighbours at +/- this many degrees are all land.
# ------------------------------------------------------------------------

df = pd.read_csv(RAW_CSV, skiprows=1, low_memory=False)
print(f"Raw rows: {len(df)}")
removed = []   # collect (row index, stage, reason, detail)


def flag(mask, stage, reason, detail=""):
    """Record every row in mask as removed and return the mask."""
    for idx in df.index[mask]:
        removed.append((idx, stage, reason, detail))
    print(f"  {stage:8s} {reason:45s} {int(mask.sum()):6d} rows")
    return mask


# ------------------------------------------------ stage 1: clear errors
print("\nStage 1: errors")
err = pd.Series(False, index=df.index)

# a) the core measurement is missing
err |= flag(df["Percent_Hard_Coral_Cover"].isna(), "error", "missing hard coral cover")

# b) impossible values
err |= flag((df["Percent_Hard_Coral_Cover"] < 0) | (df["Percent_Hard_Coral_Cover"] > 100),
            "error", "hard coral cover outside 0-100")
err |= flag((df["Percent_Macroalgal_Cover"] < 0) | (df["Percent_Macroalgal_Cover"] > 100),
            "error", "macroalgal cover outside 0-100")
err |= flag(~df["Latitude_Degrees"].between(-90, 90) | ~df["Longitude_Degrees"].between(-180, 180),
            "error", "impossible coordinates")
err |= flag(df["Depth"] < 0, "error", "negative depth")
err |= flag(~df["Date_Year"].between(1970, 2025), "error", "year missing or out of range")

# c) duplicated sample IDs (each Sample_ID should appear once; a repeated ID with
#    different values is ambiguous, so all copies are removed)
err |= flag(df["Sample_ID"].duplicated(keep=False), "error", "duplicated Sample_ID")

# d) exact duplicate rows
err |= flag(df.duplicated(keep="first"), "error", "exact duplicate row")

# e) coordinates clearly inland (point and all 8 neighbours ~5 km away are land).
#    Coordinates are rounded to 0.01 deg (~1 km), so reefs next to coasts often land on
#    a land pixel; only the clearly inland points are treated as errors.
lat, lon = df["Latitude_Degrees"].values, df["Longitude_Degrees"].values
inland = globe.is_land(lat, lon)
for dy in (-INLAND_STEP, 0, INLAND_STEP):
    for dx in (-INLAND_STEP, 0, INLAND_STEP):
        la = (lat + dy).clip(-89.99, 89.99)      # stay inside valid latitudes
        lo = ((lon + dx + 180) % 360) - 180      # wrap longitude across the date line
        inland &= globe.is_land(la, lo)
err |= flag(pd.Series(inland, index=df.index), "error", "coordinates clearly inland (>~5 km from sea)")

# Not removed, only reported: month/day missing (the year is always present)
print(f"  (kept) rows missing month or day: {int(df['Date_Month'].isna().sum())}  "
      f"- year is present for every row, so these are kept")

clean = df[~err].copy()
print(f"\nRows after removing errors: {len(clean)}")

# -------------------------------------------- stage 2: statistical outliers
print(f"\nStage 2: outliers (IQR fence, k = {IQR_K})")
out = pd.Series(False, index=clean.index)
why = {i: [] for i in clean.index}
for col in OUTLIER_COLUMNS:
    s = pd.to_numeric(clean[col], errors="coerce")
    q1, q3 = s.quantile([0.25, 0.75])
    lo, hi = q1 - IQR_K * (q3 - q1), q3 + IQR_K * (q3 - q1)
    m = (s < lo) | (s > hi)          # missing values are never counted as outliers
    for i in clean.index[m]:
        why[i].append(col)
    print(f"  {col:26s} fence [{lo:10.2f}, {hi:11.2f}]  flagged {int(m.sum()):5d}")
    out |= m
for i in clean.index[out]:
    removed.append((i, "outlier", "outside IQR fence", ", ".join(why[i])))
print(f"  rows with at least one outlier value: {int(out.sum())}")

no_out = clean[~out].copy()
print(f"Rows after removing outliers: {len(no_out)}")

# ------------------------------------------------------------- save files
clean.to_csv(f"{OUT_DIR}/heatcrd_errors_removed.csv", index=False)
no_out.to_csv(f"{OUT_DIR}/heatcrd_no_outliers.csv", index=False)

log = pd.DataFrame(removed, columns=["row_index", "stage", "reason", "detail"])
log.insert(1, "Site_ID", df.loc[log["row_index"], "Site_ID"].values)
log.insert(2, "Sample_ID", df.loc[log["row_index"], "Sample_ID"].values)
log.drop(columns="row_index").to_csv(f"{OUT_DIR}/removed_rows_log.csv", index=False)

# ------------------------------------------------ what it means for the project
print("\nSites with repeated surveys (needed to measure recovery):")
for name, d in [("raw", df), ("errors removed", clean), ("no outliers", no_out)]:
    n = d.groupby("Site_ID").size()
    print(f"  {name:15s} rows {len(d):6d} | sites {len(n):6d} | "
          f">=2 surveys {int((n >= 2).sum()):5d} | >=3 surveys {int((n >= 3).sum()):5d}")
