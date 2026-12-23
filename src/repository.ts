import {readFile,access} from 'node:fs/promises';
import path from 'node:path';
import {Pool} from 'pg';
import type {Bootstrap,Manifest,AreaCollection,YearData,ParcelProps,CandidateProps} from './types';
import type {FeatureCollection,Polygon,Point} from 'geojson';
import {analyzeParcel} from './analysis';
const root=path.join(process.cwd(),'public','data');
async function json<T>(p:string):Promise<T>{return JSON.parse(await readFile(path.join(root,p),'utf8'))}
const globalDB=globalThis as typeof globalThis & {lastAddressPool?:Pool};
export async function getBootstrap():Promise<Bootstrap>{
 let directory='satellite';try{await access(path.join(root,directory,'manifest.json'))}catch{directory='fallback'}
 let parcels=await json<FeatureCollection<Polygon,ParcelProps>>('parcels.geojson');
 let registryMode:Bootstrap['registryMode']='bundled';
 if(process.env.DATABASE_URL){
 const pool=globalDB.lastAddressPool??=new Pool({connectionString:process.env.DATABASE_URL,max:4,connectionTimeoutMillis:8000});
 const r=await pool.query("SELECT p.id,p.dag,p.mouza,p.record_ref,p.tenure,p.provenance,ST_AsGeoJSON(p.boundary)::json AS geometry,COALESCE(json_agg(json_build_object('alias',o.alias,'share',o.share) ORDER BY o.alias) FILTER (WHERE o.alias IS NOT NULL),'[]') AS owners FROM demo_parcels p LEFT JOIN demo_owners o ON p.id=o.parcel_id GROUP BY p.id ORDER BY p.id");
 parcels={type:'FeatureCollection',features:r.rows.map(p=>({type:'Feature',geometry:p.geometry,properties:{id:p.id,dag:p.dag,mouza:p.mouza,recordRef:p.record_ref,tenure:p.tenure,owners:p.owners,provenance:p.provenance}}))};registryMode='postgresql'
 }
 return {manifest:await json<Manifest>(directory+'/manifest.json'),dataMode:directory==='satellite'?'satellite':'synthetic',parcels,candidates:await json<FeatureCollection<Point,CandidateProps>>('candidates.geojson'),registryMode}
}
export async function getYear(year:number):Promise<YearData|null>{
const b=await getBootstrap(),obs=b.manifest.years.find(y=>y.year===year);if(!obs)return null;const folder=b.dataMode==='satellite'?'satellite':'fallback';
const [water,loss,gain,unknown]=await Promise.all(['water','loss','gain','unknown'].map(k=>json<AreaCollection>(folder+'/'+k+'-'+year+'.geojson')));
return {observation:obs,water,loss,gain,unknown,analysis:b.parcels.features.map(p=>analyzeParcel(p,loss,unknown))}
}
