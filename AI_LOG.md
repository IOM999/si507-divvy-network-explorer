# AI Log

- 2026-12-01: I asked Codex to help with the new SI 507 assignment. Codex
  found the combined proposal and check-in, used my existing Chicago Divvy
  topic, wrote a small CSV row counter and its run instructions, and tested
  those instructions on the real January 2025 archive. The check-in draft
  includes the observed raw count. The counter is limited to data loading
  and counting, which is sufficient to demonstrate progress for this check-in.

- 2026-12-14: I asked Codex to build the final terminal program from the
  submitted Divvy proposal, leaving the recorded demonstration for me.
  Codex extended the existing archive reader with row validation and
  deduplication, then implemented station totals, directed rankings,
  and BFS and Dijkstra routes. It also drafted the spec, usage instructions,
  and pytest cases. The design keeps the one-month dataset and the three
  approved exploration modes. The input remains a downloadable ZIP, and
  CLI was chosen for a small, reproducible interface. The route test uses a
  two-leg path with a lower weight than a direct edge to verify that duration
  ranking cannot be replaced by counting legs. Substituting BFS for the
  duration search in a temporary copy made this test fail as expected.
