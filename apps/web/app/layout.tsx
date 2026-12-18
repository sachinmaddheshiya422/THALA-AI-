import './style.css';
import type { Viewport } from 'next';
export const viewport:Viewport={themeColor:'#070910'};
export const metadata={
 title:{default:'THALA AI — The Intelligence That Evolves.',template:'%s · THALA AI'},
 applicationName:'THALA',
 description:'THALA AI — The Intelligence That Evolves. A personal intelligence system designed around trust, clarity, and meaningful work.',
 keywords:['THALA','THALA AI','personal intelligence','AI companion'],
 icons:{icon:[{url:'/favicon.svg',type:'image/svg+xml'}],apple:[{url:'/apple-icon.svg',type:'image/svg+xml'}]},
};
export default function RootLayout({children}:{children:React.ReactNode}) { return <html lang="en"><body>{children}</body></html> }
