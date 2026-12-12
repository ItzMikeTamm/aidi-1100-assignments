# Queens glossary

[Course rules](https://github.com/bipin-a/aidi-1100-2026/blob/main/Assignments/Assignment3.md)

- **Lot** — parcel identified by borough, block and lot (BBL). Queens is sales borough 4 and PLUTO QN. Use the matched PLUTO ZIP.
- **Eligible sale** — category 01, 02 or 03, price at least $10,000, matched PLUTO 24v2 lot with valid ZIP. Exactly $10,000 qualifies if other conditions pass.
- **Comparison window** — same ZIP, eligible sales from 12 calendar months before the sale through yesterday. For March 1, 2025 include March 1, 2024 through February 28, 2025. Exclude all same-day sales.
- **Label** — for a 2025 sale with at least 20 comparisons, 1 above their median, 0 at or below. Skip 19. An eligible sale can supply history even if it lacks its own label.
- **Feature** — input reproducible at prediction time from the address, date and authorized records. The sale's eventual price would leak the answer.
- **Holdout** — July–December 2025. Descriptive checks allowed. Score once in A4 after selection.
- **Feature parity** — an identical lot and date give the same ordered feature values during training and serving.