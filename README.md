# Battery test analysis

**Python · Manufacturing quality · Synthetic data**

How much does retesting change the yield we report? In this example, 53 of 60 cells passed on the first attempt. Four more passed on retest. Reporting only the final **95.0%** would hide the **88.3%** first-pass yield and the work of testing seven cells twice.

| Lot | First pass | Latest result | Cells retested |
| --- | ---: | ---: | ---: |
| A | 18/20 (90%) | 19/20 (95%) | 2 |
| B | 16/20 (80%) | 18/20 (90%) | 4 |
| C | 19/20 (95%) | 20/20 (100%) | 1 |
| **Overall** | **53/60 (88.3%)** | **57/60 (95.0%)** | **7** |

## Where I would investigate first

Lot B had the lowest first-pass yield. All four first-attempt failures in that lot had high AC internal resistance (ACIR). One also had low open-circuit voltage (OCV). I would compare the fixtures and measurement conditions across lots before drawing conclusions about the cells. The sample contains no fixture IDs or temperature readings, so it cannot establish a cause.

## Run it

Download and extract this repository. Open the folder in VS Code, then open **Terminal → New Terminal**. With Python 3.9 or later, run these commands one at a time. No packages are needed.

```sh
python analyze.py
python -m unittest -v
```

On Windows, try `py` if `python` is unavailable. On macOS or Linux, use `python3`.

- [measurements.csv](measurements.csv) contains 67 synthetic readings for 60 unique cells.
- [analyze.py](analyze.py) reads the measurements and rewrites both output files.
- [results.csv](results.csv) labels every attempt. Filter the result column to inspect failures.
- [summary.csv](summary.csv) shows yield and first-attempt failure categories by lot. It opens in Excel or Power BI.
- [test_analysis.py](test_analysis.py) checks the calculations and handling of unusual input.

## How the calculations work

The fictional training limits are 3.20–3.40 V for OCV and 10–20 mΩ for ACIR, including both endpoints. These are invented for practicing analysis. They are unsuitable for evaluating actual batteries.

Each lot and cell ID pair counts once. First-pass yield uses attempt 1. Latest yield uses the highest numbered attempt, even if it failed. Both divide by the number of unique cells. A reading outside both limits counts once in the combined category. Blank, nonnumeric, and nonfinite measurements are marked INVALID and count toward the denominator. Duplicate attempts, missing cell identifiers, and missing first attempts stop the analysis.

## Try a change

In a practice copy, find cell A-003 in the input file. Change only its second OCV reading to 3.10 and rerun the analysis. Lot A's latest yield should drop to 90%. Its first-pass yield should stay at 90%. Restore the original CSV before running the example-data test again.
