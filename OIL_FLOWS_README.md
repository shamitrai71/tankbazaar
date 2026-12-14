# Oil Flows page (replaces the hardcoded Product Flow page)

Source: JODI-Oil World Database, International Energy Forum (www.jodidata.org). Free monthly
country submissions: imports, exports, production, refinery intake/output, demand and stocks,
by product, January 2021 onward. JODI asks users to cite it; the page footer carries the citation.

Files:
- data/oil-flows.json - the data the page reads (built from the JODI annual CSV files)
- scripts/build_oil_flows.py - rebuilds the JSON from the JODI CSV files
- scripts/apply_oil_flows_page.py - one-time edit of index.html and netlify.toml (already applied 14 Dec 2026)
- scripts/apply_oil_flows_coverage.py - one-time edit adding the "What TankBazaar tracks" panel (already applied 14 Dec 2026):
  facilities, recorded storage capacity and facilities handling the selected product in the selected country,
  next to JODI's national stocks, with buttons that show those facilities on the map.
  Terminal country names are matched to JODI's ISO codes through English country names plus OF_TB_ALIASES in index.html;
  product matching uses OF_TB_PRODUCT_RE (keywords in each facility's product tags).

Monthly update (JODI updates around the 20th of each month):
1. From https://www.jodidata.org/oil/database/data-downloads.aspx download the current-year
   "Extended Primary CSV" and "Extended Secondary CSV" (and the previous year if it was revised)
   into C:\dev\T3 Companies Verification Record\Tankbazaar\JODI (replace the older copies).
2. In PowerShell, in C:\dev\Tankbazaar:
     python scripts\build_oil_flows.py "C:\dev\T3 Companies Verification Record\Tankbazaar\JODI" data\oil-flows.json
   The build stops without writing if a file has new columns or codes, or two files disagree.
3. Commit data\oil-flows.json.

To show more history, run the build with a third argument, e.g. 2015-01, after downloading those years' CSVs.
