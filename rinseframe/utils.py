"""Small helper functions and the group's own cleaning algorithms."""

import pandas as pd

# Stands in for "missing" inside duplicate keys so that two missing cells
# are treated as equal (the same rule pandas uses).
_MISSING = object()


def summarize(df):
    """Give a quick data-quality overview of a DataFrame.

    Args:
        df: DataFrame to inspect.

    Returns:
        dict: Row count, column count, total missing values, duplicate rows
        and the number of numeric columns.
    """
    missing = sum(count_missing_values(df[col].tolist()) for col in df.columns)
    unique = positions_of_unique_rows(df, list(df.columns), "first")
    return {
        "rows": len(df),
        "columns": df.shape[1],
        "missing_values": missing,
        "duplicate_rows": len(df) - len(unique),
        "numeric_columns": len(df.select_dtypes(include="number").columns),
    }


def as_column_list(columns):
    """Turn a column selection into a list.

    Args:
        columns: ``None``, one column name, or an iterable of names.

    Returns:
        list or None: ``None`` if no selection was given, else a new list.
    """
    if columns is None:
        return None
    if isinstance(columns, str):
        return [columns]
    return list(columns)


def is_missing(value):
    """Check whether one cell value is missing.

    Missing means ``None``, ``NaN``, ``NaT`` or ``pd.NA``.

    Args:
        value: A single cell value.

    Returns:
        bool: ``True`` if the value is missing.

    Time complexity: O(1).
    """
    if value is None or value is pd.NA:
        return True
    return bool(value != value)  # only NaN / NaT are not equal to themselves


def positions_of_complete_rows(df, columns):
    """Find the rows that have no missing value in ``columns``.

    This is our own replacement for ``DataFrame.dropna``. It scans each
    chosen column once and marks every row that has a missing cell.

    Args:
        df: DataFrame to inspect.
        columns: List of column names to check.

    Returns:
        list of int: Row positions to keep, in their original order.

    Time complexity: O(n * k) for n rows and k columns.
    Extra space: O(n) for the ``bad`` flags.
    """
    bad = [False] * len(df)
    for col in columns:
        for pos, value in enumerate(df[col].tolist()):
            if not bad[pos] and is_missing(value):
                bad[pos] = True
    return [pos for pos, flag in enumerate(bad) if not flag]


def _row_keys(df, columns):
    """Build one hashable key per row from the chosen columns.

    Args:
        df: DataFrame to read.
        columns: Column names that define a row's identity.

    Returns:
        list of tuple: One key per row. Missing cells use a shared marker.
    """
    values = [
        [_MISSING if is_missing(v) else v for v in df[col].tolist()]
        for col in columns
    ]
    return list(zip(*values)) if values else [()] * len(df)


def positions_of_unique_rows(df, columns, keep="first"):
    """Find which rows to keep when removing duplicates.

    This is our own replacement for ``DataFrame.drop_duplicates``. It uses
    a hash table (``dict``) that remembers how often each row key was seen
    and where it was last seen, so every row is looked at a constant number
    of times. Comparing every row with every other row would take O(n^2);
    hashing keeps it linear.

    Args:
        df: DataFrame to inspect.
        columns: Column names that decide if two rows are duplicates.
        keep: ``"first"`` keeps the first copy, ``"last"`` keeps the last
            copy and ``False`` removes every copy of a repeated row.

    Returns:
        list of int: Row positions to keep, in their original order.

    Raises:
        ValueError: If ``keep`` is not ``"first"``, ``"last"`` or ``False``.

    Time complexity: O(n * k) on average for n rows and k columns.
    Extra space: O(n).
    """
    if keep not in ("first", "last", False):
        raise ValueError("keep must be 'first', 'last' or False")

    keys = _row_keys(df, columns)
    counts = {}
    last_position = {}
    for pos, key in enumerate(keys):
        counts[key] = counts.get(key, 0) + 1
        last_position[key] = pos

    kept = []
    seen = set()
    for pos, key in enumerate(keys):
        if keep == "first":
            if key not in seen:
                seen.add(key)
                kept.append(pos)
        elif keep == "last":
            if last_position[key] == pos:
                kept.append(pos)
        elif counts[key] == 1:  # keep=False: only rows that never repeat
            kept.append(pos)
    return kept


def present_values(values):
    """Return the values that are not missing, in their original order.

    Time complexity: O(n).
    """
    return [v for v in values if not is_missing(v)]


def count_missing_values(values):
    """Count the missing values in a list.

    Time complexity: O(n).
    """
    count = 0
    for value in values:
        if is_missing(value):
            count += 1
    return count


def merge_sort(items):
    """Return a new sorted list using our own merge sort.

    The sort is stable (equal items keep their order) and only needs ``<``,
    so it also orders Cleaner objects through ``Cleaner.__lt__``.

    Time complexity: O(n log n). Extra space: O(n).
    """
    if len(items) <= 1:
        return list(items)
    middle = len(items) // 2
    left = merge_sort(items[:middle])
    right = merge_sort(items[middle:])

    merged = []
    i = j = 0
    while i < len(left) and j < len(right):
        if right[j] < left[i]:
            merged.append(right[j])
            j += 1
        else:
            merged.append(left[i])
            i += 1
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged


def mean(values):
    """Return the average of a non-empty list of numbers.

    Time complexity: O(n).
    """
    total = 0.0
    for value in values:
        total += value
    return total / len(values)


def quantile(values, q):
    """Return the ``q`` quantile (0 to 1) of a non-empty list of numbers.

    The values are sorted, then the result is interpolated between the two
    neighbours of position ``q * (n - 1)`` (the same rule pandas uses).

    Time complexity: O(n log n) because of the sort.
    """
    ordered = merge_sort(values)
    position = q * (len(ordered) - 1)
    low = int(position)
    high = min(low + 1, len(ordered) - 1)
    fraction = position - low
    return ordered[low] + (ordered[high] - ordered[low]) * fraction


def median(values):
    """Return the middle value of a non-empty list of numbers.

    Time complexity: O(n log n).
    """
    return quantile(values, 0.5)


def mode(values):
    """Return the most frequent value of a non-empty list.

    Ties are broken by taking the smallest value. If the tied values cannot
    be compared (for example text and numbers), the first one seen wins.

    Time complexity: O(n + t log t) for n values and t tied values, so
    O(n log n) in the worst case (every value tied). Extra space: O(n).
    """
    counts = {}
    for value in values:
        counts[value] = counts.get(value, 0) + 1

    highest = 0
    for count in counts.values():
        if count > highest:
            highest = count

    tied = [value for value, count in counts.items() if count == highest]
    try:
        return merge_sort(tied)[0]
    except TypeError:
        return tied[0]

