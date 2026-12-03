# Incident note: store revenue pipeline

**Your name: David**
**Date: 2026-12-03**

## Summary

There were some noticable faults during the submission/cleaning of targets and payments that<br>
would halt the recordings of target data and created inaccurate logs within the dataframe.<p>
With my fixes, the project will now store dates correctly, even when submitting a new recent date, and<b>
will display target data alongside each payment.

## Faults found

There were many faults within cleaning the targets that stopped them from being logged:
- `store_id` was being read incorrectly because of the multitude of formats that were not accounted for.
- `month` was not being logged correctly because the formatted dates were not specified as date first.
- and `submitted` dates were not considered which lead to inaccurate dates for logged returns.

Additionally, an issue with cleaning payments meant that unreturned books are logged incorrectly.

### Fault 1

- **Symptom:** *"Finance, 08:20. We sent targets for both stores for February, March and April. The report doesn't show a single target."*
- **Root cause:** within transform.clean_targets(), month was stored incorrectly and<br>could not merge onto the summary table
- **Fix:** I fixed how the date is submitted, considering dayFirst as True.
- **Prevention:** Consider how you submit dates into the system and how you can ensure that the dates you recieve are correct.

## Checks after the fixes

```
 store_id      month  revenue  payments  unreturned  target_gbp  pct_of_target
        1 2007-02-01  4136.19       981           0        4000          103.4
        2 2007-02-01  4215.65      1035           0        4100          102.8
        1 2007-03-01 11826.23      2777           0       12000           98.6
        2 2007-03-01 12056.34      2866           0       11800          102.2
        1 2007-04-01 11379.15      2685           0       14000           81.3
        2 2007-04-01 11456.42      2758           0       13500           84.9
Loaded 6 rows into dw_store_monthly_revenue
Loaded: �220,279.92 from 52,408 payments
Source: �60,797.86 from 14,414 payments
Totals match the source: False

FAILED tests/test_transform.py::test_clean_targets_reads_dates_day_first - AssertionError: assert Timestamp('2007-01-03 00:00:00') == Timestamp('2007-03-01 00:00:00')
```

### Fault 2

- **Symptom:** *Finance, 08:25. Reminder: we resubmitted store 2's April target on 10 April. The later submission replaces the earlier one.*
- **Root cause:** within transform.clean_targets(), submitted was never checked<br>
which meant that new dates are not considered no matter which one is earlier or not.
- **Fix:** I fixed how the date is submitted, checking which submission is larger using .max().
- **Prevention:** Ensure that all data is recorded for a reason and is used within your projects.

## Checks after the fixes

```
 store_id      month  revenue  payments  unreturned  target_gbp  pct_of_target
        1 2007-02-01  4136.19       981           0        4000          103.4
        2 2007-02-01  4215.65      1035           0        4100          102.8
        1 2007-03-01 11826.23      2777           0       12000           98.6
        2 2007-03-01 12056.34      2866           0       11800          102.2
        1 2007-04-01 11379.15      2685           0       14000           81.3
        2 2007-04-01 11456.42      2758           0       13500           84.9
Loaded 6 rows into dw_store_monthly_revenue
Loaded: �275,349.90 from 65,510 payments
Source: �60,797.86 from 14,414 payments
Totals match the source: False

FAILED tests/test_transform.py::test_clean_targets_keeps_only_the_latest_submission - AssertionError: assert [Timestamp('2...01 00:00:00')] == [Timestamp('2...10 00:00:00')]
```

### Fault 3

- **Symptom:** *Operations, 07:45. The nightly job timed out, so we reran it at 07:30. Since the rerun, every figure in the table is double what it was yesterday.*
- **Root cause:** within load.load_table(), missing or new data is appended instead of replaced. <br>
This means that data can double or duplicate and affect data accuracy.
- **Fix:** I changed the variable within load table `if_exists` to replace.
- **Prevention:** Check how your data is moving within the stream before pushing it to a database.

## Checks after the fixes

```
 store_id      month  revenue  payments  unreturned  target_gbp  pct_of_target
        1 2007-02-01  4136.19       981           0        4000          103.4
        2 2007-02-01  4215.65      1035           0        4100          102.8
        1 2007-03-01 11826.23      2777           0       12000           98.6
        2 2007-03-01 12056.34      2866           0       11800          102.2
        1 2007-04-01 11379.15      2685           0       14000           81.3
        2 2007-04-01 11456.42      2758           0       13500           84.9
Loaded 6 rows into dw_store_monthly_revenue
Loaded: �55,069.98 from 13,102 payments
Source: �60,797.86 from 14,414 payments
Totals match the source: False
```

### Fault 4

- **Symptom:** *Customer services, 09:05. The report says there were no payments for unreturned rentals in any month. We know a film rented from store 2 in March has never come back.*
- **Root cause:** within transform.clean_payments(), null return dates do not return `True` when checked<br>
because they are dropped before being checked.
- **Fix:** Removed dropping clause that dropped null return dates.
- **Prevention:** If handling nulls, don't remove them until you have finished using them.

## Checks after the fixes

```
submitted =  pd.to_datetime(targets["submitted"], dayfirst=True)
 store_id      month  revenue  payments  unreturned  target_gbp  pct_of_target
        1 2007-02-01  4136.19       981           0        4000          103.4
        2 2007-02-01  4215.65      1035           0        4100          102.8
        1 2007-03-01 11826.23      2777           0       12000           98.6
        2 2007-03-01 12060.33      2867           1       11800          102.2
        1 2007-04-01 11379.15      2685           0       14000           81.3
        2 2007-04-01 11456.42      2758           0       13500           84.9
Loaded 6 rows into dw_store_monthly_revenue
Loaded: �55,073.97 from 13,103 payments
Source: �60,797.86 from 14,414 payments
Totals match the source: False
```

## Anything still open

Faults you suspect but didn't fix, or questions you would ask the business.
