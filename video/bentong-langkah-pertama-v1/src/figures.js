// Rig 2D: anggota badan bersendi (IK dua tulang), kaki dengan lengkung & jari, tangan, watak.
function ik(a,b,l1,l2,bend){const dx=b[0]-a[0],dy=b[1]-a[1];let d=Math.hypot(dx,dy);d=cl(d,Math.abs(l1-l2)+.01,l1+l2-.01);
 const base=Math.atan2(dy,dx),A=Math.acos((l1*l1+d*d-l2*l2)/(2*l1*d));const an=base+bend*A;return[a[0]+l1*Math.cos(an),a[1]+l1*Math.sin(an)];}
// segmen tirus berhujung bulat
function limb(a,b,w1,w2,fill,x2=''){const an=Math.atan2(b[1]-a[1],b[0]-a[0]),nx=-Math.sin(an),ny=Math.cos(an),r1=w1/2,r2=w2/2;
 return P(`M${a[0]+nx*r1} ${a[1]+ny*r1} L${b[0]+nx*r2} ${b[1]+ny*r2} A${r2} ${r2} 0 0 0 ${b[0]-nx*r2} ${b[1]-ny*r2} L${a[0]-nx*r1} ${a[1]-ny*r1} A${r1} ${r1} 0 0 0 ${a[0]+nx*r1} ${a[1]+ny*r1}Z`,fill,x2);}
const mix=(a,b,p)=>[lerp(a[0],b[0],p),lerp(a[1],b[1],p)];
// Kaki pandangan sisi: buku lali di (0,0), tapak pada y=70, hala +x. toe = sudut jari (negatif = ke arah tulang kering)
function foot(x,y,s,o={}){const{rot=0,fill=C.skin,shoe=false,toe=0,flip=false}=o;let h='';
 if(shoe){h+=P('M-40 -14 C-66 4 -74 46 -66 62 C-58 74 -20 74 4 72 L140 72 C170 70 172 42 140 32 C108 24 70 12 40 -12 C20 -4 -16 -6 -40 -14Z',o.shoeFill||'#1F2937');
  h+=P('M-68 56 C-62 78 -40 78 0 78 L142 78 C162 78 168 68 164 56 C130 66 40 66 -68 56Z','#EDE7DA');h+=S('M38 0 L62 12 M52 -4 L80 14','#EDE7DA',5);}
 else{h+=P('M-30 -6 C-44 8 -62 32 -56 52 C-50 70 -26 72 -2 68 C24 60 52 52 82 66 L100 70 L106 34 C76 24 48 8 30 -10 C12 -2 -12 -2 -30 -6Z',fill);
  h+=g(P('M94 36 C110 36 128 42 144 48 C160 56 154 72 134 72 L94 71Z',fill)+S('M140 52 C148 52 152 56 152 60','#F1C9A8',5)+S('M100 58 C112 62 126 62 138 64',C.skinD,3),`transform="rotate(${toe} 96 52)"`);
  h+=S('M-4 14 a9 9 0 1 0 1 0',C.skinD,3,'opacity=".6"');}
 return g(h,`transform="translate(${x} ${y}) rotate(${rot}) scale(${flip?-s:s} ${s})"`);}
function hand(x,y,r=0,s=1,fill=C.skinL){ // genggaman: tapak + empat jari + ibu jari
 let h=El(0,0,34,28,fill);for(let i=0;i<4;i++)h+=limb([14,-21+i*14],[52,-19+i*13.5],15,13,fill)+S(`M22 ${-14+i*14} L50 ${-12.5+i*13.5}`,C.skinD,2,'opacity=".55"');
 h+=limb([-8,18],[24,38],19,14,fill);return g(h,`transform="translate(${x} ${y}) rotate(${r}) scale(${s})"`);}
// kepala 3/4; style: 'man' | 'therapist' | 'woman'
function head(x,y,s=1,o={}){const{look=0,mood='calm',cap=false,hair=C.hair,flip=false}=o;let h='';
 h+=El(0,6,56,66,C.skin)+El(-54,12,11,16,C.skinD);
 h+=P('M-60 4 C-70 -62 -20 -86 14 -76 C56 -76 66 -40 58 -12 C42 -30 26 -40 8 -44 C-16 -30 -36 -34 -44 -18 C-48 -6 -48 8 -48 18Z',hair);
 if(cap)h+=P('M-58 -34 C-56 -84 52 -92 58 -38 C20 -50 -20 -50 -58 -34Z','#1F2937');
 const ex=look*8;h+=El(2+ex,8,6,7,C.ink)+El(34+ex,8,5,7,C.ink);
 h+=mood==='pain'?S(`M${-10+ex} -10 L${14+ex} -4 M${46+ex} -10 L${26+ex} -4`,C.hair,6)+S(`M${6+ex} 45 Q${20+ex} 34 ${34+ex} 45`,'#6B2F25',5)
   :S(`M${-10+ex} -8 Q${2+ex} -14 ${14+ex} -9 M${26+ex} -9 Q${36+ex} -13 ${46+ex} -7`,C.hair,6)+S(`M${6+ex} 40 Q${20+ex} 48 ${34+ex} 39`,'#6B2F25',5);
 h+=S(`M${24+ex} 14 L${29+ex} 26 L${20+ex} 28`,C.skinD,4)+P(`M${-2+ex} 36 Q${20+ex} 30 ${42+ex} 36`,'none',`stroke="${C.hair}" stroke-width="3" opacity=".5"`);
 return g(h,`transform="translate(${x} ${y}) scale(${flip?-s:s} ${s})"`);}
// batang badan dari pinggul ke bahu
function torso(hip,sh,wh,ws,fill){return limb(hip,sh,wh,ws,fill);}
// kain pelikat dari pinggang ke dua titik hujung kain
function sarong(hipL,hipR,kneeA,endA,kneeB,endB,w){return limb(hipL,kneeA,w*1.25,w,'url(#pelikat)')+limb(kneeA,endA,w,w*.8,'url(#pelikat)')+limb(hipR,kneeB,w*1.25,w,'url(#pelikat)')+limb(kneeB,endB,w,w*.8,'url(#pelikat)')+limb(hipL,hipR,w*1.3,w*1.3,'url(#pelikat)');}
