# rinseframe: Planning Notes (Phase 1)

**Group 1**

## Project focus
A small object-oriented Python library for cleaning pandas DataFrames.

## Planned features
1. Missing value handling: drop rows or fill values (mean, median, mode, constant).
2. Duplicate removal: find and remove duplicate rows.
3. Outlier handling: detect outliers with the IQR rule, then drop or clip them.
4. Pipeline: chain cleaners and run them in order of priority.
5. Data quality summary: a quick overview of rows, missing values and duplicates.

## Class design
See `class_diagram.png`. `Cleaner` is the abstract parent of three cleaners, and `Pipeline` contains them.

## Roles
| Member | Responsibility |
|---|---|
| Ran Aikeen H. Chavez (leader) | Coordination, planning document, pull request review |
| John Lloyd S. Albacite | DuplicateCleaner, repository |
| Danica Violla S. Amper | MissingValueCleaner |
| Hannah Grace Q. Billones | OutlierCleaner |
| LJ D. Rivas | Pipeline and README |
