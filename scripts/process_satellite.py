"""Reproduce the public Sentinel-2 observation layers. Run from repository root.
Dependencies: pip install rasterio shapely numpy tifffile imagecodecs.
This is screening-level water classification, not surveyed boundaries.
"""
import json, pathlib, os, urllib.parse, urllib.request, datetime, concurrent.futures, io
import numpy as np
import tifffile
from affine import Affine
import rasterio as rio
from rasterio.warp import transform_bounds, transform_geom, reproject, Resampling
from rasterio.transform import from_origin
from rasterio.features import shapes
from rasterio.vrt import WarpedVRT
from shapely.geometry import shape, mapping
from shapely.ops import unary_union

ROOT=pathlib.Path(__file__).resolve().parents[1]
OUT=ROOT/'public/data/satellite'; OUT.mkdir(parents=True,exist_ok=True)
BBOX=(89.68,24.40,89.80,24.50)
CRS='EPSG:32645'
RES=20
left,bottom,right,top=transform_bounds('EPSG:4326',CRS,*BBOX)
left=int(left//RES)*RES; top=(int(top//RES)+1)*RES
WIDTH=int(np.ceil((right-left)/RES)); HEIGHT=int(np.ceil((top-bottom)/RES))
TRANSFORM=from_origin(left,top,RES,RES)
YEARS=[2019,2022,2024]
def query(year):
    params=urllib.parse.urlencode({'collections':'sentinel-2-l2a','bbox':','.join(map(str,BBOX)),'datetime':f'{year}-02-01T00:00:00Z/{year}-02-28T23:59:59Z','limit':50},safe=',:/')
    with urllib.request.urlopen('https://earth-search.aws.element84.com/v1/search?'+params,timeout=45) as r: items=json.load(r)['features']
    candidates=[f for f in items if f['bbox'][0]<=BBOX[0] and f['bbox'][1]<=BBOX[1] and f['bbox'][2]>=BBOX[2] and f['bbox'][3]>=BBOX[3] and all(k in f['assets'] for k in ['green','nir','scl'])]
    if not candidates: raise RuntimeError('No full bbox scene '+str(year))
    return sorted(candidates,key=lambda f:f['properties'].get('eo:cloud_cover',100))[:2]

class RangeFile(io.RawIOBase):
    """Seekable HTTPS client for COGs using verified TLS and byte-range requests."""
    def __init__(self,url):
        super().__init__()
        self.url=url; self.pos=0; self.cache={}; self.block=1024*1024
        req=urllib.request.Request(url,headers={'Range':'bytes=0-0'})
        with urllib.request.urlopen(req,timeout=35) as r:
            if r.status!=206: raise RuntimeError('COG server does not support ranges')
            self.size=int(r.headers['Content-Range'].split('/')[-1])
    def readable(self): return True
    def seekable(self): return True
    def tell(self): return self.pos
    def seek(self,offset,whence=0):
        self.pos=offset if whence==0 else self.pos+offset if whence==1 else self.size+offset
        if self.pos<0: raise OSError('Negative seek')
        return self.pos
    def read(self,size=-1):
        end=self.size if size<0 else min(self.size,self.pos+size)
        parts=[]
        while self.pos<end:
            block=self.pos//self.block; start=block*self.block; stop=min(self.size,start+self.block)-1
            if block not in self.cache:
                req=urllib.request.Request(self.url,headers={'Range':f'bytes={start}-{stop}'})
                with urllib.request.urlopen(req,timeout=40) as r:
                    if r.status!=206: raise RuntimeError('Range not honored')
                    self.cache[block]=r.read()
            chunk=self.cache[block]; offset=self.pos-start; n=min(end-self.pos,len(chunk)-offset)
            if n<=0: raise OSError('Unexpected short COG response')
            parts.append(chunk[offset:offset+n]); self.pos+=n
        return b''.join(parts)
    def readinto(self,buffer):
        data=self.read(len(buffer)); buffer[:len(data)]=data; return len(data)

def read(f,key):
    a=f['assets'][key]; rf=RangeFile(a['href']); rf.name=key+'.tif'
    with tifffile.TiffFile(rf) as tf:
        page=tf.pages[0]
        native=Affine(*a['proj:transform'][:6]); inv=~native
        x0,y0=inv*(TRANSFORM.c,TRANSFORM.f)
        x1,y1=inv*(TRANSFORM.c+WIDTH*RES,TRANSFORM.f-HEIGHT*RES)
        x0=max(0,int(np.floor(x0)));y0=max(0,int(np.floor(y0)))
        x1=min(page.imagewidth,int(np.ceil(x1)));y1=min(page.imagelength,int(np.ceil(y1)))
        if x1<=x0 or y1<=y0: raise RuntimeError('Scene does not cover the analysis grid')
        tw,th=page.tilewidth,page.tilelength; tiles_w=int(np.ceil(page.imagewidth/tw))
        result=np.zeros((y1-y0,x1-x0),dtype=page.dtype)
        jobs=[]
        for ty in range(y0//th,(y1-1)//th+1):
            for tx in range(x0//tw,(x1-1)//tw+1): jobs.append((tx,ty))
        def fetch_tile(pos):
            tx,ty=pos; i=ty*tiles_w+tx; start=page.dataoffsets[i]; length=page.databytecounts[i]
            if not length: return tx,ty,np.zeros((th,tw),dtype=page.dtype)
            with urllib.request.urlopen(urllib.request.Request(a['href'],headers={'Range':f'bytes={start}-{start+length-1}'}),timeout=50) as r:
                if r.status!=206: raise RuntimeError('Tile range not honored')
                raw=r.read()
            tile=page.decode(raw,i)[0]
            return tx,ty,tile.reshape(th,tw)
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
            for tx,ty,tile in ex.map(fetch_tile,jobs):
                sx=max(x0,tx*tw);exi=min(x1,(tx+1)*tw);sy=max(y0,ty*th);eyi=min(y1,(ty+1)*th)
                result[sy-y0:eyi-y0,sx-x0:exi-x0]=tile[sy-ty*th:eyi-ty*th,sx-tx*tw:exi-tx*tw]
    arr=np.zeros((HEIGHT,WIDTH),dtype=result.dtype)
    reproject(result,arr,src_transform=native*Affine.translation(x0,y0),src_crs=CRS,dst_transform=TRANSFORM,dst_crs=CRS,resampling=Resampling.nearest)
    if key=='scl': return arr
    band=a.get('raster:bands',[{}])[0]
    offset=0 if f['properties'].get('earthsearch:boa_offset_applied') is True else band.get('offset',0)
    return arr.astype('float32')*band.get('scale',0.0001)+offset
def classify(f):
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex: g,n,scl=list(ex.map(lambda k:read(f,k),['green','nir','scl']))
    valid=np.isin(scl,[4,5,6])&np.isfinite(g)&np.isfinite(n)&((g+n)>0.001)
    ndwi=np.divide(g-n,g+n,out=np.zeros_like(g),where=(g+n)!=0)
    sclwater=(scl==6)&valid
    water=(ndwi>0.12)&valid
    print('DIAGNOSTIC',f['id'],'SCL water',float(sclwater.mean()),'NDWI water median',float(np.median(ndwi[sclwater])) if sclwater.any() else None,'bands ranges',np.percentile(g[valid],[1,50,99]).tolist(),np.percentile(n[valid],[1,50,99]).tolist(),flush=True)
    print(f['id'], 'valid',float(valid.mean()),'water',float(water.mean()),flush=True)
    return water,valid
def process_year(year):
    fs=query(year); records=[]
    def work(f):
        try:
            w,v=classify(f); return (f,w,v)
        except Exception as e: print('Scene error',f['id'],str(e),flush=True); return None
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex: records=[r for r in ex.map(work,fs) if r is not None]
    if not records: raise RuntimeError('No processed scene '+str(year))
    valid_count=np.sum([r[2] for r in records],axis=0)
    water_count=np.sum([r[1] for r in records],axis=0)
    # Strict agreement when multiple clear observations are available; mask disagreed pixels.
    valid=(valid_count>0)&((water_count==0)|(water_count==valid_count))
    water=(water_count>0)&valid
    meta={'year':year,'scenes':[{'id':f['id'],'datetime':f['properties']['datetime'],'cloudCover':f['properties'].get('eo:cloud_cover'),'boaOffsetAlreadyApplied':f['properties'].get('earthsearch:boa_offset_applied'),'assets':{k:f['assets'][k]['href'] for k in ['green','nir','scl']}} for f,_,_ in records],'coverage':float(valid.mean()),'waterKm2':round(float(water.sum()*RES*RES/1e6),4)}
    return year,water,valid,meta
def feature(mask,kind,year):
    geoms=[shape(g) for g,value in shapes(mask.astype('uint8'),mask=mask,transform=TRANSFORM) if value==1]
    if not geoms: return {'type':'FeatureCollection','features':[]}
    merged=unary_union(geoms).simplify(7,preserve_topology=True)
    geom=transform_geom(CRS,'EPSG:4326',mapping(merged),precision=6)
    return {'type':'FeatureCollection','features':[{'type':'Feature','properties':{'kind':kind,'year':year,'areaKm2':round(float(mask.sum()*RES*RES/1e6),4)},'geometry':geom}]}
def main():
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex: results=list(ex.map(process_year,YEARS))
    results.sort(); baseline=results[0]; manifest={'source':'Copernicus Sentinel-2 L2A via Element 84 Earth Search v1','bbox':list(BBOX),'resolutionM':RES,'ndwiThreshold':0.12,'baselineYear':baseline[0],'years':[],'notice':'Two candidate dry-season observations per year; require agreement among available clear pixels, retaining single-observation pixels when the other is masked. Potential water-cover changes, not independently confirmed erosion or cadastral evidence.'}
    for y,w,v,meta in results:
        common=v&baseline[2]; lost=common&~baseline[1]&w; gained=common&baseline[1]&~w
        for name,mask in [('water',w),('loss',lost),('gain',gained),('unknown',~common)]:
            (OUT/f'{name}-{y}.geojson').write_text(json.dumps(feature(mask,name,y),separators=(',',':')))
        meta.update({'lossKm2':round(float(lost.sum()*RES*RES/1e6),4),'gainKm2':round(float(gained.sum()*RES*RES/1e6),4),'comparableCoverage':float(common.mean())})
        manifest['years'].append(meta)
    (OUT/'manifest.json').write_text(json.dumps(manifest,indent=2))
    print('COMPLETE',[(x['year'],x['lossKm2'],x['coverage']) for x in manifest['years']],flush=True)
if __name__=='__main__': main()
