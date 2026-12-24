// Pembantu asas: warna, easing, teks, garis kuning, pemasa. Semua lukisan ialah fungsi masa (deterministik).
const C={navy:'#102B65',blue:'#23489C',yellow:'#FFDA19',cream:'#FAF8F1',orange:'#F47B20',red:'#C8202B',ink:'#14203F',
 skin:'#C98A5E',skinD:'#A96F48',skinL:'#DDA377',hair:'#1C1612',shirt:'#3F7D6E',shirtD:'#2F6255',pant:'#3B4252',pantD:'#2C313D'};
const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
const lerp=(a,b,p)=>a+(b-a)*p;
const prog=(t,a,d)=>cl((t-a)/d);
const io=p=>p<.5?4*p*p*p:1-Math.pow(-2*p+2,3)/2;
const out=p=>1-Math.pow(1-p,3);
const back=p=>{const c=1.7;return 1+(c+1)*Math.pow(p-1,3)+c*Math.pow(p-1,2)};
const ease=(t,a,d)=>io(prog(t,a,d));
function kf(t,k){ if(t<=k[0][0])return k[0][1]; for(let i=1;i<k.length;i++){if(t<=k[i][0]){const p=io((t-k[i-1][0])/(k[i][0]-k[i-1][0]));return lerp(k[i-1][1],k[i][1],p)}} return k[k.length-1][1]; }
// masa mula perkataan ke-n yang sepadan dalam satu baris VO
function W(id,word,n=0){const l=CUES.lines[id];const f=l.words.filter(w=>w[0].toLowerCase().replace(/[^a-z0-9]/g,'').startsWith(word));return f[n]?f[n][1]:l.start;}
const esc=s=>s.replace(/&/g,'&amp;').replace(/</g,'&lt;');
const g=(inner,attr='')=>`<g ${attr}>${inner}</g>`;
const tr=(x,y,s=1,r=0)=>`transform="translate(${x} ${y}) rotate(${r}) scale(${s})"`;
const R=(x,y,w,h,fill,rx=0,x2='')=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${rx}" fill="${fill}" ${x2}/>`;
const Ci=(x,y,r,fill,x2='')=>`<circle cx="${x}" cy="${y}" r="${r}" fill="${fill}" ${x2}/>`;
const El=(x,y,rx,ry,fill,x2='')=>`<ellipse cx="${x}" cy="${y}" rx="${rx}" ry="${ry}" fill="${fill}" ${x2}/>`;
const P=(d,fill,x2='')=>`<path d="${d}" fill="${fill}" ${x2}/>`;
const S=(d,stroke,w,x2='')=>`<path d="${d}" fill="none" stroke="${stroke}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round" ${x2}/>`;
function T(x,y,str,size,o={}){const{w=800,fill=C.cream,anchor='middle',op=1,ls=-0.01,extra=''}=o;
 return `<text x="${x}" y="${y}" font-size="${size}" font-weight="${w}" fill="${fill}" text-anchor="${anchor}" opacity="${op}" letter-spacing="${ls*size}" ${extra}>${esc(str)}</text>`;}
const mc=document.createElement('canvas').getContext('2d');
function tw(str,size,w=800){mc.font=`${w} ${size}px T, Inter`;return mc.measureText(str).width;}
// kad teks berbilang baris dengan kemasukan "pop"
function card(t,a,lines,o={}){const{x=508,y=300,size=56,bg=C.navy,fg=C.cream,w=800,end=1e9,accent=null,maxW=830}=o;
 const p=prog(t,a,.38);if(p<=0||t>=end)return'';
 let s=size;const m=Math.max(...lines.map(l=>tw(l,s,w)));if(m>maxW-60)s=Math.floor(s*(maxW-60)/m);
 const bw=Math.max(...lines.map(l=>tw(l,s,w)))+64,lh=s*1.2,bh=lines.length*lh+34,k=lerp(.82,1,back(p));
 let h=R(-bw/2,0,bw,bh,bg,26,'filter="url(#sh)"')+(accent?R(-bw/2+28,bh-9,(bw-56)*out(prog(t,a+.15,.5)),9,accent,4):'');
 lines.forEach((l,i)=>h+=T(0,17+s*.92+i*lh,l,s,{w,fill:fg}));
 return g(h,`transform="translate(${x} ${y+bh/2}) scale(${k}) translate(0 ${-bh/2})" opacity="${cl(p*2.5)*cl((end-t)/.12)}"`);}
const chipIlus=(dark=false)=>g(R(90,192,218,58,dark?'rgba(16,43,101,.82)':'rgba(255,255,255,.18)',29)+T(199,231,'Ilustrasi',30,{w:700}));
// motif garis kuning yang dilukis beransur
function line(d,p,w=10,color=C.yellow,x2=''){if(p<=0)return'';return S(d,color,w,`pathLength="1000" stroke-dasharray="${1000*cl(p)} 1001" ${x2}`);}
function timer(t,a,x=808,y=330,r=104){ if(t<a-.6)return''; const p=cl((t-a)/10),pop=back(prog(t,a-.6,.4));
 const n=t<a?10:Math.max(0,Math.ceil(10-(t-a)-1e-6)), done=t>=a+10;
 let h=Ci(0,0,r+14,C.navy,'filter="url(#sh)"')+S(`M0 ${-r} A${r} ${r} 0 1 1 -0.01 ${-r}`,'rgba(255,255,255,.18)',16);
 h+=line(`M0 ${-r} A${r} ${r} 0 1 1 -0.01 ${-r}`,t<a?0:p,16);
 h+=done?S('M-38 2 L-10 30 L42 -28',C.yellow,18):T(0,24,String(n),92,{w:900,fill:C.cream})+T(0,62,'saat',28,{w:600});
 return g(h,`transform="translate(${x} ${y}) scale(${pop})"`);}
function subtitle(t){const c=CUES.subs.find(c=>t>=c.s&&t<c.e);if(!c)return'';
 let s=50;const m=Math.max(...c.lines.map(l=>tw(l,s,700)));if(m>780)s=Math.floor(s*780/m);
 const lh=s*1.26,bw=Math.max(...c.lines.map(l=>tw(l,s,700)))+52,bh=c.lines.length*lh+28,y=1572-bh;
 const k=lerp(.94,1,back(prog(t,c.s,.2)));
 let h=R(-bw/2,0,bw,bh,'rgba(10,20,48,.88)',22);
 c.lines.forEach((l,i)=>h+=T(0,14+s*.96+i*lh,l,s,{w:700,fill:'#fff',ls:0}));
 return g(h,`transform="translate(508 ${y+bh/2}) scale(${k}) translate(0 ${-bh/2})"`);}
const DEFS=`<defs>
<filter id="sh" x="-30%" y="-30%" width="160%" height="170%"><feDropShadow dx="0" dy="10" stdDeviation="14" flood-color="#000" flood-opacity=".22"/></filter>
<filter id="soft" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="26"/></filter>
<linearGradient id="dawn" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#26427F"/><stop offset="1" stop-color="#8C7FA6"/></linearGradient>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8FC3E8"/><stop offset="1" stop-color="#E9F3F2"/></linearGradient>
<linearGradient id="navyg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#173A86"/><stop offset="1" stop-color="#0C2153"/></linearGradient>
<pattern id="pelikat" width="64" height="64" patternUnits="userSpaceOnUse"><rect width="64" height="64" fill="#2E5E4E"/><rect width="20" height="64" fill="#7E2F3B" opacity=".75"/><rect width="64" height="20" fill="#7E2F3B" opacity=".75"/><rect x="38" width="5" height="64" fill="#E8D9A8" opacity=".55"/><rect y="38" width="64" height="5" fill="#E8D9A8" opacity=".55"/></pattern>
</defs>`;
