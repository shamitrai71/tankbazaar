"""T3 design, step 0: light page background (#F5F7FA) and white panels, with the text colours flipped
to the T3 navy-ink values so everything stays readable. Accent colours, fonts, navigation and the
maps/globe themselves are unchanged. Run from the repo root."""
p='index.html'; h=open(p,encoding='utf-8',newline='').read()
def rep(old,new,count=1):
    global h
    assert h.count(old)==count,('anchor',old[:70],h.count(old)); h=h.replace(old,new)
rep("""  --bg: #0a0f0d;
  --surface: #101814;
  --surface2: #18241e;
  --border: #24362c;""","""  --bg: #F5F7FA;
  --surface: #FFFFFF;
  --surface2: #EAF0F6;
  --border: #DFE5EC;""")
rep("""  --text: #eef4ef;
  --text-muted: #7d9388;
  --text-dim: #46594f;""","""  --text: #172B4D;
  --text-muted: #526173;
  --text-dim: #5F6B7A;""")
# floating panels over the maps and globe: white, not dark green
for a,n in (("rgba(16,24,20,0.72)",3),("rgba(16,24,20,0.82)",2),("rgba(16,24,20,0.94)",1)):
    rep(a,"rgba(255,255,255,0.94)",n)
rep("background:rgba(10,21,18,.92); border:1px solid var(--border); border-radius:10px; box-shadow:0 6px 24px rgba(0,0,0,.35);",
    "background:rgba(255,255,255,.96); border:1px solid var(--border); border-radius:10px; box-shadow:0 6px 24px rgba(23,43,77,.12);")
rep(".tbm-select option { background:#0e1d19; color:#e8f1ee; }",".tbm-select option { background:#FFFFFF; color:#172B4D; }")
rep(".tb-sta-key-p{background:#10161b;}",".tb-sta-key-p{background:#FFFFFF;}")
rep(".tb-sta-popup .mapboxgl-popup-content{background:#10161b;color:#e8efe9;border:1px solid #26332c;border-radius:8px;}",
    ".tb-sta-popup .mapboxgl-popup-content{background:#FFFFFF;color:#172B4D;border:1px solid #DFE5EC;border-radius:8px;}")
rep(".tb-sta-popup .mapboxgl-popup-tip{border-top-color:#10161b;border-bottom-color:#10161b;}",
    ".tb-sta-popup .mapboxgl-popup-tip{border-top-color:#FFFFFF;border-bottom-color:#FFFFFF;}")
rep("color:var(--text-dim); background:rgba(10,21,18,.75);","color:var(--text-dim); background:rgba(255,255,255,.92);")
rep("background:#07120d;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:20px;",
    "background:#F5F7FA;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:20px;")
rep('<div style="font-family:Inter,sans-serif;background:#0e1d19;color:#e8f1ee;padding:2px;">',
    '<div style="font-family:Inter,sans-serif;background:#FFFFFF;color:#172B4D;padding:2px;">',2)
# text and lines that were drawn in fixed light colours for the dark background
import re
h=re.sub(r"(?i)#24362c","#DFE5EC",h)          # old border colour: chart gridlines, dividers
h=re.sub(r"(?i)'#7d9388'","'#526173'",h)       # old muted text: chart axes and legends
h=h.replace("'#b9c7bf'","'#526173'")
h=h.replace(".tbm-pop { font-family:Inter,sans-serif; color:#e8f1ee; }",".tbm-pop { font-family:Inter,sans-serif; color:#172B4D; }")
h=h.replace(".tb-sta-popup .mapboxgl-popup-close-button{color:#e8efe9;}",".tb-sta-popup .mapboxgl-popup-close-button{color:#526173;}")
h=h.replace('<div style="font-family:var(--font-mono);min-width:170px;color:#e8f1ee;">','<div style="font-family:var(--font-mono);min-width:170px;color:#172B4D;">')
h=h.replace('color:#eef4ef;font-size:26px;letter-spacing:1.5px;">TANK','color:#172B4D;font-size:26px;letter-spacing:1.5px;">TANK')
h=h.replace(".pac-item-query { color: #eef4ef !important; }",".pac-item-query { color: #172B4D !important; }")
h=h.replace("color:#8fa8a0;","color:#5F6B7A;")
h=h.replace("borderColor: '#e6ede9'","borderColor: '#172B4D'").replace("r.cc === ofCountry ? '#e6ede9'","r.cc === ofCountry ? '#174A73'")
open(p,'w',encoding='utf-8',newline='').write(h); print('light background applied')
