"""Rebuild the Terminal Benchmarking page in index.html: storage facilities only, every capacity graded by the
evidence on its record (A sourced capacity, B source on record, C unsourced value, D default or missing).
Anchored edits; stops without writing if an anchor is missing.

Usage (from the repo root): python scripts/apply_benchmark_page.py index.html
"""
import sys

HTML = r'''<!-- BENCHMARK VIEW: storage terminals, capacity graded by the evidence on each record -->
    <div class="view-panel" id="benchmark-panel">
      <div class="panel-header">
        <div class="panel-title">Terminal Benchmarking</div>
        <div class="panel-subtitle">Storage facilities TankBazaar tracks, with every capacity graded by the evidence on its record. Benchmarks use sourced capacity unless you choose otherwise.</div>
      </div>
      <div style="display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin-bottom:12px;">
        <select id="bm-country" onchange="bmSetCountry(this.value)" style="background:var(--surface);border:1px solid var(--border);border-radius:8px;color:var(--text);font-family:var(--font-mono);font-size:11px;padding:7px 10px;width:auto;min-width:220px;max-width:100%;"></select>
        <div class="region-selector" id="bm-evidence" style="margin:0;"></div>
      </div>
      <div id="bm-body"><div style="padding:18px;color:var(--text-muted);">Loading facilities…</div></div>
    </div>

    
'''

JS = r'''function initBenchmarkCharts() { bmRender(); }

// ─── TERMINAL BENCHMARKING ────────────────────────────────────────────────────
// T3 (14 Dec 2026): rebuilt. The old page averaged placeholder occupancy values, labelled storage as
// kb/d and ranked facilities as "operators". Now every storage facility's capacity carries an evidence grade:
//   A  Sourced capacity   - a capacity statement taken from an operator/government page (storageCapacity)
//   B  Source on record   - the record cites a source (infoSrc) but has no capacity statement
//   C  Unsourced value    - a capacity with no source on the record (may be right, not yet evidenced)
//   D  Default or missing - no capacity, or a value repeated across many unsourced records (a placeholder)
// Capacity (t.cap) is storage in thousand barrels (kbbl). Occupancy, tank and berth counts are mostly
// placeholders in the data and are not used for benchmarks.
const BM_GRADES = {
  A: { label: 'Sourced capacity', color: '#6fd98f', note: 'capacity statement from an operator or government source' },
  B: { label: 'Source on record', color: '#4fd1c5', note: 'record cites a source, capacity not quoted from it' },
  C: { label: 'Unsourced value', color: '#d9a441', note: 'capacity with no source on the record yet' },
  D: { label: 'Default or missing', color: '#5c6b63', note: 'no capacity, or a placeholder value repeated across records' },
};
const BM_EVIDENCE = { AB: ['A', 'B'], ABC: ['A', 'B', 'C'], ALL: ['A', 'B', 'C', 'D'] };
const BM_EVIDENCE_LABEL = { AB: 'Sourced only (A–B)', ABC: 'Excluding defaults (A–C)', ALL: 'All records' };
const BM_EVIDENCE_SHORT = { AB: 'sourced capacity only (A–B)', ABC: 'excluding defaults (A–C)', ALL: 'all records' };
const BM_COUNTRY_ALIAS = { 'United States': 'USA', 'United States of America': 'USA', 'United Kingdom': 'UK', 'Czechia': 'Czech Republic', "Cote d'Ivoire": 'Ivory Coast', "Côte d'Ivoire": 'Ivory Coast' };
const BM_PRODUCTS = [['Crude', /crude/i], ['Gasoline', /gasoline|petrol/i], ['Diesel / gasoil', /diesel|gas ?oil|ulsd|heating oil/i], ['Jet / kerosene', /\bjet\b|kerosene|avtur|aviation|\bsaf\b/i],
  ['Fuel oil', /fuel oil|\bhfo\b|residual|bunker|marine fuel/i], ['LPG', /\blpg\b|propane|butane/i], ['LNG', /\blng\b/i], ['Naphtha', /naphtha/i], ['Chemicals', /chemical|methanol|benzene|xylene|styrene|glycol/i], ['Biofuels', /bio|ethanol|fame|renewable/i]];
const BM_SIZE_BINS = [[0, 100, '< 0.1'], [100, 500, '0.1–0.5'], [500, 1000, '0.5–1'], [1000, 2500, '1–2.5'], [2500, 5000, '2.5–5'], [5000, 10000, '5–10'], [10000, Infinity, '> 10']];
const BM_REPEAT_MIN = 25; // a capacity shared by this many unsourced records is treated as a placeholder
let bmEvidence = 'AB', bmCountry = '', bmCharts = {};

function bmEsc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c])); }
function bmCountryOf(t) { const c = String(t.country || '').trim(); return BM_COUNTRY_ALIAS[c] || c || 'Unknown'; }
function bmIsStorage(t) {
  const fc = t.facilityClass && t.facilityClass.length ? t.facilityClass : ['storage'];
  return fc.includes('storage') && !/decommissioned|closed/i.test(t.siteStatus || '');
}
function bmMb(kbbl, dp) { return (kbbl / 1000).toLocaleString(undefined, { maximumFractionDigits: dp == null ? (kbbl >= 100000 ? 0 : 1) : dp }); }
// Grade every storage record once per render (repeated-value detection needs the whole set).
function bmGraded() {
  const all = (typeof terminals !== 'undefined' ? terminals : []).filter(bmIsStorage);
  const rep = {};
  all.forEach(t => { if (!t.storageCapacity && !t.infoSrc && +t.cap > 0) rep[+t.cap] = (rep[+t.cap] || 0) + 1; });
  all.forEach(t => {
    const cap = +t.cap || 0;
    t._bmGrade = t.storageCapacity ? 'A' : t.infoSrc ? 'B' : (cap <= 0 || rep[cap] >= BM_REPEAT_MIN) ? 'D' : 'C';
    const flags = [];
    if (t._bmGrade === 'C' && cap >= 10000) flags.push('over 10 million bbl with no source');
    if (+t.tanks > 1 && cap / +t.tanks > 1500 && !/cavern|underground/i.test((t.tankType || '') + ' ' + (t.tankInfo || '') + ' ' + t.name)) flags.push('more than 1.5 million bbl per tank');
    t._bmFlags = flags;
  });
  return all;
}
function bmSetEvidence(e) { bmEvidence = e; bmRender(); }
function bmSetCountry(c) { bmCountry = c; bmRender(); }

function bmRender() {
  const body = document.getElementById('bm-body'); if (!body) return;
  const all = bmGraded();
  document.getElementById('bm-evidence').innerHTML = Object.keys(BM_EVIDENCE).map(k => '<button class="region-btn' + (k === bmEvidence ? ' active' : '') + '" onclick="bmSetEvidence(\'' + k + '\')">' + BM_EVIDENCE_LABEL[k] + '</button>').join('');
  if (!all.length) { body.innerHTML = '<div style="padding:18px;color:var(--text-muted);">Facility data is not loaded. Sign in with an approved account to see the benchmarks.</div>'; return; }
  // country list (by recorded capacity)
  const byC = {}; all.forEach(t => { const c = bmCountryOf(t); byC[c] = (byC[c] || 0) + (+t.cap || 0); });
  const cList = Object.keys(byC).sort((a, b) => a.localeCompare(b));
  if (bmCountry && !byC[bmCountry]) bmCountry = '';
  document.getElementById('bm-country').innerHTML = '<option value="">All countries (' + cList.length + ')</option>' + cList.map(c => '<option value="' + bmEsc(c) + '"' + (c === bmCountry ? ' selected' : '') + '>' + bmEsc(c) + '</option>').join('');
  const scope = bmCountry ? all.filter(t => bmCountryOf(t) === bmCountry) : all;
  const ok = BM_EVIDENCE[bmEvidence], sel = scope.filter(t => ok.includes(t._bmGrade) && +t.cap > 0);
  const sum = a => a.reduce((s, t) => s + (+t.cap || 0), 0);
  const gCap = {}, gN = {}; Object.keys(BM_GRADES).forEach(g => { gCap[g] = 0; gN[g] = 0; });
  scope.forEach(t => { gCap[t._bmGrade] += +t.cap || 0; gN[t._bmGrade]++; });
  const scopeCap = sum(scope), selCap = sum(sel), srcCap = gCap.A + gCap.B;
  const sizes = sel.map(t => +t.cap).sort((a, b) => a - b), median = sizes.length ? sizes[Math.floor(sizes.length / 2)] : 0;
  const acc = { independent: 0, captive: 0, unknown: 0 }; sel.forEach(t => { acc[t.access === 'independent' || t.access === 'captive' ? t.access : 'unknown'] += +t.cap || 0; });
  const accKnown = acc.independent + acc.captive;
  const where = bmCountry ? bmEsc(bmCountry) : 'all countries';
  const kpi = (cls, label, val, unit, sub) => '<div class="kpi-card ' + cls + '"><div class="kpi-label">' + label + '</div><div class="kpi-value">' + val + (unit ? '<span style="font-size:11px;font-weight:400;color:var(--text-dim);margin-left:4px;">' + unit + '</span>' : '') + '</div><div class="kpi-delta" style="color:var(--text-dim);">' + sub + '</div></div>';
  const flagged = scope.filter(t => t._bmFlags.length).sort((a, b) => (+b.cap || 0) - (+a.cap || 0));
  const top = [...sel].sort((a, b) => (+b.cap || 0) - (+a.cap || 0)).slice(0, 25);
  const badge = g => '<span title="' + bmEsc(BM_GRADES[g].label + ': ' + BM_GRADES[g].note) + '" style="display:inline-block;min-width:16px;text-align:center;font-size:9.5px;font-weight:700;padding:1px 5px;border-radius:4px;background:' + BM_GRADES[g].color + '33;color:' + BM_GRADES[g].color + ';border:1px solid ' + BM_GRADES[g].color + '88;">' + g + '</span>';
  const link = t => '<a href="#/facility/' + t.id + '" onclick="tbOpenFacilityWhenReady(' + JSON.stringify(t.id).replace(/"/g, '&quot;') + ');return false;" style="color:var(--text);">' + bmEsc(t.name) + '</a>';
  const src = t => /^https?:\/\//.test(t.infoSrc || '') ? '<a href="' + bmEsc(t.infoSrc) + '" target="_blank" rel="noopener" style="color:var(--accent2);">source</a>' : (t.infoSrc ? '<span style="color:var(--text-dim);" title="' + bmEsc(t.infoSrc) + '">' + bmEsc(String(t.infoSrc).slice(0, 18)) + '</span>' : '<span style="color:var(--text-dim);">—</span>');
  body.innerHTML =
    '<div class="kpi-grid" style="grid-template-columns:repeat(auto-fit,minmax(180px,1fr));">' +
      kpi('', 'Storage capacity', bmMb(selCap), 'million bbl', sel.length.toLocaleString() + ' facilities · ' + where + ' · ' + BM_EVIDENCE_SHORT[bmEvidence]) +
      kpi('green', 'Capacity with a source', scopeCap ? Math.round(srcCap / scopeCap * 100) + '%' : '—', '', bmMb(srcCap) + ' of ' + bmMb(scopeCap) + ' million bbl recorded · ' + (gN.A + gN.B).toLocaleString() + ' of ' + scope.length.toLocaleString() + ' facilities') +
      kpi('orange', 'Median facility', bmMb(median, 2), 'million bbl', 'half of the facilities are smaller') +
      kpi('gold', 'Independent share', accKnown ? Math.round(acc.independent / accKnown * 100) + '%' : '—', '', accKnown ? 'of capacity where access is known (' + Math.round(accKnown / (selCap || 1) * 100) + '% of it)' : 'access not recorded for these facilities') +
    '</div>' +
    '<div class="charts-grid" style="margin-bottom:16px;">' +
      '<div class="chart-card"><div class="chart-title">Recorded capacity by evidence grade</div><div class="chart-wrap"><canvas id="bmGradeChart"></canvas></div></div>' +
      '<div class="chart-card"><div class="chart-title">' + (bmCountry ? 'Capacity in ' + bmEsc(bmCountry) + ' by location type, coloured by evidence' : 'Capacity by country, coloured by evidence · click a bar to open the country') + ' (million bbl)</div><div class="chart-wrap" style="height:300px;"><canvas id="bmCountryChart"></canvas></div></div>' +
      '<div class="chart-card"><div class="chart-title">Largest companies by storage capacity (million bbl)</div><div class="chart-wrap" style="height:300px;"><canvas id="bmCompanyChart"></canvas></div></div>' +
      '<div class="chart-card"><div class="chart-title">Facility size distribution (million bbl)</div><div class="chart-wrap" style="height:300px;"><canvas id="bmSizeChart"></canvas></div></div>' +
      '<div class="chart-card"><div class="chart-title">Capacity at facilities handling each product (million bbl)</div><div class="chart-wrap" style="height:300px;"><canvas id="bmProductChart"></canvas></div></div>' +
      '<div class="chart-card"><div class="chart-title">Location and access (million bbl)</div><div class="chart-wrap" style="height:300px;"><canvas id="bmAccessChart"></canvas></div></div>' +
    '</div>' +
    '<div class="panel-title" style="font-size:14px;margin:6px 0 8px;">Largest facilities · ' + where + ' · ' + BM_EVIDENCE_SHORT[bmEvidence] + '</div>' +
    '<div class="bench-table-wrap"><table class="bench-table"><thead><tr><th>#</th><th>Facility</th><th>Country</th><th>Company</th><th>Type</th><th>Capacity (million bbl)</th><th>Evidence</th><th>Source</th></tr></thead><tbody>' +
      top.map((t, i) => '<tr><td>' + (i + 1) + '</td><td class="t-name">' + link(t) + (t._bmFlags.length ? ' <span title="' + bmEsc('Check: ' + t._bmFlags.join('; ')) + '" style="color:#e05c4f;">⚠</span>' : '') + '</td><td>' + bmEsc(bmCountryOf(t)) + '</td><td>' + bmEsc(typeof tbOwnerOf === 'function' ? tbOwnerOf(t) : (t.op || '')) + '</td>' +
        '<td><span style="color:' + getTypeColor(t) + ';font-size:10px;white-space:nowrap;">● ' + TERMINAL_TYPES[terminalType(t)].short + '</span></td>' +
        '<td class="t-val">' + bmMb(+t.cap, 2) + '<div class="bench-bar"><div class="bench-bar-fill" style="width:' + ((+t.cap) / (+top[0].cap || 1) * 100).toFixed(0) + '%;background:' + BM_GRADES[t._bmGrade].color + ';"></div></div></td>' +
        '<td>' + badge(t._bmGrade) + '</td><td style="font-size:10px;">' + src(t) + '</td></tr>').join('') +
    '</tbody></table></div>' +
    (flagged.length ? '<div class="chart-card" style="margin:16px 0;"><div class="chart-title">To review: ' + flagged.length + ' capacit' + (flagged.length === 1 ? 'y looks' : 'ies look') + ' implausible · ' + where + '</div>' +
      '<div style="font-size:11px;line-height:1.9;margin-top:6px;">' + flagged.slice(0, 15).map(t => link(t) + ' <span style="color:var(--text-dim);">· ' + bmEsc(bmCountryOf(t)) + ' · ' + bmMb(+t.cap, 1) + ' mb · ' + bmEsc(t._bmFlags.join('; ')) + '</span>').join('<br>') +
      (flagged.length > 15 ? '<br><span style="color:var(--text-dim);">…and ' + (flagged.length - 15) + ' more</span>' : '') + '</div></div>' : '') +
    '<div style="font-size:10px;color:var(--text-dim);line-height:1.6;margin:8px 0 24px;">' + Object.keys(BM_GRADES).map(g => badge(g) + ' ' + bmEsc(BM_GRADES[g].label) + ' – ' + bmEsc(BM_GRADES[g].note) + ' (' + gN[g].toLocaleString() + ' facilities, ' + bmMb(gCap[g]) + ' mb)').join('<br>') +
      '<br>Capacity is storage in barrels as recorded; facilities that are closed or decommissioned, and plants with no storage role, are left out. Product capacity counts a facility under every product it handles, so those bars overlap. Occupancy, tank and berth counts are not benchmarked because most records hold placeholder values.</div>';

  whenChartReady(function () {
    const mk = (id, cfg) => { if (bmCharts[id]) bmCharts[id].destroy(); const el = document.getElementById(id); if (el) bmCharts[id] = new Chart(el.getContext('2d'), cfg); };
    const tick = { color: '#7d9388', font: { size: 9 } }, grid = { color: '#24362c' }, legend = { labels: { color: '#7d9388', font: { family: 'IBM Plex Mono', size: 9 }, boxWidth: 10 } };
    const hbar = (labels, datasets, stacked, onClick) => ({ type: 'bar', data: { labels, datasets },
      options: { indexAxis: 'y', responsive: true, maintainAspectRatio: false, plugins: { legend: datasets.length > 1 ? legend : { display: false } },
        onClick: onClick || undefined,
        scales: { x: { stacked, beginAtZero: true, ticks: tick, grid }, y: { stacked, ticks: { color: '#b9c7bf', font: { size: 9 } }, grid: { display: false } } } } });
    const G = Object.keys(BM_GRADES);
    mk('bmGradeChart', { type: 'doughnut', data: { labels: G.map(g => g + ' · ' + BM_GRADES[g].label), datasets: [{ data: G.map(g => +(gCap[g] / 1000).toFixed(1)), backgroundColor: G.map(g => BM_GRADES[g].color + 'cc'), borderColor: G.map(g => BM_GRADES[g].color), borderWidth: 1 }] },
      options: { responsive: true, maintainAspectRatio: false, plugins: { legend: { position: 'right', labels: legend.labels }, tooltip: { callbacks: { label: c => c.label + ': ' + c.parsed.toLocaleString() + ' mb (' + G.map(g => gN[g])[c.dataIndex].toLocaleString() + ' facilities)' } } } } });
    // company grouping (registered owner where linked, else operator)
    const byCo = {}; sel.forEach(t => { const co = (typeof tbOwnerOf === 'function' ? tbOwnerOf(t) : t.op) || 'Not linked'; byCo[co] = (byCo[co] || 0) + (+t.cap || 0); });
    const cos = Object.entries(byCo).filter(([c]) => c && c !== '—' && c !== 'Not linked').sort((a, b) => b[1] - a[1]).slice(0, 12);
    mk('bmCompanyChart', hbar(cos.map(c => c[0].length > 34 ? c[0].slice(0, 33) + '…' : c[0]), [{ data: cos.map(c => +(c[1] / 1000).toFixed(1)), backgroundColor: '#e8c170aa', borderColor: '#e8c170', borderWidth: 1, borderRadius: 2 }], false));
    if (bmCountry) {
      // within one country: show grades by facility type instead of by country
      const types = Object.keys(TERMINAL_TYPES), tCap = g => types.map(k => +(scope.filter(t => terminalType(t) === k && t._bmGrade === g).reduce((s, t) => s + (+t.cap || 0), 0) / 1000).toFixed(1));
      mk('bmCountryChart', hbar(types.map(k => TERMINAL_TYPES[k].label), G.map(g => ({ label: g + ' ' + BM_GRADES[g].label, data: tCap(g), backgroundColor: BM_GRADES[g].color + 'bb', borderColor: BM_GRADES[g].color, borderWidth: 1 })), true));
    } else {
      const cs = Object.entries(byC).sort((a, b) => b[1] - a[1]).slice(0, 15).map(c => c[0]);
      const cg = (c, g) => +(all.filter(t => bmCountryOf(t) === c && t._bmGrade === g).reduce((s, t) => s + (+t.cap || 0), 0) / 1000).toFixed(1);
      mk('bmCountryChart', hbar(cs, G.map(g => ({ label: g + ' ' + BM_GRADES[g].label, data: cs.map(c => cg(c, g)), backgroundColor: BM_GRADES[g].color + 'bb', borderColor: BM_GRADES[g].color, borderWidth: 1 })), true,
        (e, els) => { if (els.length) bmSetCountry(cs[els[0].index]); }));
    }
    const bins = BM_SIZE_BINS.map(([lo, hi]) => sel.filter(t => +t.cap >= lo && +t.cap < hi).length);
    mk('bmSizeChart', { type: 'bar', data: { labels: BM_SIZE_BINS.map(b => b[2]), datasets: [{ label: 'Facilities', data: bins, backgroundColor: '#4fd1c5aa', borderColor: '#4fd1c5', borderWidth: 1, borderRadius: 2 }] },
      options: { responsive: true, maintainAspectRatio: false, plugins: { legend: { display: false }, tooltip: { callbacks: { label: c => c.parsed.y + ' facilities' } } }, scales: { x: { ticks: tick, grid }, y: { beginAtZero: true, ticks: tick, grid } } } });
    const prod = BM_PRODUCTS.map(([name, re]) => [name, sel.filter(t => (t.products || []).some(p => re.test(String(p)))).reduce((s, t) => s + (+t.cap || 0), 0)]).sort((a, b) => b[1] - a[1]);
    mk('bmProductChart', hbar(prod.map(p => p[0]), [{ data: prod.map(p => +(p[1] / 1000).toFixed(1)), backgroundColor: '#a78bfaaa', borderColor: '#a78bfa', borderWidth: 1, borderRadius: 2 }], false));
    const typeCap = Object.keys(TERMINAL_TYPES).map(k => +(sel.filter(t => terminalType(t) === k).reduce((s, t) => s + (+t.cap || 0), 0) / 1000).toFixed(1));
    mk('bmAccessChart', hbar(Object.values(TERMINAL_TYPES).map(v => v.label).concat(['Independent', 'Captive', 'Access not recorded']),
      [{ data: typeCap.concat([acc.independent, acc.captive, acc.unknown].map(v => +(v / 1000).toFixed(1))), backgroundColor: Object.values(TERMINAL_TYPES).map(v => v.color + 'bb').concat(['#6fd98fbb', '#e05c4fbb', '#5c6b63bb']), borderWidth: 0, borderRadius: 2 }], false));
  });
}

'''

def main(path):
    s = open(path, encoding='utf-8', newline='').read()
    if 'function bmGraded' in s: sys.exit('Benchmark page already rebuilt. Nothing written.')
    def swap(start, end, new, label):
        nonlocal s
        a = s.find(start); b = s.find(end, a + 1) if a >= 0 else -1
        if a < 0 or b < 0 or s.count(start) != 1: sys.exit(f'Anchor not found or not unique: {label}. Nothing written.')
        s = s[:a] + new + s[b:]
    swap('<!-- BENCHMARK VIEW -->', '<!-- MARKET VIEW: refinery', HTML, 'benchmark panel HTML')
    swap('function initBenchmarkCharts() {', '// ─── REFINERY THROUGHPUT (Market view)', JS, 'benchmark JS')
    open(path, 'w', encoding='utf-8', newline='').write(s)
    print('Benchmark page rebuilt in', path)

if __name__ == '__main__':
    if len(sys.argv) < 2: sys.exit(__doc__)
    main(sys.argv[1])
