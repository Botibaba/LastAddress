'use client';
import {useEffect,useRef,useState} from 'react';
import type {Map as GLMap,GeoJSONSource,StyleSpecification} from 'maplibre-gl';
import type {FeatureCollection,Position,Polygon,Feature} from 'geojson';
import type {Bootstrap,YearData} from './types';
import {LocateFixed,Map as MapIcon} from 'lucide-react';
export type LayerFlags={water:boolean;loss:boolean;gain:boolean;unknown:boolean;parcels:boolean;candidates:boolean};
const empty:FeatureCollection={type:'FeatureCollection',features:[]};
const baseStyle:StyleSpecification={version:8,sources:{osm:{type:'raster',tiles:['https://tile.openstreetmap.org/{z}/{x}/{y}.png'],tileSize:256,attribution:'© OpenStreetMap contributors'}},layers:[{id:'ground',type:'background',paint:{'background-color':'#e8eddf'}},{id:'osm-basemap',type:'raster',source:'osm',paint:{'raster-opacity':.85}}]};
const styles:{id:string;fill:string;opacity:number;line:string}[]=[{id:'unknown',fill:'#858b94',opacity:.22,line:'#717782'},{id:'water',fill:'#398ac4',opacity:.58,line:'#2876a8'},{id:'gain',fill:'#4f9b67',opacity:.65,line:'#347849'},{id:'loss',fill:'#dd6551',opacity:.73,line:'#ba443a'},{id:'parcels',fill:'#e6ae48',opacity:.18,line:'#ab650b'}];
interface Props{boot:Bootstrap;year:YearData|null;flags:LayerFlags;selected:string|null;onSelect:(id:string)=>void;draw:boolean;points:Position[];onPoint:(p:Position)=>void;draft:Feature<Polygon>|null;focus:number;candidateMode:boolean;onCandidate:(id:string)=>void}
export default function MapView(props:Props){
const container=useRef<HTMLDivElement>(null),map=useRef<GLMap|null>(null),current=useRef(props),[ready,setReady]=useState(false),[fallback,setFallback]=useState(false),[mapError,setMapError]=useState('');current.current=props;const focused=useRef(-1);
function setSource(m:GLMap,id:string,data:FeatureCollection){const s=m.getSource(id) as GeoJSONSource|undefined;if(s)s.setData(data)}
function sync(m:GLMap,p:Props){
for(const s of styles){if(!m.getSource(s.id))m.addSource(s.id,{type:'geojson',data:empty});if(!m.getLayer(s.id+'-fill'))m.addLayer({id:s.id+'-fill',type:'fill',source:s.id,paint:{'fill-color':s.fill,'fill-opacity':s.opacity}});if(!m.getLayer(s.id+'-line'))m.addLayer({id:s.id+'-line',type:'line',source:s.id,paint:{'line-color':s.line,'line-width':s.id==='parcels'?2:0.7,'line-opacity':.85}})}
if(!m.getLayer('selected'))m.addLayer({id:'selected',type:'line',source:'parcels',filter:['==',['get','id'],''],paint:{'line-color':'#ffcf63','line-width':5}});
if(!m.getSource('candidates'))m.addSource('candidates',{type:'geojson',data:empty});if(!m.getLayer('candidate-point'))m.addLayer({id:'candidate-point',type:'circle',source:'candidates',paint:{'circle-color':'#f9f8ee','circle-radius':9,'circle-stroke-color':'#086e65','circle-stroke-width':3}});
if(!m.getSource('draft'))m.addSource('draft',{type:'geojson',data:empty});if(!m.getLayer('draft-fill'))m.addLayer({id:'draft-fill',type:'fill',source:'draft',filter:['==',['geometry-type'],'Polygon'],paint:{'fill-color':'#40c7ad','fill-opacity':.4}});if(!m.getLayer('draft-line'))m.addLayer({id:'draft-line',type:'line',source:'draft',paint:{'line-color':'#086e65','line-width':3,'line-dasharray':[2,1]}});if(!m.getLayer('draft-point'))m.addLayer({id:'draft-point',type:'circle',source:'draft',filter:['==',['geometry-type'],'Point'],paint:{'circle-color':'#fff','circle-stroke-color':'#0b8a79','circle-stroke-width':3,'circle-radius':5}});
setSource(m,'parcels',p.boot.parcels);setSource(m,'candidates',p.boot.candidates);
for(const k of ['water','loss','gain','unknown'] as const)setSource(m,k,p.year?.[k]||empty);
for(const s of styles){const visibility=p.flags[s.id as keyof LayerFlags]?'visible':'none';m.setLayoutProperty(s.id+'-fill','visibility',visibility);m.setLayoutProperty(s.id+'-line','visibility',visibility)}
m.setFilter('selected',['==',['get','id'],p.selected||'']);m.setLayoutProperty('selected','visibility',p.flags.parcels?'visible':'none');m.setLayoutProperty('candidate-point','visibility',p.flags.candidates?'visible':'none');
const fs:FeatureCollection={type:'FeatureCollection',features:p.points.map(point=>({type:'Feature',geometry:{type:'Point',coordinates:point},properties:{}}))};if(p.points.length>1)fs.features.push({type:'Feature',geometry:{type:'LineString',coordinates:p.points},properties:{}});if(p.draft)fs.features.push(p.draft);setSource(m,'draft',fs);
m.getCanvas().style.cursor=p.draw?'crosshair':'';
if(p.selected&&focused.current!==p.focus){const parcel=p.boot.parcels.features.find(f=>f.properties.id===p.selected);if(parcel){const ring=parcel.geometry.coordinates[0];const xs=ring.map(a=>a[0]),ys=ring.map(a=>a[1]);m.fitBounds([[Math.min(...xs),Math.min(...ys)],[Math.max(...xs),Math.max(...ys)]],{padding:100,maxZoom:16,duration:450});focused.current=p.focus}}
}
useEffect(()=>{let canceled=false;let timer:ReturnType<typeof setTimeout>|undefined;let m:GLMap|undefined;
import('maplibre-gl').then(lib=>{if(canceled||!container.current)return;const b=current.current.boot.manifest.bbox;
try{m=new lib.Map({container:container.current,style:baseStyle,center:[(b[0]+b[2])/2,(b[1]+b[3])/2],zoom:12,attributionControl:false});map.current=m;m.addControl(new lib.AttributionControl({compact:true,customAttribution:'<a href="https://www.openstreetmap.org/copyright" target="_blank">© OpenStreetMap contributors</a>'}),'bottom-right');m.addControl(new lib.NavigationControl({showCompass:true}),'top-right');const load=()=>{if(canceled||!m)return;try{sync(m,current.current);setReady(true);m.fitBounds([[b[0],b[1]],[b[2],b[3]]],{padding:36,duration:0});if(timer)clearTimeout(timer)}catch(e){setMapError((e as Error).message)}};m.on('style.load',load);
m.on('click',e=>{const p=current.current;if(p.draw){p.onPoint([e.lngLat.lng,e.lngLat.lat]);return}if(!m)return;const layers=['parcels-fill','candidate-point'].filter(l=>m!.getLayer(l));if(!layers.length)return;const hits=m.queryRenderedFeatures(e.point,{layers});const hit=hits.find(h=>h.layer.id==='parcels-fill'&&p.flags.parcels)||hits.find(h=>h.layer.id==='candidate-point'&&p.flags.candidates);if(hit?.properties?.id){if(hit.layer.id==='candidate-point')p.onCandidate(hit.properties.id);else p.onSelect(hit.properties.id)}});
timer=setTimeout(()=>{if(m&&!m.getSource('parcels'))load()},3500);
m.on('error',()=>{if(m?.getLayer('osm-basemap')){setFallback(true);m.setLayoutProperty('osm-basemap','visibility','none')}});
}catch(e){setMapError('Map renderer unavailable: '+(e as Error).message)}
}).catch(()=>setMapError('Unable to load map renderer.'));
return()=>{canceled=true;if(timer)clearTimeout(timer);m?.remove();map.current=null}
},[]);
useEffect(()=>{if(ready&&map.current?.getSource('parcels'))sync(map.current,props)},[props,ready]);
useEffect(()=>{const el=container.current;if(!el)return;const ro=new ResizeObserver(()=>map.current?.resize());ro.observe(el);return()=>ro.disconnect()},[]);
return <div className="map-container"><div className="map-canvas" ref={container}/>{!ready&&!mapError&&<div className="map-loading"><MapIcon size={22}/><span>Loading geographic map…</span></div>}{mapError&&<div className="map-loading error">{mapError}. Use the parcel list and export tools.</div>}<div className="map-corner"><button className="map-location" aria-label="Reset study area view" title="Reset study area" onClick={()=>{const b=props.boot.manifest.bbox;map.current?.fitBounds([[b[0],b[1]],[b[2],b[3]]],{padding:36,duration:400})}}><LocateFixed size={18}/></button></div>{fallback&&<span className="basemap-warning">External basemap unavailable · GeoJSON layers only</span>}</div>
}
