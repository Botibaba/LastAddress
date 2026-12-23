"""Generate explicitly fictional parcels, candidates and fallback water features."""
import json,math,pathlib
from shapely.geometry import Polygon, box, mapping, shape
from shapely.ops import unary_union
root=pathlib.Path(__file__).resolve().parents[1]; out=root/'public/data'; out.mkdir(exist_ok=True)
def write(name,data): (out/name).write_text(json.dumps(data,separators=(',',':')))
def fc(geoms): return {'type':'FeatureCollection','features':geoms}
def feat(g,p): return {'type':'Feature','geometry':mapping(g),'properties':p}
# Abstract water patterns, NOT an environmental measurement.
def river(shift):
 ys=[24.40+i*.002 for i in range(51)]; left=[89.721+.005*math.sin((y-24.4)*65)+shift for y in ys]
 return Polygon([(x,y) for x,y in zip(left,ys)]+[(x+.016,y) for x,y in reversed(list(zip(left,ys)))])
folder=out/'fallback'; folder.mkdir(exist_ok=True); base=river(0); manifest={'source':'Fictional water geometry fallback - not satellite data','bbox':[89.68,24.40,89.80,24.50],'resolutionM':None,'ndwiThreshold':None,'baselineYear':2019,'notice':'Synthetic demonstration shapes. Do not infer real changes.','years':[]}
for y,s in [(2019,0),(2022,-.002),(2024,-.004)]:
 water=river(s); loss=water.difference(base); gain=base.difference(water)
 for typ,g in [('water',water),('loss',loss),('gain',gain),('unknown',Polygon())]:
  (folder/f'{typ}-{y}.geojson').write_text(json.dumps(fc([] if g.is_empty else [feat(g,{'kind':typ,'year':y})]),separators=(',',':')))
 manifest['years'].append({'year':y,'scenes':[],'coverage':1,'comparableCoverage':1,'waterKm2':None,'lossKm2':None,'gainKm2':None})
(folder/'manifest.json').write_text(json.dumps(manifest,indent=2))
# Demo parcels are generated on a grid and can optionally be relocated near real change for teaching.
real=out/'satellite/loss-2024.geojson'
centers=[]
if real.exists():
 features=json.loads(real.read_text())['features']; g=unary_union([shape(f['geometry']) for f in features])
 # select discrete representative points of biggest polygons for overlap demonstration
 polys=sorted(list(g.geoms) if hasattr(g,'geoms') else [g],key=lambda p:p.area,reverse=True)
 for poly in polys[:4]:
  p=poly.representative_point()
  for dx,dy in [(0,0),(.00048,.00035),(-.00048,-.00035)]: centers.append((p.x+dx,p.y+dy))
# Additional locations are fictional, not verified titles.
while len(centers)<12:
 i=len(centers); y=24.43+(i//4)*.008; x=89.718+(i%4)*.00072+.005*math.sin((y-24.4)*65); centers.append((x,y))
parcels=[]
for i,(x,y) in enumerate(centers[:12]):
 g=box(x-.00019,y-.00016,x+.00019,y+.00016)
 parcels.append(feat(g,{'id':f'LA-{i+1:03d}','dag':f'DEMO-{501+i}','mouza':'Pilot block '+('A' if i<6 else 'B'),'recordRef':f'FICTIONAL-{700+i}','tenure':'Demo record only','owners':[{'alias':f'Demo owner {i+1:02d}','share':100}] if i%4 else [{'alias':f'Demo owner {i+1:02d}A','share':60},{'alias':f'Demo owner {i+1:02d}B','share':40}],'provenance':'Synthetic parcel and fictional owner association; not a surveyed or legal land record.'}))
write('parcels.geojson',fc(parcels))
sites=[]
for i,(x,y,a,b,c) in enumerate([(89.695,24.447,1.4,2.8,.4),(89.705,24.476,.6,3.2,1.0),(89.692,24.416,2.0,1.3,.75)]):
 sites.append({'type':'Feature','geometry':{'type':'Point','coordinates':[x,y]},'properties':{'id':f'SITE-{i+1}','name':f'Illustrative site {chr(65+i)}','schoolKm':a,'clinicKm':b,'roadKm':c,'provenance':'Fictional candidate and sample distances; not a safe-site recommendation.'}})
write('candidates.geojson',fc(sites))
