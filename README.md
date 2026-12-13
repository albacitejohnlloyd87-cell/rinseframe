# rinseframe

A small object-oriented Python library for cleaning pandas DataFrames.
Built for our OOP Final Project (Group 1).

**Version:** 0.1.0 | **License:** MIT | **Python:** 3.9 or newer

## Features
- `MissingValueCleaner` - drop rows or fill missing values (mean, median, mode, constant)
- `DuplicateCleaner` - find and remove duplicate rows
- `OutlierCleaner` - detect outliers with the IQR rule, then drop or clip them
- `Pipeline` - chain cleaners together and run them in order of priority
- `summarize()` - quick data-quality overview of any DataFrame

Every cleaner works on a copy, so your original DataFrame is never changed.

## Installation
Install from GitHub:
```bash
pip install git+https://github.com/albacitejohnlloyd87-cell/rinseframe.git
```

For development:
```bash
git clone https://github.com/albacitejohnlloyd87-cell/rinseframe.git
cd rinseframe
pip install -r requirements.txt
```

After it is published to PyPI: `pip install rinseframe`

## Quick start
```python
import pandas as pd
import numpy as np
from rinseframe import Pipeline, DuplicateCleaner, OutlierCleaner, MissingValueCleaner, summarize

df = pd.DataFrame({
    "age": [25, 30, np.nan, 30, 200, 27, 28],
    "city": ["CDO", "CDO", "Iligan", "CDO", None, "CDO", "Iligan"],
})

pipe = (Pipeline()
        .add(DuplicateCleaner())
        .add(OutlierCleaner(columns="age"))
        .add(MissingValueCleaner("median", columns="age")))

clean = pipe.run(df)
print(clean)            # 5 rows: the duplicate and the outlier (200) are gone
print(pipe.summary())   # what each step changed
print(summarize(df))    # data-quality overview
```

### Using one cleaner on its own
```python
from rinseframe import MissingValueCleaner

cleaner = MissingValueCleaner("constant", fill_value=0, columns="age")
result = cleaner(df)               # same as cleaner.apply(df)
print(cleaner.last_report)         # {'rows_before': ..., 'missing_before': ..., ...}
```

## The cleaners
| Class | Main options | Default priority |
|---|---|---|
| `DuplicateCleaner` | `subset`, `keep` (`"first"`, `"last"` or `False`) | 10 |
| `OutlierCleaner` | `columns`, `factor` (default 1.5), `method` (`"drop"` or `"clip"`) | 15 |
| `MissingValueCleaner` | `strategy`, `fill_value`, `columns` | 20 |

In a `Pipeline`, lower priority numbers run first. Duplicates are removed first, outliers next,
and missing values are filled last, so outliers cannot distort a mean or median.

## Good to know
- `mean` and `median` skip text and True/False columns; use `mode` or `constant` for those.
- `OutlierCleaner()` checks every numeric column, including numeric IDs. Pass `columns=[...]` to choose.
- `OutlierCleaner` skips True/False columns.
- Invalid settings raise `ValueError` (for example, an unknown strategy), and a wrong type raises `TypeError`.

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
    class MissingValueCleaner {
        -_strategy
        +count_missing(df)
    }
    class DuplicateCleaner {
        -_subset
        +find_duplicates(df)
    }
    class OutlierCleaner {
        -_factor
        +find_outliers(df)
    }
    class Pipeline {
        -_steps
        +add(cleaner)
        +run(df)
        +summary()
    }
    Pipeline *-- "many" Cleaner
```

## Our own algorithms
pandas holds the data. The cleaning calculations are written by our group in `utils.py` and the cleaners.

| Task | Method | Time complexity |
|---|---|---|
| Duplicates | hash table of row keys | O(n * k) on average |
| Drop or fill missing values | one scan per column | O(n * k) |
| Mean | running total | O(n) |
| Mode | frequency count, then sort tied values | O(n), up to O(n log n) when many values tie |
| Median, quartiles | merge sort and interpolation | O(n log n) |

n = rows, k = columns checked.

## OOP concepts used
| Concept | Where |
|---|---|
| Classes | `Cleaner`, `MissingValueCleaner`, `DuplicateCleaner`, `OutlierCleaner`, `Pipeline` |
| Encapsulation | private attributes such as `_strategy`, `_priority` and `_steps`, used through properties with validating setters |
| Inheritance | the three cleaners inherit from `Cleaner` |
| Polymorphism | each cleaner overrides `apply(df)` |
| Dunder methods | `__repr__`, `__eq__`, `__lt__`, `__call__`, `__len__`, `__iter__`, `__getitem__` |
| Composition | `Pipeline` contains a list of `Cleaner` objects |

## Project structure
```
rinseframe/
├── rinseframe/
│   ├── __init__.py      # public classes and version
│   ├── base.py          # Cleaner (abstract parent class)
│   ├── missing.py       # MissingValueCleaner
│   ├── duplicates.py    # DuplicateCleaner
│   ├── outliers.py      # OutlierCleaner
│   ├── pipeline.py      # Pipeline
│   └── utils.py         # summarize() and helpers
├── tests/               # unit and integration tests
├── demo.py              # demonstration script
├── class_diagram.png
├── class_diagram_explained.ipynb
├── PLANNING.md
├── README.md
├── LICENSE
├── MANIFEST.in
├── requirements.txt
└── setup.py
```

## Running the demo and the tests
```bash
python demo.py
python -m unittest discover tests
```

## Contributors
- John Lloyd S. Albacite - Developer (DuplicateCleaner, repository)
- Danica Violla S. Amper - Developer (MissingValueCleaner)
- Hannah Grace Q. Billones - Developer (OutlierCleaner)
- Ran Aikeen H. Chavez - Group leader (coordination, planning document and pull request review)
- LJ D. Rivas - Developer / Documentation (Pipeline and README)

## License
MIT, see the `LICENSE` file.
