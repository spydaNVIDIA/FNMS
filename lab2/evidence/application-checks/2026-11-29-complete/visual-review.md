# Completed report UI review

The saved desktop screenshot was visually inspected after run
`5ccbeeab-a708-4ab6-8977-489efaf4e368` completed.

- Five ranked developments are displayed.
- Two claims display the supported label and their evidence excerpts.
- Three claims display the unsupported label without invented evidence excerpts.
- Source links, New buckets, dropped prior findings, and the verdict guide are visible.
- Run metadata shows complete and a rounded duration of 1125 seconds.
- Charged usage is visible: 23 model calls, 12 page requests, 126337 tokens.
- The run button is enabled again.
- The browser harness measured zero polling requests during 6.5 seconds after
  five rapid manual refreshes; it observed no navigation or JavaScript errors.
- The 390-pixel mobile viewport passed its horizontal-overflow check.

This validates the display of actual saved results. It does not establish that
the model's semantic verdicts are correct; source auditing is separate.
