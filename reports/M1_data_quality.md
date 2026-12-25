# M1 — Data Quality and Cleaning

## Cleaning decisions

| Issue | Finding | Treatment |
|---|---|---|
| Duplicate order IDs | 3,702 additional repeated-ID rows | Retained one canonical record per order ID |
| Exact duplicate rows | 1,133 (subset of duplicate IDs) | Counted within the 3,702; not added again |
| Test orders | 900 unique test records after deduplication | Removed |
| City spellings | Multiple variants across four cities | Standardized to Bengaluru, Gurugram, Hyderabad and Mumbai |
| Mixed timestamps | App timestamps were IST; legacy POS timestamps were UTC | Localized app timestamps to IST and converted legacy UTC timestamps to IST |
| Refund records | Separate negative-GMV rows linked to original orders | Kept separate and attributed to parent order for financial analysis |
| Non-delivered records | Cancelled and refunded statuses present | Excluded from delivered-order operating metrics |

## Before and after

- Raw order rows: 340,249
- After duplicate removal: 336,547
- Unique test records removed: 900
- Cleaned non-test transactions: 335,647
- Delivered orders: 316,981
- Refund rows: 10,005
- Cancelled rows: 8,661
- Raw UTC timestamp rows: 102,224

## Timestamp logic

App timestamps were naive local IST timestamps and were localized without shifting.
Legacy POS timestamps ending in UTC notation were parsed as UTC and converted to
Asia/Kolkata. This avoids incorrectly shifting app timestamps.

## Refund handling

Refund rows have negative GMV and reference the original delivered order.
Refund impact for contribution analysis is attributed to the original order's
date, city and night/day classification, not the refund transaction date.

## Validation

The cleaned data was checked for duplicate order IDs, missing timestamps,
invalid delivered GMV, missing delivered durations, orphan refund records,
inconsistent city labels and incorrect night flags.
