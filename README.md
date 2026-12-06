[README.md](https://github.com/user-attachments/files/35926114/README.md)
# rinseframe

A small object-oriented Python library for cleaning pandas DataFrames.
Built for our OOP Final Project (Phases 1-2: planning and core OOP development).

## Features
- `MissingValueCleaner` - drop or fill missing values (mean, median, mode, constant)
- `DuplicateCleaner` - find and remove duplicate rows
- `OutlierCleaner` - detect outliers with the IQR rule, then drop or clip them
- `Pipeline` - chain cleaners together and run them in order
- `summarize()` - quick data-quality overview of any DataFrame

## Good to know
- `mean` and `median` skip text columns; use `mode` or `constant` for those.
- `OutlierCleaner()` checks every numeric column, including numeric IDs. Pass `columns=[...]` to choose.
- `OutlierCleaner` skips True/False columns.

## Installation (for development)
```bash
git clone https://github.com/albacitejohnlloyd87-cell/rinseframe.git
cd rinseframe
pip install -r requirements.txt
```
After publishing (Phase 5): `pip install rinseframe`

## Usage
```python
import pandas as pd
from rinseframe import Pipeline, DuplicateCleaner, MissingValueCleaner

pipe = Pipeline().add(DuplicateCleaner()).add(MissingValueCleaner("median"))
clean_df = pipe.run(pd.read_csv("data.csv"))
print(pipe.summary())
```
## Class design
```mermaid
classDiagram
    class Cleaner {
        <<abstract>>
        -_name
        -_priority
        -_last_report
        +apply(df)*
        +name
        +priority
        +last_report
    }
    Cleaner <|-- MissingValueCleaner
    Cleaner <|-- DuplicateCleaner
    Cleaner <|-- OutlierCleaner
    class Pipeline {
        -_steps
        +add(cleaner)
        +run(df)
        +summary()
    }
    Pipeline *-- "many" Cleaner
```

## OOP concepts used
| Concept | Where |
|---|---|
| Classes | `Cleaner`, `MissingValueCleaner`, `DuplicateCleaner`, `OutlierCleaner`, `Pipeline` |
| Encapsulation | private `_strategy`, `_priority`, `_steps` with properties and validating setters |
| Inheritance | the three cleaners inherit from `Cleaner` |
| Polymorphism | each cleaner overrides `apply(df)` |
| Dunder methods | `__repr__`, `__eq__`, `__lt__`, `__call__`, `__len__`, `__iter__`, `__getitem__` |
| Composition | `Pipeline` contains a list of `Cleaner` objects |

## Contributors
- John Lloyd S. Albacite - Developer (DuplicateCleaner, repository)
- Danica Violla S. Amper - Developer (MissingValueCleaner)
- Hannah Grace Q. Billones - Developer (OutlierCleaner)
- Ran Aikeen H. Chavez - Group leader (coordination, planning document and pull request review)
- LJ D. Rivas - Developer / Documentation (Pipeline and README)

## License
MIT
