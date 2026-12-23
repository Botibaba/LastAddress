import {area,featureCollection,intersect,bbox,kinks,polygon,booleanValid} from '@turf/turf';
import type {Feature,Polygon,Position} from 'geojson';
import type {Parcel,AreaCollection,ParcelAnalysis,Candidate} from './types';
export function overlapM2(parcel:Parcel,layer:AreaCollection){
 let n=0;const p=bbox(parcel);
 for(const f of layer.features){
  const parts=f.geometry.type==='MultiPolygon'?f.geometry.coordinates:[f.geometry.coordinates];
  for(const coordinates of parts){
   const poly:Feature<Polygon>={type:'Feature',geometry:{type:'Polygon',coordinates},properties:{}};
   const q=bbox(poly);if(q[0]>p[2]||q[2]<p[0]||q[1]>p[3]||q[3]<p[1])continue;
   const intersection=intersect(featureCollection([parcel,poly]));if(intersection)n+=area(intersection);
  }
 }
 return Math.min(area(parcel),n)
}
export function analyzeParcel(parcel:Parcel,loss:AreaCollection,unknown:AreaCollection):ParcelAnalysis{
const a=area(parcel),l=overlapM2(parcel,loss),u=overlapM2(parcel,unknown);const lp=a?100*l/a:0,up=a?100*u/a:100;return {id:parcel.properties.id,areaM2:a,lossM2:l,lossPercent:lp,unknownM2:u,unknownPercent:up,classification:up>20?'Insufficient coverage':lp>0.01?'Potential overlap':'No mapped change'}
}
export function makeDraft(points:Position[]):Feature<Polygon>{if(points.length<3||new Set(points.map(p=>p.join(','))).size<3)throw Error('Mark at least three distinct vertices.');if(points.some(p=>p.length!==2||!p.every(Number.isFinite)||p[0]<89.67||p[0]>89.81||p[1]<24.39||p[1]>24.51))throw Error('Draw within the pilot region.');const ring=[...points,points[0]];const p=polygon([ring],{provenance:'User-drawn draft only. Not a surveyed cadastral boundary.'});if(kinks(p).features.length||!booleanValid(p)||area(p)<1)throw Error('Boundary is invalid or self-intersecting. Adjust the vertices.');return p}
export function rankSites(candidates:Candidate[],weights:{school:number;clinic:number;road:number}){const sum=weights.school+weights.clinic+weights.road;if(!sum||Object.values(weights).some(v=>v<0||!Number.isFinite(v)))return [];return candidates.map(c=>{const p=c.properties;const distance=(weights.school*p.schoolKm+weights.clinic*p.clinicKm+weights.road*p.roadKm)/sum;return {...p,coordinates:c.geometry.coordinates,weightedDistance:distance,score:100/(1+distance)}}).sort((a,b)=>a.weightedDistance-b.weightedDistance||a.id.localeCompare(b.id))}
