# M7 — AI Judgment and Verification

## Where AI helped

AI tools supported code drafting, debugging, analysis planning, documentation
structure and interpretation of experiment outputs. They helped accelerate
routine implementation and identify areas requiring validation.

## How outputs were checked

- Raw and cleaned row counts were reconciled.
- Duplicate order IDs were checked after cleaning.
- Timestamp conversion was checked separately for app and legacy POS sources.
- Refund records were linked to their original delivered orders.
- Contribution calculations were reconciled between business analysis and
  dashboard logic.
- Statistical results were generated from customer-level experiment data,
  rather than accepting a narrative summary without checking the calculations.

## Example of an incorrect or incomplete AI-assisted result

An early dashboard contribution calculation omitted the parent-order refund
adjustment. This made night contribution appear less negative than the
business-analysis result. The issue was identified by reconciling the refund
rows to their original orders and correcting the dashboard calculation.

## Lesson

AI-generated code and interpretations are hypotheses, not evidence. Business
definitions, joins, denominators, timestamp handling and financial formulas
must be independently checked against source data.
