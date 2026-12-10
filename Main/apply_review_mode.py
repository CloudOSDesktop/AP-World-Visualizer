import json,sys,os
# Usage: python apply_review_mode.py "World_Map_Globe_Timeline (20).html"
# Writes a new file next to it named World_Map_Globe_Timeline_reviewmode.html (original untouched).
inp=sys.argv[1] if len(sys.argv)>1 else 'World_Map_Globe_Timeline (20).html'
src=open(inp,encoding='utf-8').read()
assert 'evAllowed' not in src,'Review mode is already applied to this file.'
i=src.index('const EVT=');j=src.index('\n',i)
raw=src[i+len('const EVT='):j]
assert raw.endswith(';')
ev=json.loads(raw[:-1])
ser=lambda a:json.dumps(a,ensure_ascii=False,separators=(',',':'))
print('roundtrip identical:',ser(ev)==raw[:-1])
U={}
def s(u,*idx):
    for n in idx: U[n]=u
s(1,0,1,2,3,6,8,11,12,14,18,23,25,27,30,31)
s(2,4,5,7,9,10,13,15,16,17,19,20,21,22,24,26,28,29)
s(3,33,38,41,44,46,48,50,53,55,57,58,59,61,62,63,64)
s(4,32,34,35,36,37,39,40,42,43,45,47,49,51,52,54,56,60)
s(5,66,67,68,69,70,71,72,74,75,76,77,82,85,88)
s(6,65,73,78,79,80,81,83,84,86,87,89,90,91,92,93,94)
s(7,95,96,97,98,99,100,101,102,103,104,105)
s(8,106,107,108,109,110,111,112,113,114,115,116,117,118)
s(9,119,120,121,122)
assert sorted(U)==list(range(len(ev))),[n for n in range(len(ev)) if n not in U]
for n,e in enumerate(ev):
    assert len(e)==8; e.append(U[n])
out=src[:i]+'const EVT='+ser(ev)+';'+src[j:]
# comment
old="lon/lat/place only when the event happened at one identifiable place."
assert old in out
out=out.replace(old,"[8]=AP unit 1-9 (Review mode filter; draft tagging, check against your pacing). "+old,1)

# state + filter
old="const gear=document.getElementById('gear')"
assert out.count(old)==1
review_js="""// ---- Review mode: tick AP units in the settings panel to see ALL events for them; none ticked = the normal overview ----
const REVKEY=SKEY+'-review',UNITS=['The Global Tapestry (1200–1450)','Networks of Exchange (1200–1450)','Land-Based Empires (1450–1750)','Transoceanic Interconnections (1450–1750)','Revolutions (1750–1900)','Industrialization (1750–1900)','Global Conflict (1900–present)','Cold War & Decolonization','Globalization'];
let REV={units:[],ovr:false};try{const r=JSON.parse(localStorage.getItem(REVKEY)||'null');if(r&&Array.isArray(r.units))REV={units:r.units.filter(u=>u>=1&&u<=9),ovr:!!r.ovr}}catch(e){}
function saveRev(){try{localStorage.setItem(REVKEY,JSON.stringify(REV))}catch(e){}}
function evAllowed(e){if(!REV.units.length)return !e[7]||on.evtx;return REV.units.includes(e[8])||(REV.ovr&&!e[7])}
"""
out=out.replace(old,review_js+old,1)

old="let list=EVT.filter(e=>(!e[7]||on.evtx)&&(y-p>60?e[0]===y:(e[0]>p&&e[0]<=y)));"
assert out.count(old)==1
out=out.replace(old,"let list=EVT.filter(e=>evAllowed(e)&&(y-p>60?e[0]===y:(e[0]>p&&e[0]<=y)));",1)
old="list.sort((a,b)=>b[3]-a[3]||a[0]-b[0]).slice(0,3).forEach(evShow);"
assert out.count(old)==1
out=out.replace(old,"list.sort((a,b)=>b[3]-a[3]||a[0]-b[0]).slice(0,REV.units.length?5:3).forEach(evShow);",1)
old="while(evActive.length>4)evRemove(evActive[0]);"
assert out.count(old)==1
out=out.replace(old,"while(evActive.length>(REV.units.length?5:4))evRemove(evActive[0]);",1)

# panel UI: after the History group
old="""    cb.onchange=()=>{on[it.k]=cb.checked;sync();redraw()};boxes[it.k]=cb;lb.append(cb,it.n);pan.appendChild(lb);
  }
}"""
assert out.count(old)==1
new="""    cb.onchange=()=>{on[it.k]=cb.checked;sync();redraw()};boxes[it.k]=cb;lb.append(cb,it.n);pan.appendChild(lb);
  }
  if(G.g==='History')buildReview();
}
function buildReview(){
  const h=document.createElement('div');h.className='grp';h.textContent='Review mode (events by unit)';pan.appendChild(h);
  const note=document.createElement('div');note.className='hint';note.style.cssText='font-size:12px;padding:2px 0 4px';note.textContent='Tick units to see every event for them. None ticked = normal overview.';pan.appendChild(note);
  const ovr=document.createElement('input');
  const refresh=()=>{ovr.disabled=!REV.units.length;ovr.parentNode.style.opacity=REV.units.length?1:.5};
  UNITS.forEach((nm,n)=>{const u=n+1,lb=document.createElement('label'),cb=document.createElement('input');lb.className='row';cb.type='checkbox';cb.checked=REV.units.includes(u);
    cb.onchange=()=>{REV.units=cb.checked?[...REV.units,u].sort((a,b)=>a-b):REV.units.filter(v=>v!==u);saveRev();refresh()};
    lb.append(cb,'Unit '+u+': '+nm);pan.appendChild(lb)});
  const lb=document.createElement('label');lb.className='row';ovr.type='checkbox';ovr.checked=REV.ovr;
  ovr.onchange=()=>{REV.ovr=ovr.checked;saveRev()};lb.append(ovr,'Include overview events');pan.appendChild(lb);refresh();
}"""
out=out.replace(old,new,1)
outp=os.path.join(os.path.dirname(os.path.abspath(inp)),'World_Map_Globe_Timeline_reviewmode.html')
open(outp,'w',encoding='utf-8').write(out)
print('Wrote',outp)
print(len(src),len(out))
