"""T3 design, step 2: navigation and labels. No emoji in the navigation, sentence-case 14px Inter
items with a navy underline for the active one, small labels in sentence case without letter-spacing
(at least 11px), a visible keyboard focus ring, and the wordmark in Inter. Run after apply_t3_step1.py."""
import re
p='index.html'; h=open(p,encoding='utf-8',newline='').read()
def rep(old,new,count=1):
    global h
    assert h.count(old)==count,('anchor',old[:70],h.count(old)); h=h.replace(old,new)
assert "--accent: #174A73;" in h, 'run apply_t3_step1.py first'
# 1. navigation labels (header and phone drawer)
TOP=[('🌐 Globe','Globe'),('🗺 Map','Map'),('🛤 Pipelines','Pipelines'),('🗼 Rigs','Rigs'),('🧭 Master Map','Master map'),('📋 Listings','Listings'),
     ('📊 Benchmark','Benchmark'),('🏭 Refining','Refining'),('🚢 Tracking','Ship tracking'),('🛢 Oil Flows','Oil flows'),('💹 Prices','Prices'),('🏢 Companies','Companies')]
DRW=[('🗺 Map View','Map'),('🛤 Pipeline Tracker','Pipelines'),('🗼 Rig Tracker','Rigs'),('🏭 Refinery Throughput','Refining'),('🚢 Ship Tracking','Ship tracking'),('💹 Commodity Prices','Prices')]
for a,b in DRW: rep('">'+a+'</button>','">'+b+'</button>')
for a,b in TOP:
    n=h.count('">'+a+'</button>'); assert n in (1,2),(a,n); h=h.replace('">'+a+'</button>','">'+b+'</button>')
# 2. navigation style
rep("""  font-family: var(--font-mono);
  font-size: 11px;
  padding: 6px 12px;
  border-radius: 6px;
  cursor: pointer;
  letter-spacing: 0.5px;
  text-transform: uppercase;
  transition: all 0.2s;
}
.nav-btn:hover { background: var(--surface2); color: var(--text); }
.nav-btn.active { background: var(--accent); color: var(--bg); }""","""  font-family: var(--font-display);
  font-size: 14px;
  font-weight: 500;
  padding: 8px 9px;
  border-radius: 8px;
  cursor: pointer;
  white-space: nowrap;
  box-shadow: inset 0 -2px 0 transparent;
  transition: color .2s cubic-bezier(0.165, 0.84, 0.44, 1), box-shadow .2s cubic-bezier(0.165, 0.84, 0.44, 1), background .2s;
}
.nav-btn:hover { background: var(--primary-soft); color: var(--text); }
header > nav .nav-btn { border-radius: 0; }
header > nav .nav-btn.active { color: var(--accent); font-weight: 600; box-shadow: inset 0 -2px 0 var(--accent); background: none; }
.drawer-nav .nav-btn.active { background: var(--primary-soft); color: var(--accent); font-weight: 600; box-shadow: inset 2px 0 0 var(--accent); }
:focus-visible { outline: 2px solid #174A73; outline-offset: 2px; }
@media (max-width: 1560px) { .header-right .stat-pill { display: none; } }
@media (max-width: 1360px) { header > nav .nav-btn { font-size: 13px; padding: 8px 6px; } .live-badge { display: none !important; } }""")
rep("""  font-family: var(--font-display);
  font-weight: 800;
  font-size: 18px;
  letter-spacing: -0.5px;""","""  font-family: var(--font-display);
  font-weight: 700;
  font-size: 18px;
  letter-spacing: -0.01em;
  white-space: nowrap;""")
# 3. small labels: sentence case, no tracking, at least 11px
out=[]
for line in h.split('\n'):
    if re.search(r'text-transform: *uppercase',line):
        line=re.sub(r'text-transform: *uppercase','text-transform: none',line)
        line=re.sub(r'letter-spacing: *[0-9.]+(px|em)','letter-spacing: 0',line)
        line=re.sub(r'font-size: *(8|8\.5|9|9\.5|10|10\.5)px','font-size: 11px',line)
    out.append(line)
h='\n'.join(out)
# multi-line rules: uppercase on its own line -> clear tracking and lift size in the same rule block
h=re.sub(r'(\{[^{}]*?)text-transform: none;([^{}]*\})',lambda m: re.sub(r'letter-spacing: *[0-9.]+(px|em)','letter-spacing: 0',re.sub(r'font-size: *(8|8\.5|9|9\.5|10|10\.5)px','font-size: 11px',m.group(0))),h)
open(p,'w',encoding='utf-8',newline='').write(h); print('T3 step 2 applied')
