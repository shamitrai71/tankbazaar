"""Build data/refinery-throughput.json from official refinery crude-processed files.

One input file per country. Each country has a row-label map below: every refinery
row in the file must map to a TankBazaar facility id, and every total row must be
listed as a total, or the build stops (no silent drops).

India: PPAC "Crude Oil Processed by Refineries" (https://ppac.gov.in/production/crude-processing),
monthly, '000 metric tonnes. Columns: Month, Year, OIL COMPANIES, Quantity (000 Metric Tonnes).

Usage: python3 scripts/build_refinery_throughput.py IN path/to/Monthly_Crude_Oil_Processed_India.csv [data/refinery-throughput.json]
"""
import csv, json, sys, os, datetime

MONTHS = {m: i for i, m in enumerate(['January', 'February', 'March', 'April', 'May', 'June', 'July',
                                       'August', 'September', 'October', 'November', 'December'], 1)}

COUNTRIES = {
  'IN': dict(
    name='India',
    source=dict(publisher='Petroleum Planning & Analysis Cell (PPAC), Ministry of Petroleum and Natural Gas, Government of India',
                title='Crude Oil Processed by Refineries (refinery-wise, monthly)',
                url='https://ppac.gov.in/production/crude-processing'),
    fyStartMonth=4,  # Indian financial year runs April to March
    totals={'IOCL TOTAL', 'BPCL-TOTAL', 'CPCL-TOTAL', 'HPCL-TOTAL', 'HPCL & JV-TOTAL', 'ONGC TOTAL', 'RIL TOTAL', 'GRAND TOTAL'},
    # row label -> (TankBazaar facility id, company group shown on the page)
    rows={
      'IOCL-BARAUNI,BIHAR': (433, 'Indian Oil (IOCL)'), 'IOCL-KOYALI, GUJARAT': (422, 'Indian Oil (IOCL)'),
      'IOCL-HALDIA, WEST BENGAL': (714, 'Indian Oil (IOCL)'), 'IOCL-MATHURA, UTTAR PRADESH': (84, 'Indian Oil (IOCL)'),
      'IOCL-PANIPAT, HARYANA': (75, 'Indian Oil (IOCL)'), 'IOCL-GUWAHATI,ASSAM': (82, 'Indian Oil (IOCL)'),
      'IOCL-DIGBOI,ASSAM': (83, 'Indian Oil (IOCL)'), 'IOCL-BONGAIGAON,ASSAM': (3390, 'Indian Oil (IOCL)'),
      'IOCL-PARADIP,ODISHA': (8, 'Indian Oil (IOCL)'),
      'BPCL-MUMBAI, MAHARASHTRA': (80, 'Bharat Petroleum (BPCL)'), 'BPCL-KOCHI, KERALA': (3378, 'Bharat Petroleum (BPCL)'),
      'BPCL-BINA': (78, 'Bharat Petroleum (BPCL)'), 'BORL-BINA': (78, 'Bharat Petroleum (BPCL)'),  # BORL merged into BPCL, Apr 2024
      'HPCL-MUMBAI,MAHARASHTRA': (79, 'Hindustan Petroleum (HPCL)'), 'HPCL-VISAKH,ANDHRA PRADESH': (86, 'Hindustan Petroleum (HPCL)'),
      'HMEL-GGSR, BATHINDA, PUNJAB': (87, 'HPCL-Mittal Energy (HMEL)'),
      'HRRL, PACHPADRA, RAJASTHAN': (88, 'HPCL Rajasthan Refinery (HRRL)'),
      'CPCL-MANALI, TAMILNADU': (81, 'Chennai Petroleum (CPCL)'),
      'MRPL-MANGALORE,KARNATAKA': (76, 'MRPL (ONGC group)'), 'ONGC-TATIPAKA,ANDHRA PRADESH': (1053, 'ONGC'),
      'NRL-NUMALIGARH, ASSAM': (85, 'Numaligarh Refinery (NRL)'),
      'NEL-VADINAR,GUJARAT': (23, 'Nayara Energy'),
      'RIL,JAMNAGAR,GUJARAT': (29, 'Reliance Industries'), 'RIL-(SEZ), JAMNAGAR,GUJARAT': (29, 'Reliance Industries'),
    },
    names={433: 'Barauni', 422: 'Koyali (Gujarat)', 714: 'Haldia', 84: 'Mathura', 75: 'Panipat', 82: 'Guwahati', 83: 'Digboi',
           3390: 'Bongaigaon', 8: 'Paradip', 80: 'BPCL Mumbai', 3378: 'Kochi', 78: 'Bina', 79: 'HPCL Mumbai', 86: 'Visakh',
           87: 'Guru Gobind Singh, Bathinda', 88: 'Barmer (Pachpadra)', 81: 'Manali (Chennai)', 76: 'Mangalore', 1053: 'Tatipaka',
           85: 'Numaligarh', 23: 'Vadinar', 29: 'Jamnagar (DTA + SEZ)'},
    checkTotal='GRAND TOTAL',
    notes=['Crude oil actually processed (throughput), not installed capacity.',
           'Jamnagar combines the two Reliance refineries reported separately (domestic and SEZ).',
           'Bina was reported as BORL until March 2024 and as BPCL from April 2024 (BORL merged into BPCL).',
           'Barrels per day are approximate, converted at 7.33 barrels per tonne.'],
  ),
}

def build(cc, path, out):
    cfg = COUNTRIES[cc]
    vals, unknown, total = {}, set(), {}
    with open(path, newline='', encoding='utf-8-sig') as fh:
        r = csv.reader(fh); next(r)
        for m, y, label, q in r:
            label = label.strip(); ym = f'{int(y):04d}-{MONTHS[m.strip()]:02d}'
            q = float(q) if q.strip() else None
            if label == cfg['checkTotal']: total[ym] = q
            if label in cfg['totals']: continue
            if label not in cfg['rows']: unknown.add(label); continue
            fid = cfg['rows'][label][0]
            if q is not None: vals.setdefault(fid, {})[ym] = vals.get(fid, {}).get(ym, 0) + q
            else: vals.setdefault(fid, {}).setdefault(ym, None)
    if unknown: sys.exit(f'Unmapped rows in {path}: {sorted(unknown)} - add them to COUNTRIES[{cc!r}]')
    months = sorted({ym for s in vals.values() for ym in s} | set(total))
    for ym in months:  # refinery rows must add up to the published grand total
        s = sum(v.get(ym) or 0 for v in vals.values())
        if total.get(ym) is not None and abs(s - total[ym]) > 0.5: sys.exit(f'{ym}: refineries {s:.1f} != {cfg["checkTotal"]} {total[ym]:.1f}')
    comp = {fid: grp for _, (fid, grp) in cfg['rows'].items()}
    refs = [dict(tbId=fid, name=cfg['names'][fid], company=comp[fid],
                 kt=[(round(vals[fid][ym], 2) if vals[fid].get(ym) is not None else None) for ym in months]) for fid in sorted(vals)]
    data = json.load(open(out)) if os.path.exists(out) else {'schema': 1, 'metric': 'crude oil processed', 'unit': "'000 metric tonnes per month", 'countries': {}}
    data['countries'][cc] = dict(name=cfg['name'], source=cfg['source'], fyStartMonth=cfg['fyStartMonth'], months=months,
                                 refineries=refs, notes=cfg['notes'], builtOn=datetime.date.today().isoformat())
    os.makedirs(os.path.dirname(out) or '.', exist_ok=True)
    json.dump(data, open(out, 'w'), ensure_ascii=False, separators=(',', ':'))
    print(f'{cc}: {len(refs)} refineries, {months[0]} to {months[-1]} -> {out}')

if __name__ == '__main__':
    build(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else 'data/refinery-throughput.json')
