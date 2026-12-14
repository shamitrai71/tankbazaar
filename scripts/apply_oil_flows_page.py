"""Replace the hardcoded Product Flow page in index.html with the Oil Flows by Country page
that reads data/oil-flows.json (JODI-Oil World Database), and publish that file through netlify.toml.
Anchored edits; stops without writing anything if an anchor is missing.

Usage (from the repo root): python scripts/apply_oil_flows_page.py index.html netlify.toml
"""
import sys

HTML = r'''<!-- OIL FLOWS VIEW: JODI-Oil monthly data by country (data/oil-flows.json) -->
    <div class="view-panel" id="flow-panel">
      <div class="panel-header">
        <div class="panel-title">Oil Flows by Country</div>
        <div class="panel-subtitle">Monthly imports, exports, production, refining, demand and stocks, as reported by each country to the JODI-Oil World Database.</div>
      </div>
      <div style="display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin-bottom:12px;">
        <select id="of-country" onchange="ofSetCountry(this.value)" style="background:var(--surface);border:1px solid var(--border);border-radius:8px;color:var(--text);font-family:var(--font-mono);font-size:11px;padding:7px 10px;width:auto;min-width:240px;max-width:100%;"></select>
        <div class="region-selector" id="of-periods" style="margin:0;"></div>
      </div>
      <div class="region-selector" id="of-products"></div>
      <div id="of-body"><div style="padding:18px;color:var(--text-muted);">Loading oil flow data…</div></div>
    </div>

    
'''

JS = r'''// ─── OIL FLOWS (Flow view) ─────────────────────────────────────────────────────
// T3 (14 Dec 2026): replaces the hardcoded "product flow" figures (which had no source).
// Data comes from data/oil-flows.json, built by scripts/build_oil_flows.py from the JODI-Oil
// World Database CSV files (International Energy Forum). Flows are in kb/d; stocks in kbbl.
// JODI publishes countries' own submissions and does not estimate gaps; empty months stay empty.
const flows = []; // legacy: DataService.loadFlows() can still fill this from an optional endpoint; the page no longer uses it
const OF_PRODUCTS = ['CRUDEOIL', 'LPG', 'NAPHTHA', 'GASOLINE', 'KEROSENE', 'GASDIES', 'RESFUEL', 'TOTPRODS'];
const OF_MON = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
const OF_Q_COLOR = { '1': '#6fd98f', '2': '#d9a441', '3': '#7d9388', '4': '#e05c4f' };
let ofData = null, ofCountry = null, ofProduct = 'CRUDEOIL', ofPeriod = '24', ofCharts = {};

function ofEsc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c])); }
function ofMon(ym) { const [y, m] = ym.split('-'); return OF_MON[+m - 1] + ' ' + y; }
function ofName(cc) { return (typeof tbCountryName === 'function' ? tbCountryName(cc) : cc) || cc; }
function ofFmt(v) { return v == null ? '—' : Math.abs(v) >= 100 ? Math.round(v).toLocaleString() : (+v).toLocaleString(undefined, { maximumFractionDigits: 1 }); }
function ofIsCrude(p) { return p === 'CRUDEOIL'; }
// Supply and use flows differ: crude is produced and refined; products come out of refineries and are consumed.
function ofSupplyFlow(p) { return ofIsCrude(p) ? 'INDPROD' : 'REFGROUT'; }
function ofUseFlow(p) { return ofIsCrude(p) ? 'REFINOBS' : 'TOTDEMO'; }
function ofSer(cc, p, f) { const C = ofData.countries[cc]; return (C && C.v[p + '|' + f]) || null; }
function ofQ(cc, p, f, i) { const C = ofData.countries[cc], q = C && C.q[p + '|' + f]; return q == null ? null : (q.length === 1 ? q : q[i]); }
function ofLastIdx(cc, p) {
  let last = -1;
  ['TOTIMPSB', 'TOTEXPSB', ofSupplyFlow(p), ofUseFlow(p), 'CLOSTLV'].forEach(f => {
    const s = ofSer(cc, p, f); if (!s) return;
    for (let i = s.length - 1; i > last; i--) if (s[i] != null) { last = i; break; }
  });
  return last;
}
function ofCountryLast(cc) { return Math.max(...Object.values(ofData.countries[cc].v).map(s => { for (let i = s.length - 1; i >= 0; i--) if (s[i] != null) return i; return -1; })); }

async function tbFlowInit() {
  const body = document.getElementById('of-body');
  if (!ofData) {
    try {
      const res = await fetch('/data/oil-flows.json', { cache: 'no-cache' });
      if (!res.ok) throw new Error('HTTP ' + res.status);
      ofData = await res.json();
    } catch (e) {
      body.innerHTML = '<div style="padding:18px;color:var(--text-muted);">Oil flow data could not be loaded (' + ofEsc(e.message) + ').</div>';
      return;
    }
  }
  const codes = Object.keys(ofData.countries).sort((a, b) => ofName(a).localeCompare(ofName(b)));
  if (!ofCountry) { let saved = null; try { saved = localStorage.getItem('tb_of_country'); } catch (e) {} ofCountry = (saved && ofData.countries[saved]) ? saved : (ofData.countries.US ? 'US' : codes[0]); }
  const M = ofData.months, recent = M.length - 4;
  document.getElementById('of-country').innerHTML = codes.map(c => { const li = ofCountryLast(c);
    return '<option value="' + c + '"' + (c === ofCountry ? ' selected' : '') + '>' + ofEsc(ofName(c)) + (li < recent ? ' (last data ' + ofMon(M[li]) + ')' : '') + '</option>'; }).join('');
  ofRender();
}
function ofSetCountry(c) { ofCountry = c; try { localStorage.setItem('tb_of_country', c); } catch (e) {} ofRender(); }
function ofSetProduct(p) { ofProduct = p; ofRender(); }
function ofSetPeriod(p) { ofPeriod = p; ofRender(); }

function ofRender() {
  const M = ofData.months, P = ofData.products, cc = ofCountry, p = ofProduct, body = document.getElementById('of-body');
  const sel = document.getElementById('of-country'); if (sel && sel.value !== cc) sel.value = cc;
  document.getElementById('of-products').innerHTML = OF_PRODUCTS.map(k => '<button class="region-btn' + (k === p ? ' active' : '') + '" onclick="ofSetProduct(\'' + k + '\')">' + ofEsc(k === 'CRUDEOIL' ? 'Crude oil' : P[k]) + '</button>').join('');
  document.getElementById('of-periods').innerHTML = [['12', '12 months'], ['24', '24 months'], ['all', 'All (' + M[0].slice(0, 4) + '–)']]
    .map(([k, l]) => '<button class="region-btn' + (k === ofPeriod ? ' active' : '') + '" onclick="ofSetPeriod(\'' + k + '\')">' + l + '</button>').join('');
  const sF = ofSupplyFlow(p), uF = ofUseFlow(p);
  const imp = ofSer(cc, p, 'TOTIMPSB'), exp = ofSer(cc, p, 'TOTEXPSB'), sup = ofSer(cc, p, sF), use = ofSer(cc, p, uF), stk = ofSer(cc, p, 'CLOSTLV');
  const li = ofLastIdx(cc, p);
  const pName = p === 'CRUDEOIL' ? 'crude oil' : P[p].toLowerCase();
  if (li < 0) {
    body.innerHTML = '<div style="padding:18px;color:var(--text-muted);">' + ofEsc(ofName(cc)) + ' has not reported ' + ofEsc(pName) + ' figures to JODI since ' + ofMon(M[0]) + '. Pick another product or country.</div>' + ofRankHtml() + ofFootHtml();
    ofDrawRanks(); return;
  }
  const at = (s, i) => (s && i >= 0) ? s[i] : null;
  const yoy = (s) => { const a = at(s, li), b = at(s, li - 12); return (a == null || b == null || b === 0) ? null : (a / b - 1) * 100; };
  const qTxt = (f) => { const q = ofQ(cc, p, f, li); return q ? ofData.quality[q] : ''; };
  const kpi = (cls, label, val, unit, sub) => '<div class="kpi-card ' + cls + '"><div class="kpi-label">' + label + '</div><div class="kpi-value">' + val + '<span style="font-size:11px;font-weight:400;color:var(--text-dim);margin-left:4px;">' + unit + '</span></div><div class="kpi-delta" style="color:var(--text-dim);">' + sub + '</div></div>';
  const chgTxt = (s) => { const c = yoy(s); return c == null ? 'no figure a year earlier' : (c >= 0 ? '+' : '') + c.toFixed(1) + '% vs ' + ofMon(M[li - 12]); };
  const stkV = at(stk, li), useV = at(use, li), cover = (stkV != null && useV) ? Math.round(stkV / useV) : null;
  const n = ofPeriod === 'all' ? li + 1 : Math.min(li + 1, +ofPeriod), i0 = li - n + 1;
  const idx = Array.from({ length: n }, (_, k) => i0 + k);
  body.innerHTML =
    '<div style="font-size:11px;color:var(--text-muted);margin:-6px 0 12px;">' + ofEsc(ofName(cc)) + ' · ' + ofEsc(pName) + ' · latest month reported: <b style="color:var(--text);">' + ofMon(M[li]) + '</b>' +
      (qTxt('TOTIMPSB') ? ' · JODI assessment: ' + ofEsc(qTxt('TOTIMPSB')) : '') + '</div>' +
    '<div class="kpi-grid" style="grid-template-columns:repeat(auto-fit,minmax(170px,1fr));">' +
      kpi('', 'Imports', ofFmt(at(imp, li)), 'kb/d', chgTxt(imp)) +
      kpi('orange', 'Exports', ofFmt(at(exp, li)), 'kb/d', chgTxt(exp)) +
      kpi('green', ofData.flows[sF], ofFmt(at(sup, li)), 'kb/d', chgTxt(sup)) +
      kpi('gold', ofData.flows[uF], ofFmt(at(use, li)), 'kb/d', chgTxt(use)) +
      kpi('', 'Closing stocks', stkV == null ? '—' : (stkV / 1000).toLocaleString(undefined, { maximumFractionDigits: 1 }), 'million bbl', cover ? '≈ ' + cover + ' days of ' + ofData.flows[uF].toLowerCase() : 'end of ' + ofMon(M[li])) +
    '</div>' +
    '<div class="charts-grid" style="margin-bottom:16px;">' +
      '<div class="chart-card"><div class="chart-title">Imports and exports (kb/d)</div><div class="chart-wrap"><canvas id="ofTradeChart"></canvas></div></div>' +
      '<div class="chart-card"><div class="chart-title">' + ofEsc(ofData.flows[sF]) + ' and ' + ofEsc(ofData.flows[uF].toLowerCase()) + ' (kb/d)</div><div class="chart-wrap"><canvas id="ofBalChart"></canvas></div></div>' +
      '<div class="chart-card"><div class="chart-title">Closing stocks (million barrels)</div><div class="chart-wrap"><canvas id="ofStockChart"></canvas></div></div>' +
      '<div class="chart-card"><div class="chart-title">JODI assessment of the import figures</div><div id="ofQualityStrip" style="padding:8px 2px;"></div></div>' +
    '</div>' + ofRankHtml() + ofFootHtml();

  // quality strip: one cell per month for imports
  const qs = document.getElementById('ofQualityStrip');
  qs.innerHTML = '<div style="display:flex;gap:2px;flex-wrap:wrap;">' + idx.map(i => { const q = ofQ(cc, p, 'TOTIMPSB', i), v = at(imp, i);
      return '<div title="' + ofMon(M[i]) + ': ' + (v == null ? 'not reported' : ofEsc(ofData.quality[q] || '')) + '" style="width:12px;height:22px;border-radius:2px;background:' + (v == null ? 'transparent;border:1px dashed var(--border)' : OF_Q_COLOR[q] || '#7d9388') + ';"></div>'; }).join('') + '</div>' +
    '<div style="font-size:10px;color:var(--text-dim);margin-top:10px;line-height:1.8;">' + ['1', '2', '3', '4'].map(q => '<span style="display:inline-block;width:9px;height:9px;border-radius:2px;background:' + OF_Q_COLOR[q] + ';margin-right:5px;"></span>' + ofEsc(ofData.quality[q])).join(' &nbsp; ') +
    ' &nbsp; <span style="display:inline-block;width:9px;height:9px;border:1px dashed var(--border);margin-right:5px;"></span>Not reported</div>';

  whenChartReady(function () {
    const labels = idx.map(i => ofMon(M[i])), pick = s => idx.map(i => at(s, i));
    const axis = { x: { ticks: { color: '#7d9388', font: { size: 9 }, maxTicksLimit: 12 }, grid: { color: '#24362c' } }, y: { beginAtZero: true, ticks: { color: '#7d9388', font: { size: 9 } }, grid: { color: '#24362c' } } };
    const legend = { labels: { color: '#7d9388', font: { family: 'IBM Plex Mono', size: 9 }, boxWidth: 10 } };
    const mk = (id, cfg) => { if (ofCharts[id]) ofCharts[id].destroy(); ofCharts[id] = new Chart(document.getElementById(id).getContext('2d'), cfg); };
    const net = idx.map(i => (at(imp, i) == null || at(exp, i) == null) ? null : +(at(imp, i) - at(exp, i)).toFixed(1));
    mk('ofTradeChart', { type: 'bar', data: { labels, datasets: [
        { label: 'Imports', data: pick(imp), backgroundColor: 'rgba(111,217,143,0.55)', borderColor: '#6fd98f', borderWidth: 1, borderRadius: 2 },
        { label: 'Exports', data: pick(exp), backgroundColor: 'rgba(217,164,65,0.55)', borderColor: '#d9a441', borderWidth: 1, borderRadius: 2 },
        { type: 'line', label: 'Net imports', data: net, borderColor: '#e6ede9', backgroundColor: 'transparent', borderWidth: 1.5, pointRadius: 0, tension: 0.25, spanGaps: false } ] },
      options: { responsive: true, maintainAspectRatio: false, interaction: { mode: 'index', intersect: false }, plugins: { legend }, scales: { x: axis.x, y: Object.assign({}, axis.y, { beginAtZero: false }) } } });
    mk('ofBalChart', { type: 'line', data: { labels, datasets: [
        { label: ofData.flows[sF], data: pick(sup), borderColor: '#4fd1c5', backgroundColor: 'transparent', borderWidth: 2, pointRadius: 0, tension: 0.25 },
        { label: ofData.flows[uF], data: pick(use), borderColor: '#e8c170', backgroundColor: 'transparent', borderWidth: 2, pointRadius: 0, tension: 0.25 } ] },
      options: { responsive: true, maintainAspectRatio: false, interaction: { mode: 'index', intersect: false }, plugins: { legend }, scales: axis } });
    mk('ofStockChart', { type: 'line', data: { labels, datasets: [
        { label: 'Closing stocks', data: idx.map(i => at(stk, i) == null ? null : +(at(stk, i) / 1000).toFixed(2)), borderColor: '#a78bfa', backgroundColor: 'rgba(167,139,250,0.12)', fill: true, borderWidth: 2, pointRadius: 0, tension: 0.25 } ] },
      options: { responsive: true, maintainAspectRatio: false, plugins: { legend: { display: false } }, scales: Object.assign({}, axis, { y: Object.assign({}, axis.y, { beginAtZero: false }) }) } });
    ofDrawRanks();
  });
}

// Largest importers and exporters of the selected product: average over the last 12 months of the
// database, counting only months a country reported (at least 6 of the 12).
function ofRanks() {
  const M = ofData.months, from = M.length - 12, p = ofProduct, out = [], missing = [];
  Object.keys(ofData.countries).forEach(cc => {
    const avg = f => { const s = ofSer(cc, p, f); if (!s) return null; const v = s.slice(from).filter(x => x != null); return v.length >= 6 ? v.reduce((a, b) => a + b, 0) / v.length : null; };
    const i = avg('TOTIMPSB'), e = avg('TOTEXPSB'); if (i != null || e != null) out.push({ cc, i, e });
    else { // reported this product's trade at some point, but not in enough recent months: name the larger ones as left out
      const peak = ['TOTIMPSB', 'TOTEXPSB'].reduce((m, f) => Math.max(m, ...((ofSer(cc, p, f) || []).filter(x => x != null))), 0);
      if (peak >= 50) missing.push({ cc, peak });
    }
  });
  missing.sort((a, b) => b.peak - a.peak);
  return { imp: out.filter(r => r.i).sort((a, b) => b.i - a.i).slice(0, 12), exp: out.filter(r => r.e).sort((a, b) => b.e - a.e).slice(0, 12), from: M[from], to: M[M.length - 1], missing: missing.slice(0, 8).map(r => ofName(r.cc)) };
}
function ofRankHtml() {
  const R = ofRanks(), pName = ofProduct === 'CRUDEOIL' ? 'crude oil' : ofData.products[ofProduct].toLowerCase();
  return '<div class="panel-title" style="font-size:14px;margin:6px 0 4px;">Largest importers and exporters of ' + ofEsc(pName) + '</div>' +
    '<div style="font-size:10px;color:var(--text-dim);margin-bottom:10px;">Average kb/d, ' + ofMon(R.from) + ' – ' + ofMon(R.to) + ', reporting countries only (at least 6 months reported). Click a bar to open that country.' +
      (R.missing.length ? ' Left out for too few recent reports: ' + R.missing.map(ofEsc).join(', ') + '.' : '') + '</div>' +
    '<div class="charts-grid" style="margin-bottom:16px;"><div class="chart-card"><div class="chart-title">Importers</div><div class="chart-wrap" style="height:300px;"><canvas id="ofImpRank"></canvas></div></div>' +
    '<div class="chart-card"><div class="chart-title">Exporters</div><div class="chart-wrap" style="height:300px;"><canvas id="ofExpRank"></canvas></div></div></div>';
}
function ofDrawRanks() {
  whenChartReady(function () {
    const R = ofRanks();
    const draw = (id, rows, key, color) => {
      if (ofCharts[id]) ofCharts[id].destroy();
      const el = document.getElementById(id); if (!el) return;
      ofCharts[id] = new Chart(el.getContext('2d'), { type: 'bar',
        data: { labels: rows.map(r => ofName(r.cc)), datasets: [{ data: rows.map(r => +r[key].toFixed(1)), backgroundColor: rows.map(r => r.cc === ofCountry ? '#e6ede9' : color + '99'), borderColor: color, borderWidth: 1, borderRadius: 2 }] },
        options: { indexAxis: 'y', responsive: true, maintainAspectRatio: false, plugins: { legend: { display: false }, tooltip: { callbacks: { label: c => ofFmt(c.parsed.x) + ' kb/d' } } },
          onClick: (e, els) => { if (els.length) ofSetCountry(rows[els[0].index].cc); },
          scales: { x: { beginAtZero: true, ticks: { color: '#7d9388', font: { size: 9 } }, grid: { color: '#24362c' } }, y: { ticks: { color: '#b9c7bf', font: { size: 9 } }, grid: { display: false } } } } });
    };
    draw('ofImpRank', R.imp, 'i', '#6fd98f'); draw('ofExpRank', R.exp, 'e', '#d9a441');
  });
}
function ofFootHtml() {
  const s = ofData.source;
  return '<div style="font-size:10px;color:var(--text-dim);line-height:1.6;margin:-4px 0 24px;">Source: <a href="' + ofEsc(s.url) + '" target="_blank" rel="noopener" style="color:var(--accent2);">' + ofEsc(s.publisher) + ' — ' + ofEsc(s.title) + '</a>. ' + ofEsc(s.citation) +
    '<br>Figures are each country\'s official monthly submission; JODI does not estimate missing data, so gaps are shown as gaps. Flows in thousand barrels a day (kb/d); stocks are end-of-month primary stocks on national territory (refineries, importers, stockholding agencies and government), in million barrels. ' +
    'Kerosene & jet includes jet fuel. Data ' + ofMon(ofData.months[0]) + ' to ' + ofMon(ofData.months[ofData.months.length - 1]) + ', built ' + ofEsc(ofData.built) + '.</div>';
}

'''

def main(path, toml):
    s = open(path, encoding='utf-8', newline='').read()  # newline='' keeps the file's line endings on Windows
    def swap(start, end, new, label):
        nonlocal s
        a = s.find(start); b = s.find(end, a + 1) if a >= 0 else -1
        if a < 0 or b < 0 or s.count(start) != 1: sys.exit(f'Anchor not found or not unique: {label}. Nothing written.')
        s = s[:a] + new + s[b:]
    swap('<!-- PRODUCT FLOW VIEW -->', '<!-- COMMODITY / FX / METALS PRICES VIEW -->', HTML, 'flow panel HTML')
    swap('// ─── PRODUCT FLOW ──', '// ─── VIEW SWITCHING ──', JS, 'flow JS')
    for old, new in (("if (view === 'flow' && !chartsInit.flow) { whenChartReady(renderFlows); chartsInit.flow=true; }", "if (view === 'flow') { tbFlowInit(); chartsInit.flow=true; }"),
                     ("switchView('flow')\">🛢 Flow<", "switchView('flow')\">🛢 Oil Flows<"),
                     ("switchView('flow')\">🛢 Product Flow<", "switchView('flow')\">🛢 Oil Flows<"),
                     ('<span class="toggle-label">Product Flow Analysis</span>', '<span class="toggle-label">Oil Flows by Country</span>')):
        if s.count(old) != 1: sys.exit('Anchor not found or not unique: ' + old[:60] + '. Nothing written.')
        s = s.replace(old, new)
    t = open(toml, encoding='utf-8', newline='').read()
    cp = 'cp data/refinery-throughput.json dist/data/"'
    if 'oil-flows.json' not in t:
        if t.count(cp) != 1: sys.exit('netlify.toml: build command anchor not found. Nothing written.')
        t = t.replace(cp, 'cp data/refinery-throughput.json data/oil-flows.json dist/data/"')
        t = t.replace('  # data/refinery-throughput.json: public PPAC refinery statistics for the Refining page.\n',
                      '  # data/refinery-throughput.json: public PPAC refinery statistics for the Refining page.\n  # data/oil-flows.json: public JODI-Oil monthly statistics for the Oil Flows page.\n')
    open(path, 'w', encoding='utf-8', newline='').write(s)
    open(toml, 'w', encoding='utf-8', newline='').write(t)
    print('Oil Flows page applied to', path, 'and', toml)

if __name__ == '__main__':
    if len(sys.argv) < 3: sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
