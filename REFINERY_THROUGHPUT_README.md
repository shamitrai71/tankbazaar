# Refinery Throughput page (replaces the hardcoded Market Share page)

Files (copy into the TankBazaar repo root, keeping the folders):
- data/refinery-throughput.json - the data the page reads (India: PPAC, Apr 2022 to Oct 2026)
- scripts/build_refinery_throughput.py - rebuilds the JSON from an official file (one country at a time)
- scripts/apply_refinery_throughput_page.py - one-time edit of index.html

One-time setup (PowerShell, in C:\dev\Tankbazaar):
  python scripts\apply_refinery_throughput_page.py index.html
  (stops without writing if any anchor is missing)
Then commit index.html, data\ and scripts\ as usual.

Monthly update for India:
  python scripts\build_refinery_throughput.py IN path\to\Monthly_Crude_Oil_Processed_India.csv data\refinery-throughput.json
  The build stops if a row label is new (e.g. a new refinery) or if refinery rows do not add up to the published grand total.

Adding another country: add an entry to COUNTRIES in build_refinery_throughput.py (row label -> TankBazaar facility id and company),
run the build for that country code, commit the JSON. The page shows a tab for every country in the JSON.
