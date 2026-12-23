import {NextRequest,NextResponse} from 'next/server';
import {getBootstrap,getYear} from '@/src/repository';
export const runtime='nodejs';export const dynamic='force-dynamic';
export async function GET(req:NextRequest,{params}:{params:Promise<{path:string[]}>}){
try{const endpoint=(await params).path.join('/');if(endpoint==='bootstrap')return NextResponse.json(await getBootstrap(),{headers:{'Cache-Control':'no-store'}});
if(endpoint==='year'){const raw=req.nextUrl.searchParams.get('year');if(!raw||!/^\d{4}$/.test(raw))return NextResponse.json({error:'Provide a valid observation year.'},{status:400});const result=await getYear(Number(raw));return result?NextResponse.json(result,{headers:{'Cache-Control':'no-store'}}):NextResponse.json({error:'Observation not found.'},{status:404})}
if(endpoint==='health')return NextResponse.json({ok:true,project:'Last Address'});
return NextResponse.json({error:'Not found'},{status:404})
}catch(e){console.error('Last Address data request failed:',e instanceof Error?e.message:'Unknown error');return NextResponse.json({error:'Unable to load dataset. Check the configured data source.'},{status:500})}
}
