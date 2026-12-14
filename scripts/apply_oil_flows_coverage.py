"""Add the "What TankBazaar tracks" panel to the Oil Flows page (index.html must already have
the Oil Flows page from apply_oil_flows_page.py). Anchored edits; stops without writing if an anchor is missing.

Usage (from the repo root): python scripts/apply_oil_flows_coverage.py index.html
"""
import sys

COV = r'''// TankBazaar coverage beside the JODI figures: the facilities TankBazaar tracks in the selected country.
// Terminal records hold the country as a name ("USA", "UK", "Czech Republic"…), JODI uses ISO codes, so names
// are matched through the browser's English country names plus the aliases below. Counts leave out
// decommissioned and closed sites. Storage capacity is the sum of the recorded capacity (kbbl) of facilities
// with a storage role; it is what TankBazaar has recorded, not the country's total, and not a utilisation figure.
const OF_TB_ALIASES = { US: ['USA', 'United States', 'United States of America'], GB: ['UK', 'United Kingdom', 'Great Britain'], AE: ['UAE'],
  KR: ['South Korea', 'Korea'], RU: ['Russia'], TW: ['Taiwan'], CZ: ['Czech Republic', 'Czechia'], HK: ['Hong Kong'], MK: ['North Macedonia', 'Macedonia'],
  TT: ['Trinidad and Tobago'], MM: ['Myanmar', 'Burma'], TR: ['Turkey', 'Türkiye'], CI: ['Ivory Coast', "Cote d'Ivoire"], CG: ['Republic of the Congo', 'Congo'],
  CD: ['DRC', 'Democratic Republic of the Congo'], BA: ['Bosnia and Herzegovina'], VN: ['Vietnam'], IR: ['Iran'], SY: ['Syria'], VE: ['Venezuela'], BO: ['Bolivia'],
  MD: ['Moldova'], LA: ['Laos'], BN: ['Brunei'], SZ: ['Eswatini', 'Swaziland'] };
// What each JODI product means in TankBazaar's free-text product tags.
const OF_TB_PRODUCT_RE = {
  CRUDEOIL: /crude/i, LPG: /\blpg\b|propane|butane/i, NAPHTHA: /naphtha/i,
  GASOLINE: /gasoline|petrol|\bpms\b|\bai-9|ron\b/i, KEROSENE: /kerosene|\bjet\b|jet fuel|jet a|avtur|avgas|aviation|\bsaf\b|\bjp-\d/i,
  GASDIES: /diesel|gas ?oil|\bulsd\b|\bago\b|heating oil|distillate/i, RESFUEL: /fuel oil|\bhfo\b|\bifo\b|residual|bunker|furnace oil|marine fuel|no\. ?6/i,
  TOTPRODS: /gasoline|petrol|diesel|gas ?oil|kerosene|\bjet\b|aviation|fuel oil|\blpg\b|naphtha|product|fuels\b|bunker|residual|distillate/i };
let ofTbCodeByName = null, ofCovTries = 0;
function ofNorm(s) { return String(s || '').normalize('NFKD').replace(/[̀-ͯ]/g, '').toLowerCase().replace(/&/g, 'and').replace(/\(.*?\)/g, '').replace(/[^a-z]+/g, ' ').trim(); }
function ofTbCode(name) {
  if (!ofTbCodeByName) {
    ofTbCodeByName = {};
    Object.keys(ofData.countries).forEach(cc => { [ofName(cc)].concat(OF_TB_ALIASES[cc] || []).forEach(n => { ofTbCodeByName[ofNorm(n)] = cc; }); });
  }
  return ofTbCodeByName[ofNorm(name)] || null;
}
function ofTbFacilities(cc) {
  if (typeof terminals === 'undefined') return [];
  return terminals.filter(t => !/decommissioned|closed/i.test(t.siteStatus || '') && ofTbCode(t.country) === cc);
}
function ofHasStorage(t) { const fc = t.facilityClass && t.facilityClass.length ? t.facilityClass : ['storage']; return fc.includes('storage'); }
function ofHandles(t, p) { const re = OF_TB_PRODUCT_RE[p]; return !!re && (t.products || []).some(x => re.test(String(x))); }
function ofMbbl(kbbl) { return (kbbl / 1000).toLocaleString(undefined, { maximumFractionDigits: kbbl >= 10000 ? 0 : 1 }); }
function ofCoverageHtml(cc, p, li) {
  const pName = p === 'CRUDEOIL' ? 'crude oil' : ofData.products[p].toLowerCase(), cName = ofEsc(ofName(cc));
  const head = '<div class="chart-card" style="margin-bottom:16px;"><div class="chart-title">What TankBazaar tracks in ' + cName + '</div>';
  if (typeof terminals === 'undefined' || !terminals.length) {
    return head + '<div style="font-size:11px;color:var(--text-muted);padding:4px 0 2px;">Facility data is not loaded. Sign in with an approved account to see the terminals and plants TankBazaar tracks here beside the national figures.</div></div>';
  }
  const all = ofTbFacilities(cc);
  if (!all.length) return head + '<div style="font-size:11px;color:var(--text-muted);padding:4px 0 2px;">No facilities recorded for ' + cName + ' yet.</div></div>';
  const cat = t => (typeof facilityCategory === 'function' ? facilityCategory(t) : 'storage');
  const nStore = all.filter(t => cat(t) === 'storage').length, nRef = all.filter(t => cat(t) === 'refineries').length, nOther = all.length - nStore - nRef;
  const capAll = all.filter(ofHasStorage).reduce((s, t) => s + (+t.cap || 0), 0);
  const prod = all.filter(t => ofHandles(t, p)), capProd = prod.filter(ofHasStorage).reduce((s, t) => s + (+t.cap || 0), 0);
  const stk = ofSer(cc, p, 'CLOSTLV'), stkV = (stk && li >= 0) ? stk[li] : null;
  const top = prod.filter(ofHasStorage).sort((a, b) => (+b.cap || 0) - (+a.cap || 0)).slice(0, 6);
  const stat = (label, val, sub) => '<div style="min-width:150px;flex:1;"><div class="kpi-label">' + label + '</div><div style="font-family:var(--font-display);font-size:20px;font-weight:800;color:var(--text);margin:4px 0 2px;">' + val + '</div><div style="font-size:10px;color:var(--text-dim);">' + sub + '</div></div>';
  return head +
    '<div style="display:flex;flex-wrap:wrap;gap:16px;margin:8px 0 12px;">' +
      stat('Facilities tracked', all.length.toLocaleString(), nStore + ' storage terminals · ' + nRef + ' refineries · ' + nOther + ' other plants') +
      stat('Storage capacity recorded', ofMbbl(capAll) + ' <span style="font-size:11px;font-weight:400;color:var(--text-dim);">million bbl</span>', 'sum of recorded capacity, all products') +
      stat('Handling ' + ofEsc(pName), prod.length.toLocaleString(), prod.length ? ofMbbl(capProd) + ' million bbl recorded capacity (shared with other products)' : 'no facility tagged with this product') +
      stat('JODI ' + ofEsc(pName) + ' stocks', stkV == null ? '—' : ofMbbl(stkV) + ' <span style="font-size:11px;font-weight:400;color:var(--text-dim);">million bbl</span>', stkV == null ? 'not reported' : 'national, end of ' + ofMon(ofData.months[li])) +
    '</div>' +
    (top.length ? '<div style="font-size:10px;color:var(--text-dim);margin-bottom:6px;">Largest recorded ' + ofEsc(pName) + ' storage:</div><div style="display:flex;flex-wrap:wrap;gap:6px 14px;font-size:11px;margin-bottom:10px;">' +
      top.map(t => '<a href="#/facility/' + t.id + '" onclick="tbOpenFacilityWhenReady(' + JSON.stringify(t.id).replace(/"/g, '&quot;') + ');return false;" style="color:var(--accent2);">' + ofEsc(t.name) + '</a><span style="color:var(--text-dim);margin-left:-8px;"> · ' + ofMbbl(+t.cap || 0) + ' mb</span>').join('') + '</div>' : '') +
    '<div style="display:flex;flex-wrap:wrap;gap:8px;">' +
      '<button class="region-btn" onclick="ofShowOnMap(\'' + cc + '\',\'\')">Show all ' + all.length + ' on the map</button>' +
      (prod.length ? '<button class="region-btn" onclick="ofShowOnMap(\'' + cc + '\',\'' + p + '\')">Show the ' + prod.length + ' handling ' + ofEsc(pName) + '</button>' : '') +
    '</div>' +
    '<div style="font-size:9.5px;color:var(--text-dim);margin-top:10px;line-height:1.5;">Recorded capacity is what TankBazaar holds for the facilities it tracks, not the country\'s total capacity, and JODI stocks include oil held at refineries and by governments, so the two figures are context for each other, not a fill rate. Product matching uses each facility\'s product tags.</div></div>';
}
function ofShowOnMap(cc, p) {
  const list = ofTbFacilities(cc).filter(t => !p || ofHandles(t, p));
  if (!list.length || typeof tbSetCompanyFilter !== 'function') return;
  const label = ofName(cc) + (p ? ' · ' + (p === 'CRUDEOIL' ? 'crude oil' : ofData.products[p]) : '') + ' facilities';
  tbSetCompanyFilter({ s: 'country:' + cc + ':' + p, n: label, f: list.map(t => t.id) });
  switchView('map');
  setTimeout(() => tbFitTerminals(list), 250);
}
// Terminals arrive after sign-in, possibly after the page was opened: re-render once they are there.
function ofCoverageWait() {
  if (typeof terminals !== 'undefined' && terminals.length) { ofCovTries = 0; if (document.getElementById('flow-panel')?.classList.contains('active')) ofRender(); return; }
  if (++ofCovTries < 20) setTimeout(ofCoverageWait, 3000);
}

'''

EDITS = [
    ("// Largest importers and exporters of the selected product", COV + "// Largest importers and exporters of the selected product"),
    ("Pick another product or country.</div>' + ofRankHtml()", "Pick another product or country.</div>' + ofCoverageHtml(cc, p, -1) + ofRankHtml()"),
    ("""    '</div>' +
    '<div class="charts-grid" style="margin-bottom:16px;">' +
      '<div class="chart-card"><div class="chart-title">Imports and exports (kb/d)</div>""",
     """    '</div>' + ofCoverageHtml(cc, p, li) +
    '<div class="charts-grid" style="margin-bottom:16px;">' +
      '<div class="chart-card"><div class="chart-title">Imports and exports (kb/d)</div>"""),
    ("""  ofRender();
}
function ofSetCountry(c)""", """  ofRender();
  if (typeof terminals === 'undefined' || !terminals.length) { ofCovTries = 0; setTimeout(ofCoverageWait, 3000); }
}
function ofSetCountry(c)"""),
]

def main(path):
    s = open(path, encoding='utf-8', newline='').read()
    if 'function ofCoverageHtml' in s: sys.exit('Coverage panel already present. Nothing written.')
    for old, new in EDITS:
        if s.count(old) != 1: sys.exit('Anchor not found or not unique: ' + old[:70] + '. Nothing written.')
        s = s.replace(old, new)
    open(path, 'w', encoding='utf-8', newline='').write(s)
    print('Coverage panel added to', path)

if __name__ == '__main__':
    if len(sys.argv) < 2: sys.exit(__doc__)
    main(sys.argv[1])
