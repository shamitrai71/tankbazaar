"""Build data/oil-flows.json for the Oil Flows page from JODI-Oil World Database CSV files.

Source: JODI-Oil World Database (International Energy Forum), www.jodidata.org
  Download page: https://www.jodidata.org/oil/database/data-downloads.aspx
  Use the "Extended Primary CSV" and "Extended Secondary CSV" annual files. File names do not matter:
  the script tells primary (crude) from secondary (products) by the product codes inside each file.

Usage (from the repo root):
  python scripts/build_oil_flows.py "C:/dev/T3 Companies Verification Record/Tankbazaar/JODI" data/oil-flows.json [first-month]
  first-month defaults to 2021-01. Files that are still downloading (.crdownload) and non-CSV files are ignored.

The build stops (writes nothing) if a file has unexpected columns, an unknown product/flow/unit code,
or if two files disagree on the same value.

Symbols in OBS_VALUE: '-', '..' and 'x' are all stored as null. JODI uses '-' both for nil and for months a
country has not reported yet (the latest month often shows '-' for late reporters), so it cannot safely be read
as zero. A series (country + product + flow) is kept only if it has at least one number.
JODI does not estimate missing data and neither do we.
"""
import csv, json, os, sys, datetime

COLS = ['REF_AREA', 'TIME_PERIOD', 'ENERGY_PRODUCT', 'FLOW_BREAKDOWN', 'UNIT_MEASURE', 'OBS_VALUE', 'ASSESSMENT_CODE']
PRIMARY = {'CRUDEOIL': 'Crude oil', 'NGL': 'NGL', 'OTHERCRUDE': 'Other primary', 'TOTCRUDE': 'Total crude + NGL + other'}
SECONDARY = {'LPG': 'LPG', 'NAPHTHA': 'Naphtha', 'GASOLINE': 'Gasoline', 'KEROSENE': 'Kerosene & jet', 'JETKERO': 'of which jet kerosene',
             'GASDIES': 'Diesel / gasoil', 'RESFUEL': 'Fuel oil', 'ONONSPEC': 'Other products', 'TOTPRODS': 'All products'}
# Products and flows the page uses. Stocks come in kbbl (closing level); all other flows in kb/d.
KEEP_PRODUCTS = ['CRUDEOIL', 'NGL', 'TOTCRUDE', 'LPG', 'NAPHTHA', 'GASOLINE', 'KEROSENE', 'JETKERO', 'GASDIES', 'RESFUEL', 'ONONSPEC', 'TOTPRODS']
FLOWS = {'INDPROD': 'Production', 'TOTIMPSB': 'Imports', 'TOTEXPSB': 'Exports', 'REFINOBS': 'Refinery intake',
         'REFGROUT': 'Refinery output', 'TOTDEMO': 'Demand', 'CLOSTLV': 'Closing stocks', 'STOCKCH': 'Stock change'}
ALL_FLOWS = set(FLOWS) | {'DIRECUSE', 'OSOURCES', 'STATDIFF', 'TRANSBAK', 'IPTRANSF', 'PTRANSF', 'RECEIPTS'}
UNITS = {'CONVBBL', 'KBBL', 'KBD', 'KL', 'KTONS'}

def unit_for(flow): return 'KBBL' if flow == 'CLOSTLV' else 'KBD'

def main(folder, out, first='2021-01'):
    files = sorted(f for f in os.listdir(folder) if f.lower().endswith('.csv'))
    if not files: sys.exit('No .csv files in ' + folder)
    raw = {}   # (cc, prod, flow) -> {month: (value-string, code)}
    months = set(); used = []
    for fn in files:
        with open(os.path.join(folder, fn), newline='', encoding='utf-8-sig') as fh:
            rd = csv.DictReader(fh)
            if rd.fieldnames != COLS: sys.exit(f'{fn}: unexpected columns {rd.fieldnames}. Nothing written.')
            n = 0
            for r in rd:
                p, f, u = r['ENERGY_PRODUCT'], r['FLOW_BREAKDOWN'], r['UNIT_MEASURE']
                if p not in PRIMARY and p not in SECONDARY: sys.exit(f'{fn}: unknown product code {p}. Nothing written.')
                if f not in ALL_FLOWS: sys.exit(f'{fn}: unknown flow code {f}. Nothing written.')
                if u not in UNITS: sys.exit(f'{fn}: unknown unit {u}. Nothing written.')
                m = r['TIME_PERIOD']
                if m < first or p not in KEEP_PRODUCTS or f not in FLOWS or u != unit_for(f): continue
                k = (r['REF_AREA'], p, f); v = (r['OBS_VALUE'].strip(), r['ASSESSMENT_CODE'].strip())
                prev = raw.setdefault(k, {}).get(m)
                if prev and prev != v: sys.exit(f'{fn}: {k} {m} disagrees with another file ({prev} vs {v}). Nothing written.')
                raw[k][m] = v; months.add(m); n += 1
            used.append((fn, n))
    months = sorted(months)
    # every month between first and last must be present
    y, mo = map(int, months[0].split('-')); want = []
    while f'{y}-{mo:02d}' <= months[-1]:
        want.append(f'{y}-{mo:02d}'); mo += 1
        if mo == 13: y, mo = y + 1, 1
    if want != months: sys.exit('Months missing in the files: ' + ', '.join(sorted(set(want) - set(months))) + '. Nothing written.')
    countries = {}
    for (cc, p, f), byM in raw.items():
        vals, codes, anyNum = [], [], False
        for m in months:
            s, c = byM.get(m, ('..', '3'))
            try: x = round(float(s), 1); anyNum = True
            except ValueError: x = None
            vals.append(x); codes.append(c if c in '1234' and len(c) == 1 else '3')
        if not anyNum: continue
        C = countries.setdefault(cc, {'v': {}, 'q': {}})
        key = p + '|' + f
        # trim trailing nulls are kept (fixed-length arrays keep month alignment simple)
        C['v'][key] = [int(x) if x is not None and x == int(x) else x for x in vals]
        q = ''.join(codes); C['q'][key] = q[0] if len(set(q)) == 1 else q
    data = {
        'source': {'publisher': 'International Energy Forum (IEF)', 'title': 'JODI-Oil World Database', 'url': 'https://www.jodidata.org/oil/',
                   'citation': 'International Energy Forum (IEF). Joint Organizations Data Initiative (JODI) Database. JODI Oil and Gas World Databases: www.jodidata.org, Accessed ' + datetime.date.today().strftime('%d %B %Y') + '.'},
        'built': datetime.date.today().isoformat(), 'months': months,
        'units': {'flows': 'kb/d (thousand barrels per day)', 'stocks': 'kbbl (thousand barrels, end of month)'},
        'products': {p: (PRIMARY.get(p) or SECONDARY[p]) for p in KEEP_PRODUCTS},
        'flows': FLOWS,
        'quality': {'1': 'Assessed: reasonable comparability', '2': 'Use with caution', '3': 'Not assessed', '4': 'Under verification'},
        'countries': dict(sorted(countries.items())),
    }
    os.makedirs(os.path.dirname(out) or '.', exist_ok=True)
    with open(out, 'w', encoding='utf-8') as fh: json.dump(data, fh, separators=(',', ':'))
    for fn, n in used: print(f'  {fn}: {n:,} rows used')
    print(f'Wrote {out}: {len(countries)} countries, {months[0]} to {months[-1]}, {sum(len(c["v"]) for c in countries.values()):,} series, {os.path.getsize(out)/1e6:.2f} MB')

if __name__ == '__main__':
    if len(sys.argv) < 3: sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2], *(sys.argv[3:4]))
