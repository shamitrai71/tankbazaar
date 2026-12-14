"""Show unknown tank, berth and occupancy figures as a dash instead of inventing them: popup,
fact sheet, terminal list and admin table read null as unknown, and the admin 'add terminal' form
no longer fills in 20 tanks, 3 berths, 75% occupancy or 1,000 thousand bbl when a box is left empty.
Goes with terminals seeder V638 (unsourced values cleared). Run after apply_t3_map.py."""
p='index.html'; h=open(p,encoding='utf-8',newline='').read()
def rep(old,new,count=1):
    global h
    assert h.count(old)==count,('anchor',old[:70],h.count(old)); h=h.replace(old,new)
rep("  document.getElementById('p-tanks').textContent = t.tanks;\n  document.getElementById('p-berths').textContent = t.berths;\n  document.getElementById('p-occ').textContent = t.occ;",
    "  document.getElementById('p-tanks').textContent = t.tanks != null && t.tanks !== '' ? t.tanks : '—';\n  document.getElementById('p-berths').textContent = t.berths != null && t.berths !== '' ? t.berths : '—';\n  document.getElementById('p-occ').textContent = t.occ || '—';")
rep('${(t.cap/1000).toFixed(1)} million bbl · ${t.tanks} tanks <span','${(t.cap/1000).toFixed(1)} million bbl${t.tanks ? \' · \' + t.tanks + \' tanks\' : \'\'} <span')
rep("      <td>${t.tanks}</td>\n      <td>${t.berths}</td>","      <td>${t.tanks ?? '—'}</td>\n      <td>${t.berths ?? '—'}</td>")
rep("  const cap = parseInt(document.getElementById('nt-cap').value) || 1000;","  const cap = parseInt(document.getElementById('nt-cap').value) || 0;")
rep("  const tanksN = parseInt(document.getElementById('nt-tanks').value) || 20;","  const tanksN = parseInt(document.getElementById('nt-tanks').value) || null;")
rep("  const berths = parseInt(document.getElementById('nt-berths').value) || 3;","  const berths = parseInt(document.getElementById('nt-berths').value) || null;")
rep("  const occ = document.getElementById('nt-occ').value || '75%';","  const occ = document.getElementById('nt-occ').value || '';")
rep("          tanks: +d.tanks || 0, berths: +d.berths || 0,\n          occ: d.occ || d.occupancy || '—',","          tanks: d.tanks != null ? +d.tanks : null, berths: d.berths != null ? +d.berths : null,\n          occ: d.occ || d.occupancy || '',")
open(p,'w',encoding='utf-8',newline='').write(h); print('unknown tank, berth and occupancy figures shown as a dash')
