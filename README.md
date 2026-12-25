# Predicting Coral Reef Recovery After Marine Heatwaves

Work in progress for the MIT THINK proposal.

**Research question:** Can machine learning use satellite-derived environmental data to predict how well coral reefs recover (regain live coral cover) after marine heatwaves?

**Hypothesis:** A model that combines heat stress with additional satellite-derived indicators will predict recovery more accurately than a model using heat-stress metrics alone, on reefs from regions not used for training.

**Recovery** is defined as the proportion of the live coral cover lost during a heatwave that a reef regains within a fixed number of years.

## Data

`data/raw/DATA_SET_UN_CLEANED__csv_.csv` is the summary table of the Heatwaves and Coral-Recovery Database (HeatCRD), hosted by BCO-DMO (dataset 933334). It has one row per coral survey, with coral cover, site descriptors, and thermal-stress metrics.

Source paper: van Woesik, R., & Kratochwill, C. (2024). A global database on coral recovery following marine heatwaves. *Scientific Data, 11*. https://doi.org/10.1038/s41597-024-03221-3

The raw file is unchanged except that it was exported from Apple Numbers to CSV. Its first line is a title, which the script skips. Check the data license at BCO-DMO before sharing this repository publicly.

## Repository layout

```
data/raw/          original data, never edited
data/processed/    outputs of the cleaning script
scripts/           pipeline scripts, run in order
requirements.txt   Python packages
```

## Step 1: cleaning (`scripts/01_clean_heatcrd.py`)

```
pip install -r requirements.txt
python scripts/01_clean_heatcrd.py
```

It produces three files in `data/processed/`:

| File | What it is |
|---|---|
| `heatcrd_errors_removed.csv` | Raw data minus clear errors |
| `heatcrd_no_outliers.csv` | Errors removed, plus rows with outliers |
| `removed_rows_log.csv` | Every removed row, with the reason |

**Errors removed (14 rows):** missing coral cover (2), duplicated Sample_IDs with conflicting values (6), coordinates clearly inland (6). No impossible cover values, coordinates, depths, or years were found.

**Outliers:** a row is removed if any of eight columns falls outside 1.5 x IQR of the quartiles (depth, distance to shore, turbidity, windspeed, two maximum heat-stress columns, hard coral cover, macroalgal cover). This removes 9,927 rows. Setting `IQR_K = 3` in the script keeps more data.

| Dataset | Rows | Sites with 2+ surveys |
|---|---|---|
| Raw | 29,208 | 4,167 |
| Errors removed | 29,194 | 4,163 |
| No outliers | 19,267 | 3,004 |

Outlier removal deletes many real reefs, such as offshore reefs and very healthy or algae-dominated sites, so results should be compared with and without it.

## Planned steps

2. Build recovery labels (proportion of lost cover regained)
3. Add satellite-derived variables
4. Split by region
5. Train and compare a heat-only model and a multi-indicator model
6. Interpret and map

## AI assistance

The scripts were written with help from Claude (Anthropic, Sonnet 5.5) and reviewed by [your name].
