import {describe,it,expect} from 'vitest';
import {polygon,featureCollection,area} from '@turf/turf';
import {analyzeParcel,makeDraft,rankSites} from '../src/analysis';
import type {Parcel,Candidate,AreaCollection} from '../src/types';
const p=polygon([[[89.7,24.43],[89.702,24.43],[89.702,24.432],[89.7,24.432],[89.7,24.43]]],{id:'LA-001',dag:'DEMO-501',mouza:'Demo',recordRef:'Fictional',tenure:'Demo',owners:[{alias:'Demo owner 01',share:100}],provenance:'Synthetic'}) as Parcel;
const cut=polygon([[[89.701,24.43],[89.703,24.43],[89.703,24.432],[89.701,24.432],[89.701,24.43]]]);
const empty:AreaCollection=featureCollection([]);
describe('Spatial screening',()=>{
it('measures half parcel overlap',()=>{const a=analyzeParcel(p,featureCollection([cut]),empty);expect(a.lossPercent).toBeCloseTo(50,2);expect(a.lossM2).toBeCloseTo(area(p)/2,1);expect(a.classification).toBe('Potential overlap')});
it('reports no detected overlap only with adequate coverage',()=>{expect(analyzeParcel(p,empty,empty).classification).toBe('No mapped change')});
it('unknown coverage prevents false reassurance',()=>{expect(analyzeParcel(p,empty,featureCollection([cut])).classification).toBe('Insufficient coverage')});
it('draws closed valid draft and computes area',()=>{const f=makeDraft([[89.7,24.43],[89.702,24.43],[89.702,24.432]]);expect(f.geometry.coordinates[0]).toHaveLength(4);expect(area(f)).toBeGreaterThan(100)});
it('rejects self intersecting and out-of-bounds geometry',()=>{expect(()=>makeDraft([[89.7,24.43],[89.702,24.432],[89.7,24.432],[89.702,24.43]])).toThrow();expect(()=>makeDraft([[0,0],[1,1],[2,2]])).toThrow()});
it('rejects a sketch with fewer than three distinct points',()=>{expect(()=>makeDraft([[89.7,24.43],[89.7,24.43],[89.7,24.432]])).toThrow()});
it('ranks individual candidate service distances based on weights',()=>{const c=(id:string,s:number,h:number):Candidate=>({type:'Feature',geometry:{type:'Point',coordinates:[89.7,24.4]},properties:{id,name:id,schoolKm:s,clinicKm:h,roadKm:1,provenance:'Fictional'}});const options=[c('A',1,4),c('B',4,1)];expect(rankSites(options,{school:100,clinic:0,road:0})[0].id).toBe('A');expect(rankSites(options,{school:0,clinic:100,road:0})[0].id).toBe('B');expect(rankSites(options,{school:0,clinic:0,road:0})).toEqual([])});
});
