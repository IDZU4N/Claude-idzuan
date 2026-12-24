// 11 babak mengikut papan cerita. Masa dalam saat mutlak.
const SCENES=[[0,10],[10,25],[25,41],[41,56],[56,78],[78,102],[102,120],[120,133],[133,149],[149,165],[165,180]];

/* ---------- latar ---------- */
function tiles(yf,col='#B9A18E',ln='#9C8473',shift=0){let h=R(0,yf,1080,1920-yf,col);
 for(let i=-10;i<=14;i++){const x=i*170-(shift%170);h+=S(`M${540+(x-540)*.55} ${yf} L${540+(x-540)*2.2} 1920`,ln,4);}
 [30,90,190,350,590].forEach(d=>h+=S(`M0 ${yf+d} H1080`,ln,4));return h;}
function room(t,yf,shift=0,light=1){let h=R(0,0,1080,yf,'url(#dawn)');
 const wx=120-shift*.45; h+=R(wx,300,330,430,'#F2C6A0',14)+R(wx+18,318,294,394,'#FBE3BC',8)+S(`M${wx+165} 318 V712 M${wx+18} 515 H${wx+312}`,'#8B6B5A',14);
 const dx=1010-shift; h+=R(dx,330,300,yf-330,'#5A3E36',10)+R(dx+28,370,244,yf-400,'#6E4C40',8)+Ci(dx+58,yf-380,14,C.yellow);
 h+=tiles(yf,'#B7A095','#9A857C',shift);
 h+=P(`M${wx} 730 L${wx+330} 730 L${wx+620} 1920 L${wx+40} 1920Z`,'#FFD9A0',`opacity="${.16*light}"`);return h;}
function stall(yf){let h=R(0,0,1080,yf,'url(#sky)');
 h+=R(0,520,1080,yf-520,'#D9C3A0')+R(40,560,1000,yf-560,'#C9AE86',8);
 for(let i=0;i<9;i++)h+=P(`M${i*120} 250 h120 v130 a60 46 0 0 1 -120 0Z`,i%2?C.cream:'#C9473D');
 h+=R(0,230,1080,30,'#7E2F3B');h+=R(60,380,18,yf-380,'#6B4A32')+R(1000,380,18,yf-380,'#6B4A32');
 h+=tiles(yf,'#9DA3A8','#848A90');return h;}
function onion(x,y,s=1,peeled=false){return g(P('M0 -26 C8 -20 26 -12 24 6 C22 26 -22 26 -24 6 C-26 -12 -8 -20 0 -26Z',peeled?'#E9D2E0':'#B5567A')+S('M0 -26 C-10 -6 -10 12 0 22 M0 -26 C12 -6 12 12 0 22',peeled?'#C99AB8':'#8E3A5C',2),tr(x,y,s));}
function table(x,y,w){let h=R(x,y,w,26,'#8A5A36',6)+R(x+24,y+26,20,300,'#6B4327')+R(x+w-44,y+26,20,300,'#6B4327');
 h+=P(`M${x+40} ${y-60} h150 l-20 60 h-110Z`,'#D7A257');for(let i=0;i<7;i++)h+=onion(x+65+(i%4)*34,y-62-(i>3?26:0),1);
 [0,1,2,3].forEach(i=>h+=El(x+w-190+i*40,y-20,30,20,i%2?'#4C8B3F':'#6DA34D'));return h;}

/* ---------- 01: langkah pertama ---------- */
function s1(t){const yf=1330,s=1.55,ay=yf-70*s;const aduh=W('01a','aduh');
 // tumit turun, teragak-agak, kemudian memijak; dua langkah perlahan
 const cam=kf(t,[[4.3,0],[5.6,190],[6.0,190],[7.4,400],[10,430]]);
 const RX=kf(t,[[4.3,470],[5.4,470],[5.45,470],[6.0,470],[7.3,940],[10,940]]);
 const LX=kf(t,[[4.2,270],[5.5,720],[10,720]]);
 const liftL=Math.sin(Math.PI*prog(t,4.2,1.3))*70, liftR=Math.sin(Math.PI*prog(t,6.0,1.3))*70;
 const drop=kf(t,[[0,-190],[.8,-48],[Math.max(1.3,aduh-.35),-40],[aduh,0]]);
 const rRot=kf(t,[[0,-20],[.8,-15],[aduh-.35,-13],[aduh+.45,0]]);
 const rf=[RX-cam,ay+drop-liftR-(t<aduh+.45?Math.sin(-rRot*Math.PI/180)*55*s:0)];
 const lf=[LX-cam,ay-liftL];
 const hx=(lf[0]+rf[0])/2+10, hip=[hx,ay-985+Math.abs(rf[0]-lf[0])*.12];
 const leg=(f,far)=>{const k=ik([hip[0]+(far?-30:30),hip[1]],f,500,500,-1);const col=far?C.skinD:C.skin;return{k,svg:limb([hip[0],hip[1]],k,190,100,col)+limb(k,[f[0],f[1]+6],108,60,col),e:mix(k,f,.5)};};
 const L=leg(lf,true),Rr=leg(rf,false);
 let h=room(t,yf,cam);
 h+=El(lf[0]+60,yf+6,190,18,'#000','opacity=".18"')+El(rf[0]+60,yf+8,200*cl(1+drop/260),20,'#000','opacity=".24"');
 h+=L.svg+foot(lf[0],lf[1],s,{fill:C.skinD})+limb([hip[0]-30,hip[1]],L.k,175,140,'url(#pelikat)')+limb(L.k,L.e,140,108,'url(#pelikat)')+limb([hip[0]-30,hip[1]],L.k,175,140,'#000','opacity=".22"');
 h+=Rr.svg+foot(rf[0],rf[1],s,{rot:rRot})+limb([hip[0]+30,hip[1]],Rr.k,185,146,'url(#pelikat)')+limb(Rr.k,Rr.e,146,112,'url(#pelikat)');
 h+=limb([hip[0],hip[1]-120],[hip[0]+8,hip[1]+10],230,205,'url(#pelikat)')+R(hip[0]-125,hip[1]-150,250,80,'#EDE7DA',30);
 h+=limb([hip[0],hip[1]-330],[hip[0],hip[1]-140],250,230,'#EDE7DA');
 // motif: garis mengikut lengkung tapak
 const fx=rf[0],fy=rf[1];
 h+=line(`M${fx-95} ${yf+16} C${fx-40} ${yf+22} ${fx-10} ${yf-14} ${fx+45} ${yf-18} C${fx+100} ${yf-20} ${fx+130} ${yf+14} ${fx+240} ${yf+14}`,ease(t,aduh+.5,1.1),11);
 const rp=(t-aduh)%1.1;if(t>aduh&&t<4.2){const hx2=fx-52,hy=yf-16;h+=Ci(hx2,hy,34+rp*60,'none',`stroke="${C.orange}" stroke-width="10" opacity="${cl(1-rp)}"`)+Ci(hx2,hy,30*back(prog(t,aduh,.3)),C.orange,'opacity=".8"');}
 h+=card(t,.45,['Tumit mencucuk','waktu pagi?'],{y:265,size:84,w:900,accent:C.yellow,end:W('01a','pernah')-.05});
 h+=card(t,W('01a','pernah'),['Pernah rasa macam ni?'],{y:290,size:64,bg:C.yellow,fg:C.navy,w:900});
 return h+chipIlus(true);}

/* ---------- 02: di gerai, plantar fascia, betis ---------- */
function footDiagram(t,a){ // keratan sisi kaki besar
 let h=R(0,0,1080,1920,C.cream);
 h+=P('M330 330 C340 560 335 700 300 800 C250 880 165 960 180 1050 C195 1130 290 1140 380 1120 C500 1085 590 1070 700 1135 C770 1165 890 1165 930 1125 C965 1085 930 1045 850 1025 C730 990 630 900 560 800 C520 740 505 560 520 330Z',C.skinL,'filter="url(#sh)"');
 h+=S('M860 1055 C890 1060 915 1075 925 1095',C.skinD,6)+S('M376 800 a30 30 0 1 0 2 0',C.skinD,6,'opacity=".6"');
 const d='M235 1075 C330 1100 420 1040 520 1030 C610 1022 660 1090 735 1108';
 h+=line(d,ease(t,a,1.3),34,C.orange,'opacity=".92"')+line(d,ease(t,a,1.3),8,C.yellow);
 const p=ease(t,a+.9,.5);h+=line('M520 1022 L560 930 L640 860',p,7,C.navy)+(p>0?Ci(520,1027,12,C.navy):'');
 h+=card(t,a+1.1,['Plantar fascia'],{x:700,y:780,size:52,bg:C.navy});
 h+=card(t,a+1.4,['tisu di tapak kaki, tumit → pangkal jari'],{x:508,y:1200,size:34,bg:'#fff',fg:C.navy,w:600});
 return h;}
function calfBack(cx,top,o={}){const{w=1,fill=C.skin,len=1}=o;
 return P(`M${cx-72*w} ${top} C${cx-78*w} ${top+80} ${cx-128*w} ${top+190} ${cx-106*w} ${top+330} C${cx-84*w} ${top+450} ${cx-44*w} ${top+530} ${cx-40} ${top+640} C${cx-42} ${top+690} ${cx-62} ${top+715} ${cx-56} ${top+750} L${cx+56} ${top+750} C${cx+62} ${top+715} ${cx+42} ${top+690} ${cx+40} ${top+640} C${cx+44*w} ${top+530} ${cx+84*w} ${top+450} ${cx+106*w} ${top+330} C${cx+128*w} ${top+190} ${cx+78*w} ${top+80} ${cx+72*w} ${top}Z`,fill)
 +S(`M${cx} ${top+120} C${cx+8} ${top+240} ${cx} ${top+330} ${cx} ${top+400} M${cx-55*w} ${top+360} C${cx-25} ${top+420} ${cx-8} ${top+430} ${cx} ${top+400} C${cx+8} ${top+430} ${cx+25} ${top+420} ${cx+55*w} ${top+360} M${cx-30} ${top+18} Q${cx} ${top+34} ${cx+30} ${top+18}`,C.skinD,5,'opacity=".65"');}
function s2(t){const tFas=CUES.lines['02b'].start-.1,tCalf=W('02b','tapi')-.05;
 if(t>=tCalf){let h=R(0,0,1080,1920,'#E9EEF8')+calfBack(508,520,{});
  const p=prog(t,tCalf+.2,.6);h+=El(508,780,130,190,C.orange,`opacity="${.28*p*(1+.15*Math.sin(t*4))}" filter="url(#soft)"`);
  h+=card(t,tCalf+.15,['Sakit betis?','Boleh ada punca lain'],{y:300,size:62,w:900,accent:C.yellow});
  h+=T(508,1335,'Pandangan belakang betis',34,{fill:C.navy,w:600});return h+chipIlus(true);}
 if(t>=tFas){let h=footDiagram(t,tFas+.2);h+=card(t,W('02b','plantar'),['Kemungkinan:','plantar fasciitis'],{y:290,size:66,w:900,accent:C.yellow});
  return h+T(508,1335,'Hanya pemeriksaan boleh sahkan',32,{fill:C.navy,w:600})+chipIlus(true);}
 // gerai: kaki berkasut pada kedudukan sama (match cut)
 const yf=1330,s=1.55,ay=yf-78*s;const calf=W('02a','betis')-.1;
 const sway=Math.sin(t*1.7)*7;const rf=[470,ay],lf=[650,ay];const hip=[548+sway,447];
 let h=stall(yf)+table(600,800,470);
 const leg=(f,far)=>{const k=ik([hip[0]+(far?-20:20),hip[1]],f,370,400,-1);return{k,svg:limb(hip,k,160,112,far?C.pantD:C.pant)+limb(k,[f[0],f[1]+4],116,80,far?C.pantD:C.pant)};};
 const L=leg(lf,true),Rr=leg(rf,false);
 h+=El(560,yf+8,330,24,'#000','opacity=".2"')+L.svg+foot(lf[0],lf[1],s,{shoe:true})+Rr.svg+foot(rf[0],rf[1],s,{shoe:true});
 h+=limb(hip,[hip[0]+10,hip[1]-330],240,260,'#EDE7DA')+P(`M${hip[0]-105} ${hip[1]-260} h230 l30 380 h-290Z`,C.shirt);
 h+=Ci(rf[0]-85,yf-22,26+((t*1.3)%1)*55,'none',`stroke="${C.orange}" stroke-width="9" opacity="${1-((t*1.3)%1)}"`)+Ci(rf[0]-85,yf-22,26,C.orange,'opacity=".8"');
 if(t>calf){const m=mix(Rr.k,rf,.38);h+=El(m[0],m[1],105,150,C.orange,`opacity="${.5*prog(t,calf,.4)}" filter="url(#soft)"`);}
 h+=line('M330 1346 C390 1352 430 1312 500 1310 C560 1308 600 1346 720 1344',ease(t,10.2,1),11);
 h+=card(t,10.4,['Lama berdiri,','sakit datang balik'],{y:265,size:68,w:900,accent:C.yellow,end:calf});
 h+=card(t,calf,['Betis pun rasa ketat'],{y:290,size:62,w:900,accent:C.orange});
 return h+chipIlus(true);}

/* ---------- 03: bila jangan urut ---------- */
function s3(t){
 if(t>=36){let h=R(0,0,1080,1920,C.red);const k=back(prog(t,36,.4));
  h+=g(P('M0 -150 L165 135 L-165 135Z','#fff')+R(-16,-55,32,110,C.red,14)+Ci(0,93,21,C.red),`transform="translate(508 500) scale(${k})"`);
  h+=T(508,765,'Sesak nafas',92,{w:900})+T(508,875,'atau sakit dada?',80,{w:900});
  h+=card(t,36.5,['Hubungi 999'],{y:950,size:130,bg:'#fff',fg:C.red,w:900});return h;}
 let h=R(0,0,1080,1920,'#EFE9E4')+R(0,0,1080,185,C.red);
 h+=calfBack(330,560,{fill:C.skin})+calfBack(690,560,{w:1.42,fill:'#C97A62'});
 h+=El(690,840,135,200,'#D7372F',`opacity="${.2+.06*Math.sin(t*3)}" filter="url(#soft)"`);
 h+=S('M545 1000 L570 1000',C.navy,4,'opacity="0"')+line('M575 700 C520 800 520 920 575 1010',ease(t,W('03a','bengkak')-.3,.7),10,C.red)+line('M808 700 C866 800 866 920 808 1010',ease(t,W('03a','bengkak')-.3,.7),10,C.red);
 h+=card(t,W('03a','sebelah')-.3,['Betis sakit dan','bengkak sebelah'],{y:280,size:66,bg:C.navy,w:900,end:W('03a','jangan')-.05});
 h+=card(t,25.3,['Sebelum urut, tengok dulu'],{y:300,size:56,bg:C.navy,end:W('03a','sebelah')-.3});
 h+=card(t,W('03a','panas')-.1,['Panas atau kemerahan?'],{y:1345,size:44,bg:'#fff',fg:C.red,end:W('03a','dapatkan')});
 h+=card(t,W('03a','jangan')-.05,['Jangan urut'],{y:270,size:100,bg:C.red,w:900});
 h+=card(t,W('03a','dapatkan')-.1,['Dapatkan pemeriksaan segera'],{y:450,size:50,bg:'#fff',fg:C.red,w:900});
 h+=card(t,W('03a','dapatkan')+.4,['Betis sakit & bengkak sebelah'],{y:1345,size:40,bg:C.navy});
 return h+g(chipIlus(true),'transform="translate(0 0)"');}

/* ---------- 04: ubah rutin ---------- */
function shoeDiagram(t){let h=R(0,0,1080,1920,C.cream);
 h+=foot(380,820,3.3,{shoe:true,shoeFill:C.blue});
 const tH=W('04b','empuk')-.2,tA=W('04b','lengkung')-.15;
 const hiH=t>=tH&&t<tA, hiA=t>=tA;
 h+=El(240,1040,120,85,C.yellow,`opacity="${hiH?.75:0}" filter="url(#soft)"`)+El(490,1020,170,80,C.yellow,`opacity="${hiA?.75:0}" filter="url(#soft)"`);
 h+=P('M175 1015 C190 990 285 990 300 1022 L300 1050 C260 1065 200 1062 175 1045Z',C.orange,`opacity="${t>=tH?.95:0}"`);
 h+=line('M360 1048 C420 975 540 975 620 1048',ease(t,tA,.6),22);
 h+=card(t,tH,['Kusyen empuk di tumit'],{x:400,y:1180,size:46,maxW:600});
 h+=card(t,tA,['Sokongan lengkung kaki'],{x:590,y:1285,size:46,bg:C.yellow,fg:C.navy,maxW:600});
 return h;}
function s4(t){if(t>=50.1){return shoeDiagram(t)+card(t,50.2,['Elak berkaki ayam','di lantai keras'],{y:280,size:66,w:900,accent:C.yellow})+chipIlus(true);}
 const yf=1330;let h=stall(yf);
 const sit=ease(t,42.3,1.6), chairX=lerp(-260,300,ease(t,41.3,1));
 // kerusi
 h+=R(chairX-110,1050,240,30,'#B4462F',8)+R(chairX-110,800,28,280,'#B4462F',10)+R(chairX-105,1075,22,255,'#8E3524')+R(chairX+95,1075,22,255,'#8E3524');
 const hip=[lerp(430,315,sit),lerp(950,1040,sit)];const sh=[hip[0]+lerp(10,55,sit),hip[1]-300];
 const fR=[530,1275],fL=[465,1275];
 const kL=ik(hip,fL,230,235,-1),kR=ik(hip,fR,230,235,-1);
 h+=limb(hip,kL,120,90,C.pantD)+limb(kL,fL,92,58,C.pantD)+foot(fL[0],fL[1],.78,{shoe:true});
 h+=torso(hip,sh,150,185,C.shirt)+P(`M${hip[0]-40} ${hip[1]-200} h100 l30 200 h-140Z`,'#D9A441');
 h+=head(sh[0]+22,sh[1]-105,1.1,{look:1,cap:true,mood:t<43.5?'pain':'calm'});
 h+=limb(hip,kR,130,96,C.pant)+limb(kR,fR,98,62,C.pant)+foot(fR[0],fR[1],.78,{shoe:true});
 h+=table(590,930,470);
 // tangan mengupas bawang di atas meja
 const w=Math.sin(t*7)*14*sit;const hr=[lerp(sh[0]+40,640,sit),lerp(hip[1]-60,875,sit)];
 const arm=(dx,dy,far)=>{const e=ik(sh,[hr[0]+dx,hr[1]+dy],180,185,1);return limb(sh,e,80,58,far?C.shirtD:C.shirt)+limb(e,[hr[0]+dx,hr[1]+dy],52,38,far?C.skinD:C.skin)+hand(hr[0]+dx+8,hr[1]+dy,0,.72,far?C.skinD:C.skinL);};
 h+=arm(40,-22+w*.3,true);h+=onion(hr[0]+58,hr[1]-4,1.5,true);h+=arm(0,8+w,false);
 h+=S(`M${hr[0]+55} ${hr[1]+8} q30 ${20+w} 14 46`,'#B5567A',7,`opacity="${sit}"`);
 h+=card(t,41.6,['Selang-selikan duduk','dan berdiri'],{y:262,size:56,w:900,accent:C.yellow});
 h+=card(t,W('04a','kurangkan')-.1,['Kurangkan aktiviti yang tambah sakit'],{y:1318,size:38,bg:'#fff',fg:C.navy});
 return h+chipIlus(true);}

/* ---------- 05: regangan tapak kaki ---------- */
function sitter(t,cross,pull){ // pandangan hadapan, kaki kanan (kiri skrin) disilang atas paha kiri
 let h=R(110,700,800,190,'#8A6A55',30)+R(100,800,820,120,'#EDE7DA',30)+R(100,860,820,60,'#6F9BC4',16)+R(130,915,26,70,'#6B4A32')+R(860,915,26,70,'#6B4A32');
 const hipR=[448,790],hipL=[572,790];                // hipR = pinggul KANAN watak (kiri skrin)
 const kneeL=[610,850],ankL=[615,985];
 const kneeR=mix([418,850],[318,800],cross), ankR=mix([412,985],[612,808],cross);
 h+=limb([510,790],[510,560],190,215,'#EDE7DA')+head(505,455,.95,{mood:'calm'});
 h+=limb(hipL,kneeL,122,104,'url(#pelikat)')+limb(kneeL,ankL,88,52,'url(#pelikat)')+foot(ankL[0],ankL[1],.62,{});
 h+=limb(hipR,kneeR,122,100,'url(#pelikat)')+limb(kneeR,mix(kneeR,ankR,.62),92,72,'url(#pelikat)')+limb(mix(kneeR,ankR,.55),ankR,66,46,C.skin);
 // kaki kanan: tumit dipegang, jari ditarik balik ke arah tulang kering
 h+=foot(ankR[0],ankR[1],.82,{rot:lerp(15,-8,cross),toe:-34*pull});
 const toeP=[ankR[0]+92-pull*14,ankR[1]+34-pull*30], heelP=[ankR[0]-14,ankR[1]+44];
 const shR=[425,590],shL=[595,590];
 const hR=mix([395,800],heelP,cross), hL=mix([625,800],[toeP[0]+8,toeP[1]],cross);
 const eR=ik(shR,hR,170,185,1), eL=ik(shL,hL,160,170,-1);
 h+=limb(shR,eR,74,56,'#EDE7DA')+limb(eR,hR,50,36,C.skin)+hand(hR[0],hR[1],10,.62);
 h+=limb(shL,eL,74,56,'#EDE7DA')+limb(eL,hL,50,36,C.skin)+hand(hL[0],hL[1],lerp(90,170,cross),.62);
 return h;}
function closeFoot(t,pull){ // inset dekat: pandangan sisi kaki kanan
 let h=R(90,985,835,405,'#fff',36,'filter="url(#sh)"')+`<clipPath id="cf"><rect x="90" y="985" width="835" height="405" rx="36"/></clipPath>`;
 let a=limb([140,1045],[350,1195],170,112,C.skin)+limb([140,1045],[228,1108],196,164,'url(#pelikat)');
 a+=foot(380,1200,2.35,{toe:-32*pull,rot:-6});
 a+=line('M300 1352 C420 1345 480 1322 560 1334',ease(t,59,.8),9);
 const toe=[380+2.35*(128-12*pull), 1200+2.35*(46-40*pull)];
 a+=hand(330,1302,-55,1.25)+limb([150,1400],[300,1330],88,66,C.skinL);
 a+=limb([900,1010],[toe[0]+60,toe[1]-40],90,62,C.skinL)+hand(toe[0]+22,toe[1]-6,155,1.2);
 h+=g(a,'clip-path="url(#cf)"');
 if(pull>.2){const q=cl((pull-.2)/.8);h+=S(`M810 ${toe[1]-70} q-80 -70 -175 -62`,C.navy,9,`opacity="${q}"`)+P(`M${620} ${toe[1]-133} l34 -20 l2 38Z`,C.navy,`opacity="${q}"`);
  h+=S(`M430 1345 Q500 1318 590 1340`,C.orange,16,`opacity="${q*(.6+.25*Math.sin(t*3))}"`)+T(650,1032,'rasa tegang di lengkung kaki',30,{fill:C.navy,w:700,op:q});}
 return h;}
function s5(t){const cross=ease(t,W('05a','letak'),1.6);const pull=kf(t,[[61.6,0],[65.7,1],[76.1,1],[77.3,0]]);
 let h=R(0,0,1080,1920,'url(#navyg)');
 h+=g(sitter(t,cross,pull),'transform="translate(0 -40)"');
 h+=closeFoot(t,pull);
 h+=T(90,325,'Regangan',62,{anchor:'start',w:900})+T(90,395,'tapak kaki',62,{anchor:'start',w:900,fill:C.yellow});
 h+=T(150,640,'Kaki',34,{w:700,op:.9})+T(150,682,'kanan',34,{w:700,op:.9})+line('M200 680 C240 720 250 760 300 790',ease(t,58,.6),6);
 h+=timer(t,66.0);
 h+=card(t,61.5,['Tarik perlahan •','Berhenti jika sakit'],{x:262,y:440,size:34,maxW:380,bg:C.yellow,fg:C.navy,end:76});
 h+=card(t,76.05,['Lepaskan','perlahan-lahan'],{x:262,y:440,size:36,maxW:380,bg:'#fff',fg:C.navy});
 return h+chipIlus();}

/* ---------- 06: regangan betis ---------- */
function s6(t){const yf=1300,wall=850;let h=R(0,0,1080,yf,'#E7EEF7')+R(wall,180,230,yf-180,'#B9C6DC')+S(`M${wall} 180 V${yf}`,'#8695B3',8);
 h+=tiles(yf,'#C3B4A6','#AD9D90');h+=S(`M60 ${yf} H1020`,C.navy,8);
 const L1=240,L2=232,sc=1.0,ay=yf-70*sc;
 const stepB=ease(t,W('06b','kaki')-.1,1.7), bend=kf(t,[[W('06b','bengkokkan'),0],[89.6,1],[100.2,1],[101.6,0]]), lean=kf(t,[[78.8,0],[80.8,.25],[W('06b','bengkokkan'),.3],[89.6,1],[100.2,1],[101.6,.3]]);
 const fF=[610,ay]; const fB=[lerp(560,285,stepB),ay-Math.sin(Math.PI*stepB)*55];
 // pinggul: kaki belakang kekal lurus (tanpa dikunci) sepanjang lengkok
 const r=(L1+L2)*.988; const hx=lerp(lerp(560,455,stepB),548,bend); const hyS=ay-r+4; const hyB=ay-Math.sqrt(Math.max(0,r*r-(hx-285)**2));
 const hip=[hx,lerp(hyS,hyB,stepB)];
 const sh=[hip[0]+lerp(5,115,lean),hip[1]-lerp(240,210,lean)];
 const hw=[wall-22,sh[1]+30];
 const leg=(f,far)=>{const k=ik(hip,f,L1,L2,-1);return limb(hip,k,128,86,far?C.pantD:C.pant)+limb(k,[f[0],f[1]+4],90,54,far?C.pantD:C.pant);};
 const reach=ease(t,79,1.4);const hh=mix([sh[0]+40,sh[1]+250],hw,reach);
 const arm=(dy,far)=>{const e=ik(sh,[hh[0],hh[1]+dy],165,170,1);return limb(sh,e,74,54,far?C.shirtD:C.shirt)+limb(e,[hh[0],hh[1]+dy],48,34,far?C.skinD:C.skin)+g(hand(0,0,0,.66,far?C.skinD:C.skinL),`transform="translate(${hh[0]} ${hh[1]+dy}) rotate(${-78*reach+80*(1-reach)})"`);};
 h+=El(470,yf+4,330,18,'#000','opacity=".15"');
 h+=arm(-30,true)+leg(fF,true)+foot(fF[0],fF[1],sc,{shoe:false,fill:C.skinD});
 h+=torso(hip,sh,140,165,C.shirt)+head(sh[0]+lerp(8,30,lean),sh[1]-95,1.02,{look:1});
 h+=leg(fB,false)+foot(fB[0],fB[1],sc,{});
 h+=arm(20,false);
 // penanda tumit belakang
 if(t>85){const hx2=fB[0]-30;h+=line(`M${hx2-75} ${yf+14} H${hx2+90}`,ease(t,85,.6),14)+g(Ci(hx2-20,yf-18,44,'none',`stroke="${C.orange}" stroke-width="9"`),`opacity="${prog(t,85.2,.4)}"`);
  h+=line(`M${hx2-55} ${yf+24} C${hx2-90} ${yf+50} ${hx2-60} ${yf+70} ${hx2} ${yf+66}`,ease(t,85.4,.5),6,C.navy);
  h+=card(t,85.6,['Tumit belakang kekal di lantai'],{x:420,y:1340,size:40,bg:C.navy,maxW:700,end:101.9});}
 h+=T(90,325,'Regangan betis',62,{anchor:'start',w:900,fill:C.navy});
 h+=card(t,78.5,['Hanya jika tegang, tidak cedera'],{x:370,y:360,size:34,bg:'#fff',fg:C.navy,maxW:600,end:W('06b','kaki')});
 h+=card(t,W('06b','kaki'),['Kaki kanan ke belakang, lutut lurus'],{x:370,y:360,size:34,bg:'#fff',fg:C.navy,maxW:600,end:W('06b','bengkokkan')});
 h+=card(t,W('06b','bengkokkan'),['Bengkokkan lutut depan perlahan'],{x:370,y:360,size:34,bg:'#fff',fg:C.navy,maxW:600,end:90});
 h+=card(t,W('06d','kalau'),['Kalau sakit, berhenti'],{x:370,y:360,size:40,bg:C.orange,fg:'#fff',maxW:600,end:100});
 h+=card(t,100.05,['Relaks'],{x:300,y:360,size:48,bg:C.yellow,fg:C.navy});
 h+=timer(t,90.0,805,320,98);
 return h+chipIlus(true);}

/* ---------- 07: bila jumpa doktor ---------- */
function runner(t,stopAt){const run=1-ease(t,stopAt,.9);const ph=(Math.min(t,stopAt+.45))*7.5;const x=lerp(180,520,out(prog(t,102,stopAt-101)));
 const hip=[x,900+Math.abs(Math.sin(ph))*-18*run];const sh=[x+lerp(20,75,run),hip[1]-215];
 const leg=(o,far)=>{const a=ph+o;const f=[x+lerp(far?-35:35,Math.sin(a)*190,run),lerp(1225,1215-Math.max(0,Math.cos(a))*150,run)];const k=ik(hip,f,185,190,-1);return limb(hip,k,100,70,far?C.pantD:C.pant)+limb(k,f,68,40,far?C.skinD:C.skin)+foot(f[0],f[1],.75,{shoe:true,shoeFill:C.orange});};
 const arm=(o,far)=>{const a=ph+o;const hd=[sh[0]+lerp(far?-15:25,-Math.sin(a)*130,run),sh[1]+lerp(230,95+Math.cos(a)*40,run)];const e=ik(sh,hd,130,125,1);return limb(sh,e,60,44,far?C.shirtD:'#E2574C')+limb(e,hd,40,28,far?C.skinD:C.skin);};
 return El(x,1262,170,16,'#000','opacity=".2"')+arm(Math.PI,true)+leg(Math.PI,true)+torso(hip,sh,110,140,'#E2574C')+head(sh[0]+22,sh[1]-85,.85,{look:1,mood:t>stopAt?'pain':'calm'})+leg(0,false)+arm(0,false);}
function clinic(x,y,s){return g(R(-150,-90,300,200,'#fff',14)+P('M-175 -90 L0 -185 L175 -90Z',C.blue)+Ci(0,-112,38,'#fff')+R(-8,-138,16,52,C.red)+R(-26,-120,52,16,C.red)+R(-38,20,76,90,C.blue,6)+R(-120,-45,56,52,'#9CC3EC',6)+R(64,-45,56,52,'#9CC3EC',6),tr(x,y,s));}
function s7(t){const stopAt=W('07a','berhenti')-.2;
 if(t<W('07b','kalau')-.15){let h=R(0,0,1080,1260,'url(#sky)')+El(200,1260,420,200,'#8DBA7A')+El(880,1270,460,240,'#76A866')+R(0,1250,1080,670,'#A9836A')+S('M0 1420 H1080','#F4E6CF',10,'stroke-dasharray="70 60"');
  h+=runner(t,stopAt);const m=t>stopAt+.6;if(m)h+=El(530,1100,80,110,C.orange,`opacity="${.45*prog(t,stopAt+.6,.4)}" filter="url(#soft)"`);
  h+=card(t,Math.min(stopAt,103.4),['Baru cedera?','Hentikan aktiviti'],{y:280,size:76,w:900,accent:C.yellow});
  h+=card(t,W('07a','jangan')-.1,['Jangan terus urut','atau paksa regang'],{y:525,size:46,bg:'#fff',fg:C.red});return h+chipIlus(true);}
 let h=R(0,0,1080,1920,'url(#navyg)');
 if(t<W('07c','kalau')-.15){h+=clinic(508,720,1.6*back(prog(t,W('07b','kalau')-.1,.5)));
  [['Sakit teruk',W('07b','sakit')],['Kaki kebas',W('07b','kaki')],['Diabetes dengan sakit kaki',W('07b','diabetes')]].forEach((q,i)=>h+=card(t,q[1]-.15,[q[0]],{y:960+i*112,size:48,bg:'#fff',fg:C.navy}));
  h+=card(t,W('07b','jumpa')-.15,['Jumpa doktor segera'],{y:290,size:72,bg:C.red,w:900});return h;}
 const a=W('07c','kalau')-.15;
 let cal=R(-270,-250,540,520,'#fff',34,'filter="url(#sh)"')+R(-270,-250,540,120,C.orange,34)+R(-270,-170,540,40,C.orange)+R(-170,-290,30,90,C.cream,15)+R(140,-290,30,90,C.cream,15)+T(0,-165,'KALENDAR',48,{w:900});
 for(let r=0;r<3;r++)for(let c=0;c<7;c++){const n=r*7+c,x=-234+c*68,y=-80+r*100,on=prog(t,a+.3+n*.07,.15);cal+=R(x,y,58,78,n<14?'#EEF2FA':'#F7F7F7',12)+T(x+29,y+50,String(n+1),28,{fill:C.navy,w:700});if(n<14&&on>0)cal+=Ci(x+29,y+40,30,C.yellow,`opacity="${.6*on}"`);}
 h+=g(cal,`transform="translate(508 830) scale(${back(prog(t,a,.45))})"`);
 h+=card(t,a+.1,['Tumit masih sakit','selepas 2 minggu?'],{y:275,size:64,w:900,bg:'#fff',fg:C.navy});
 h+=card(t,W('07c','jumpa')-.15,['Jumpa doktor'],{y:1155,size:66,bg:C.yellow,fg:C.navy,w:900});
 h+=card(t,a+.8,['Ada tanda bahaya atau makin teruk?','Jangan tunggu.'],{y:1290,size:34,bg:C.red,w:700});
 return h;}

/* ---------- 08: di cawangan Bentong ---------- */
function footChart(x,y,s){return g(R(-105,-135,210,270,'#fff',18,'filter="url(#sh)"')+P('M-10 -105 C45 -105 55 -55 40 -10 C30 30 45 75 20 105 C0 125 -35 110 -32 75 C-28 40 -55 -5 -52 -50 C-50 -85 -35 -105 -10 -105Z',C.skinL)+El(-6,80,26,28,C.orange,'opacity=".75"')+S('M-6 70 C10 20 4 -30 -5 -70',C.yellow,8),tr(x,y,s));}
function sitting(x,o){const{flip=false,shirt=C.shirt,pant=C.pant,cap=false,mood='calm',hands=null}=o;const d=flip?-1:1;
 const hip=[x,1050],sh=[x+d*14,810],kn=[x+d*170,1055],ft=[x+d*185,1265];
 let h=R(x-d*105-13,830,26,450,'#6B4327',8)+R(x-105,1075,210,26,'#8A5A36',8)+R(x+d*75-11,1095,22,185,'#6B4327');
 h+=limb(hip,kn,118,90,pant)+limb(kn,ft,90,56,pant)+foot(ft[0],ft[1],.7,{shoe:true,flip})+torso(hip,sh,135,165,shirt)+head(sh[0]+d*12,sh[1]-95,1,{flip,cap,mood,look:1});
 const hd=hands||[x+d*130,1000];const e=ik(sh,hd,150,155,d);h+=limb(sh,e,72,54,shirt)+limb(e,hd,48,34,C.skin)+hand(hd[0],hd[1],flip?180:0,.62);return h;}
function s8(t){const a=CUES.lines['08a'];const talk=W('08a','kami')-.2;
 if(t<talk+1.2){let h=R(0,0,1080,1920,'url(#navyg)');const z=1.02+.09*prog(t,120,5);
  h+=`<clipPath id="ph"><rect x="50" y="520" width="980" height="735" rx="34"/></clipPath>`;
  h+=g(`<image href="../assets/signboard-bentong.jpg" x="50" y="520" width="980" height="735" transform="translate(540 760) scale(${z}) translate(-540 -760)"/>`,'clip-path="url(#ph)"');
  h+=card(t,120.15,['Terapi Tok Wan','Bentong'],{y:270,size:84,w:900,accent:C.yellow});
  h+=card(t,120.6,['Gambar sebenar cawangan Bentong'],{y:1290,size:34,bg:'rgba(255,255,255,.14)',w:600});return h;}
 let h=R(0,0,1080,1280,'#E9E3D8')+tiles(1280,'#B9A18E','#9C8473');
 const say=t>W('08a','dari')?1:0;
 h+=sitting(235,{shirt:C.blue,cap:false,hands:[lerp(390,420,say),lerp(940,925,say)]})+footChart(470,920,.95)+sitting(780,{flip:true,shirt:'#A8603F',pant:C.pantD,hands:[660,1040]});
 h+=T(190,1345,'Perawat',34,{fill:'#fff',w:700})+T(830,1345,'Pelanggan',34,{fill:'#fff',w:700});
 h+=card(t,W('08a','sakit')-.1,['Di mana?'],{x:300,y:285,size:66,bg:C.navy,w:900});
 h+=card(t,W('08a','sejak')-.1,['Sejak bila?'],{x:690,y:380,size:66,bg:C.navy,w:900});
 h+=card(t,W('08a','masa')-.1,['Bila paling sakit?'],{x:420,y:475,size:66,bg:C.yellow,fg:C.navy,w:900});
 h+=card(t,W('08a','dari'),['Kami dengar dulu, kemudian bincang pilihan'],{y:1175,size:36,bg:'#fff',fg:C.navy});
 return h+chipIlus(true);}

/* ---------- 09: Sport Massage ---------- */
function proneBody(t){ // meniarap, kepala di kiri; buku lali disokong tuala
 let h=R(60,1040,930,70,'#E8EDF5',24)+R(80,1105,900,34,'#23489C',10)+R(130,1135,30,180,'#59627A')+R(880,1135,30,180,'#59627A');
 h+=El(215,1035,90,34,'#fff')+g(head(0,0,.9,{look:0}),'transform="translate(205 975) rotate(12)"');
 h+=limb([265,1000],[480,985],130,118,'#A8603F')+limb([300,1010],[330,1055],56,44,'#A8603F')+limb([330,1055],[245,1062],40,30,C.skin);
 h+=limb([480,985],[640,1000],122,92,C.pantD);
 h+=El(850,1030,62,34,'#fff')+S('M800 1030 q50 26 100 0','#C9D2E3',4);
 h+=limb([640,1000],[735,1003],86,80,C.pantD)+limb([720,1003],[862,992],74,38,C.skin);
 h+=g(foot(0,0,.62,{}),'transform="translate(866 990) rotate(58)"');
 return h;}
function s9(t){const a=W('09a','tengok')-.3,b=CUES.lines['09b'].start-.15;
 let h='';
 if(t<a){h=R(0,0,1080,1920,'#DCE4EF')+tiles(1310,'#B9A18E','#9C8473')+proneBody(t);
  // perawat berdiri di belakang katil
  h=h.replace('<rect x="60" y="1040"',limb([620,1150],[640,720],170,200,C.blue)+head(650,605,1.05,{flip:true,look:1})+'<rect x="60" y="1040"');
  h+=limb([630,760],[700,880],76,56,C.blue)+limb([700,880],[760,985],48,34,C.skin)+hand(770,990,90,.6);
  h+=line('M820 1085 C840 1105 880 1105 900 1085',ease(t,134,.7),9)+card(t,134,['Buku lali disokong tuala'],{x:640,y:1180,size:36,bg:'#fff',fg:C.navy,maxW:560});}
 else if(t<b){ // dekat: sapuan terkawal pada otot betis (bukan belakang lutut)
  h=R(0,0,1080,1920,'#E8EDF5')+R(0,1010,1080,380,'#D2DBEA')+R(0,1390,1080,530,'#23489C');
  h+=limb([-80,880],[190,890],320,280,C.pantD);
  h+=P('M180 765 C330 720 520 730 680 820 C780 875 880 900 990 905 L995 1000 C880 1005 800 1010 700 1035 C540 1085 330 1070 180 1025Z',C.skin,'filter="url(#sh)"');
  h+=El(900,1035,120,62,'#fff')+g(foot(0,0,1.35,{}),'transform="translate(985 955) rotate(62)"');
  const u=(t-a)%2.6/2.6;const sx=u<.75?lerp(640,400,io(u/.75)):lerp(400,640,io((u-.75)/.25));const lift=u<.75?0:Math.sin((u-.75)*4*Math.PI)*34;
  h+=line('M660 790 C590 755 480 745 390 755',ease(t,a+.3,1),12)+P('M380 756 l38 -24 l2 46Z',C.yellow);
  h+=limb([sx+250,520],[sx+60,790-lift],120,70,C.skinL)+limb([sx+320,440],[sx+230,545],150,130,C.blue)+hand(sx+30,826-lift,110,1.65);
  h+=limb([sx-230,500],[sx-110,780-lift],120,70,C.skinL)+limb([sx-300,420],[sx-210,525],150,130,C.blue)+hand(sx-90,818-lift,75,1.65);
  h+=card(t,a+.5,['Sapuan terkawal pada otot betis'],{y:1200,size:40,bg:C.navy});}
 else{h=R(0,0,1080,1920,'#DCE4EF')+tiles(1310,'#B9A18E','#9C8473')+proneBody(t);
  h=h.replace('<rect x="60" y="1040"',limb([560,1150],[560,720],170,200,C.blue)+head(550,605,1.05,{flip:true,look:1})+'<rect x="60" y="1040"');
  h+=limb([520,760],[470,900],76,56,C.blue)+limb([470,900],[540,950],48,34,C.skin)+hand(545,952,20,.6);
  h+=card(t,b+.2,['“Tekanan okey?”'],{x:640,y:440,size:54,bg:'#fff',fg:C.navy});
  h+=card(t,W('09b','beritahu')-.1,['“Kuat sikit…','boleh ringankan?”'],{x:300,y:700,size:44,bg:C.yellow,fg:C.navy,maxW:520});
  h+=card(t,W('09b','tak')-.1,['Tak perlu tahan sakit'],{y:1180,size:52,bg:C.red,w:900});}
 h+=card(t,133.2,['Sport Massage • Urutan sukan'],{y:275,size:52,w:900,accent:C.yellow});
 h+=card(t,133.6,['Bukan untuk kaki bengkak atau baru cedera'],{y:1315,size:32,bg:'rgba(16,43,101,.9)',w:600,end:b});
 return h+chipIlus(true);}

/* ---------- 10: shockwave, urut pasak, bekam ---------- */
function s10(t){const tb=158.45,tc=161.75;
 if(t<tb){let h=R(0,0,1080,1920,'#E8EDF5')+R(0,1180,1080,740,'#D2DBEA');
  h+=El(150,815,150,48,'#fff','filter="url(#sh)"')+limb([80,660],[360,850],190,110,C.skin)+limb([40,635],[200,740],240,200,C.pantD);
  h+=g(foot(0,0,2.4,{}),'transform="translate(390 865) rotate(8)"');
  const ox=Math.sin(t*5)*9;
  h+=El(246+ox*.5,962,46,24,'#BFE6FF','opacity=".92"');
  h+=g(R(-34,-200,68,170,'#3A4356',26)+R(-46,-44,92,40,'#AEB7C8',14)+Ci(0,0,22,'#6C768C'),`transform="translate(${240+ox} 978) rotate(140)"`);
  h+=limb([620,1400],[430,1190],170,130,C.blue)+limb([445,1205],[352+ox,1100],110,70,C.skinL)+hand(336+ox,1080,-130,1.15);
  h+=R(640,920,290,240,'#fff',28,'filter="url(#sh)"')+R(668,948,234,92,C.navy,12)+T(785,1005,'SHOCKWAVE',32,{fill:C.cream})+Ci(710,1095,28,C.blue)+Ci(800,1095,28,'#AEB7C8')+Ci(880,1095,16,'#4CAF50');
  h+=S(`M${369+ox} 1132 C480 1300 640 1280 700 1160`,'#3A4356',13);
  h+=card(t,149.2,['Sakit tumit berpanjangan?'],{y:275,size:54,end:W('10a','terapi')-.1});
  h+=card(t,W('10a','terapi')-.1,['Shockwave • Selepas penilaian'],{y:275,size:54,w:900,accent:C.yellow});
  h+=card(t,W('10a','kesesuaian')-.1,['Kesesuaian berbeza bagi setiap orang'],{y:1255,size:40,bg:'#fff',fg:C.navy});
  return h+chipIlus(true);}
 let h=R(0,0,1080,1920,'url(#navyg)')+T(508,330,'Servis lain di Bentong',62,{w:900})+line('M200 362 C340 384 660 384 820 362',ease(t,tb,.6),10);
 const bed=R(90,1000,840,60,'#E8EDF5',22)+R(140,1055,26,150,'#8695B3')+R(850,1055,26,150,'#8695B3');
 if(t<tc){const press=Math.sin((t-tb)*3.6)*14;
  h+=bed+El(215,975,80,30,'#fff')+g(head(0,0,.85,{}),'transform="translate(205 920) rotate(12)"');
  h+=P('M270 1000 C300 880 420 890 520 915 C640 930 760 935 890 985 L900 1000Z','#7FA68F')+S('M360 915 q40 40 20 80 M520 920 q40 30 30 78 M690 940 q30 20 30 55','#6A927B',5);
  const hy=860+press;h+=limb([405,610],[420,hy-60],105,66,C.skinL)+limb([385,570],[405,640],135,118,C.blue)+hand(428,hy,95,1.3)+limb([610,610],[560,hy-55],105,66,C.skinL)+limb([650,570],[612,640],135,118,C.blue)+hand(552,hy+6,85,1.3);
  h+=card(t,tb+.2,['Urut Pasak'],{y:1150,size:76,bg:C.yellow,fg:C.navy,w:900})+T(508,1335,'Sesi berlapik',38,{w:600});}
 else{h+=bed+El(215,975,80,30,'#fff')+g(head(0,0,.85,{}),'transform="translate(205 920) rotate(12)"');
  h+=limb([290,945],[640,950],130,100,C.skin)+limb([640,960],[890,975],105,80,'#7FA68F')+P('M560 1000 C600 880 720 930 900 975 L905 1000Z','#7FA68F');
  [[345,884],[440,886],[535,890]].forEach((c,i)=>{const p=back(prog(t,tc+.2+i*.3,.35));
   h+=g(El(0,4,34,14,C.skinL)+P('M-38 0 C-52 -40 -34 -86 0 -86 C34 -86 52 -40 38 0 Q0 12 -38 0Z','#D9F1FF','opacity=".72" stroke="#fff" stroke-width="6"')+Ci(0,-92,12,'#AEB7C8')+S('M-24 -56 q4 -18 18 -22','#fff',6),`transform="translate(${c[0]} ${c[1]}) scale(${p})"`);});
  h+=card(t,tc,['Bekam'],{y:1150,size:76,bg:C.yellow,fg:C.navy,w:900})+T(508,1335,'Cawan bersih',38,{w:600});}
 h+=T(508,460,'Bukan rawatan khusus plantar fasciitis • Bukan pakej wajib',28,{w:600,op:.9});
 return h+chipIlus();}

/* ---------- 11: ajakan ---------- */
function s11(t){
 if(t<169){let h=room(t,1180,0,1.2)+g(sitter(t,ease(t,165.4,1.5),0),'transform="translate(0 200)"');
  h+=card(t,165.25,['Simpan untuk pagi esok'],{y:300,size:68,bg:C.yellow,fg:C.navy,w:900});
  h+=g(P('M-30 -40 H30 V44 L0 20 L-30 44Z',C.navy),`transform="translate(880 ${245+Math.sin(t*4)*6}) scale(${back(prog(t,165.6,.4))})"`);
  return h+chipIlus(true);}
 const a=169;let h=R(0,0,1080,1920,'url(#navyg)');
 const k=out(prog(t,a,.45));
 let b=R(138,205,740,335,C.blue,34,'filter="url(#sh)"')+`<image href="../assets/logo.jpg" x="158" y="218" width="700" height="${700*307/740}" preserveAspectRatio="xMidYMid meet"/>`;
 h+=g(b,`opacity="${k}"`);
 h+=T(508,625,'TERAPI TOK WAN BENTONG',52,{w:900,op:k});
 h+=T(508,720,'WhatsApp',48,{w:700,fill:C.cream,op:prog(t,a+.2,.3)});
 h+=g(T(0,0,'010-939 1557',118,{w:900,fill:C.yellow,ls:0}),`transform="translate(508 842) scale(${lerp(.8,1,back(prog(t,a+.25,.4)))})"`);
 h+=line('M150 884 C330 908 690 908 866 884',ease(t,a+.6,.9),13);
 h+=T(508,958,'No. 92, Jalan Industri 2',36,{w:600,op:prog(t,a+.5,.3)})+T(508,1006,'Kawasan Perindustrian Bentong, Pahang',36,{w:600,op:prog(t,a+.5,.3)});
 const q=prog(t,W('11b','taip')-.2,.4);
 if(q>0){let m=R(100,1052,815,320,'#ECE5DD',30)+T(135,1102,'Contoh mesej (draf, belum dihantar)',30,{anchor:'start',fill:'#5B6272',w:600});
  m+=R(130,1130,640,210,'#fff',30)+T(165,1196,'Salam, saya nak tanya',48,{anchor:'start',fill:C.ink,w:600,ls:0})+T(165,1260,'pasal sakit tumit.',48,{anchor:'start',fill:C.ink,w:600,ls:0});
  const cx=165+tw('pasal sakit tumit.',48,600)+8;if(Math.floor(t*2)%2===0)m+=R(cx,1218,5,52,'#25D366');
  m+=Ci(842,1285,48,'#25D366')+P('M818 1262 L876 1285 L818 1308 L830 1285Z','#fff');h+=g(m,`opacity="${q}"`);}
 return h;}

/* ---------- pemacu ---------- */
const FN=[s1,s2,s3,s4,s5,s6,s7,s8,s9,s10,s11];
const PUSH=[0,1,6,7]; // zum perlahan hanya pada babak bukan demonstrasi
function frame(t){let i=SCENES.findIndex(s=>t>=s[0]&&t<s[1]);if(i<0)i=10;const[a,b]=SCENES[i];
 let art=FN[i](t);
 const enter=i>0?prog(t,a,.3):1;let z=lerp(1.06,1,out(enter));
 if(PUSH.includes(i)&&i!==0)z*=1+.02*prog(t,a,b-a);
 if(z!==1)art=g(art,`transform="translate(508 900) scale(${z}) translate(-508 -900)"`);
 // sapuan garis kuning pada setiap potongan
 let wipe='';if(i>0&&t<a+.3){const p=(t-a)/.3;wipe=R(-20+p*1120,0,26*(1-p),1920,C.yellow);}
 return DEFS+R(0,0,1080,1920,C.navy)+art+wipe+subtitle(t);}
window.seek=t=>{document.getElementById('s').innerHTML=frame(t);};
window.ready=(async()=>{await Promise.all([400,600,700,800,900].map(w=>document.fonts.load(w+' 40px T')));await document.fonts.ready;
 await Promise.all(['../assets/logo.jpg','../assets/signboard-bentong.jpg'].map(u=>{const i=new Image();i.src=u;return i.decode();}));return true;})();
if(!navigator.webdriver){window.ready.then(()=>{const q=+new URLSearchParams(location.search).get('t')||0;const t0=performance.now()-q*1000;const loop=()=>{seek(((performance.now()-t0)/1000)%180);requestAnimationFrame(loop)};loop();});}
