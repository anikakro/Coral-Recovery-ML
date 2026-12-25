# Predicting Coral Reef Recovery After Marine Heatwaves

Work in progress for the MIT THINK proposal.

**Research question:** Can machine learning use satellite-derived environmental data to predict how well coral reefs recover (regain live coral cover) after marine heatwaves?

**Hypothesis:**A machine-learning model that combines heat stress with additional satellite-derived environmental indicators will predict recovery after marine heatwaves more accurately than a model using heat-stress metrics alone. Here, recovery is the proportion of the live coral cover lost during a heatwave that a reef regains within a fixed number of years. I will test this hypothesis on reefs from regions not used to train either model.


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
Planned Steps 
1. Prepare the data. I will download the Heatwaves and Coral-Recovery Database (HeatCRD; van Woesik & Kratochwill, 2024) and write scripts, with help from an AI assistant (Claude, Anthropic), that check for clear errors: impossible cover values, coordinates on land, missing dates, and duplicates. Clear errors will be removed, and the scripts will save a log of everything flagged so the process can be rerun. Unusually fast or slow recoveries are not errors, so I will keep them, flag them using a rule written before modeling, and run the analysis with and without them.
2.  Build the recovery labels. For each reef surveyed before and after a heatwave (DHW ≥ 4), I will calculate the coral cover lost (cover before the heatwave minus the first cover afterward) and the proportion of that loss regained by the end of a fixed window. I will keep only reefs that lost at least 20% of their cover. After counting how many reefs have surveys at each interval, I will test windows of 3, 5, and 10 years and choose the main window from those counts.
3.   Extract satellite variables. For each reef, I will pull heat stress from NOAA Coral Reef Watch and additional indicators from NASA ocean-color and sea-surface temperature archives, using the pixel nearest each site. I will use only information available by the end of the heatwave, so the model is a true forecast of recovery.
4.    Split by region. I will group reefs by the marine realms recorded in HeatCRD, train on all but one realm, test on the realm left out, and repeat for each realm.
5. Train and compare. I will train the heat-only and full random forest models with identical settings, tuning only within the training regions. I will compare their errors on the held-out regions (RMSE and R²) against each other and against a baseline that always predicts the average recovery. I will repeat this across the recovery windows and loss thresholds to check that the conclusions don't depend on one choice.
6.  Interpret and map. I will rank variables by permutation importance and map predicted recovery potential for regions covered by the training data.
7.   Share. All code will be documented and stored on GitHub.


## AI assistance

The scripts were written with help from Claude (Anthropic, Sonnet 5.5) and reviewed by Anika Krothapalli
