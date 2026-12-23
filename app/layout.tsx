import type {Metadata} from 'next';
import 'maplibre-gl/dist/maplibre-gl.css';
import './globals.css';
export const metadata:Metadata={title:'Last Address | Climate displacement intelligence',description:'Geospatial research prototype for riverbank water-cover change and fictional parcel records.'};
export default function RootLayout({children}:{children:React.ReactNode}){return <html lang="en"><body>{children}</body></html>}
