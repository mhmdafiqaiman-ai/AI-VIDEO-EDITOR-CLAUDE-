intro(t,lt,s){
  let g=`<defs><radialGradient id="ig" cx="50%" cy="35%" r="80%"><stop offset="0" stop-color="#2a4a8a"/><stop offset="1" stop-color="${C.navy2}"/></radialGradient></defs><rect width="${W}" height="${H}" fill="url(#ig)"/>`;
  let rays='';for(let i=0;i<18;i++){rays+=`<path d="M 0 0 L ${Math.cos(i/18*Math.PI*2)*2000} ${Math.sin(i/18*Math.PI*2)*2000} L ${Math.cos((i+.45)/18*Math.PI*2)*2000} ${Math.sin((i+.45)/18*Math.PI*2)*2000} Z" fill="${C.gold}"/>`;}
  g+=`<g transform="translate(540,560) rotate(${lt*6})" opacity="${.07*fade(lt,0,.6)}">${rays}</g>`;
  g+=`<rect y="0" width="${W}" height="16" fill="${C.red}"/><rect y="16" width="${W}" height="9" fill="${C.gold}"/>`;
  const jp=pop(lt,0.15,0.7);
  g+=`<g transform="translate(540,540) scale(${jp})"><image href="${JATA}" x="-330" y="-247" width="660" height="494"/></g>`;
  g+=`<text x="540" y="890" text-anchor="middle" font-size="31" font-weight="800" letter-spacing="5" fill="${C.gold}" opacity="${fade(lt,0.6)}">PANDUAN PEMOHON KAD PENGENALAN</text>`;
  const tp=pop(lt,0.8,0.5);
  g+=`<g transform="translate(540,1085) scale(${tp})"><rect x="-470" y="-140" width="940" height="280" rx="34" fill="${C.gold}" filter="url(#sh)"/>
     <text y="-20" text-anchor="middle" font-size="104" font-weight="900" fill="${C.navy2}">TATACARA</text>
     <text y="92" text-anchor="middle" font-size="80" font-weight="900" fill="${C.navy2}">PENGAMBILAN GAMBAR</text></g>`;
  g+=`<text x="540" y="1310" text-anchor="middle" font-size="36" font-weight="600" fill="#fff" opacity="${fade(lt,1.1)}">Jabatan Pendaftaran Negara</text>`;
  g+=`<text x="540" y="1360" text-anchor="middle" font-size="36" font-weight="600" fill="#fff" opacity="${fade(lt,1.2)}">Negeri Johor</text>`;
  for(let i=0;i<7;i++){const a=(lt*1.5+i*0.9)%2; const x=[120,950,180,900,140,960,540][i], y=[260,300,700,760,1560,1600,180][i]; const sz=a<1?Math.sin(a*Math.PI)*22:0;
    g+=`<path transform="translate(${x},${y})" d="M 0 ${-sz} L ${sz*.25} ${-sz*.25} L ${sz} 0 L ${sz*.25} ${sz*.25} L 0 ${sz} L ${-sz*.25} ${sz*.25} L ${-sz} 0 L ${-sz*.25} ${-sz*.25} Z" fill="#fff" opacity=".8"/>`;}
  return g;
},
datang(t,lt,s){
  const ev=s.ev; let g=`<rect width="${W}" height="${H}" fill="#f3ede0"/>`;
  const FL=1240;
  g+=`<rect y="${FL}" width="${W}" height="${H-FL}" fill="#d9cdb6"/>`;
  for(let i=0;i<10;i++) g+=`<line x1="${i*150-100}" y1="${FL}" x2="${i*260-700}" y2="${H}" stroke="#c9bb9f" stroke-width="3"/>`;
  g+=`<line x1="0" y1="${FL+200}" x2="${W}" y2="${FL+200}" stroke="#c9bb9f" stroke-width="3"/><rect y="${FL-40}" width="${W}" height="40" fill="#cfc2a8"/>`;
  for(let i=0;i<2;i++) g+=`<rect x="${70+i*250}" y="420" width="200" height="320" rx="12" fill="#cfe3f5" stroke="#fff" stroke-width="12"/><line x1="${170+i*250}" y1="420" x2="${170+i*250}" y2="740" stroke="#fff" stroke-width="8"/>`;
  g+=`<rect x="140" y="170" width="800" height="130" rx="18" fill="${C.navy}" filter="url(#sh)"/><rect x="140" y="276" width="800" height="24" fill="${C.gold}"/><text x="540" y="255" text-anchor="middle" font-size="56" font-weight="900" fill="#fff" letter-spacing="3">KAUNTER PENDAFTARAN</text>`;
  g+=bust(800,830,0.8,{skin:'#d4a07a',headwear:'tudung',tudungColor:'#22325e',shirt:'uniform',shirtColor:'#2e4374',mouth:'smile',female:true,seed:1.1},t);
  g+=`<rect x="560" y="940" width="560" height="310" rx="10" fill="${C.navy}"/><rect x="540" y="915" width="580" height="38" rx="8" fill="#f8f8f8"/><rect x="560" y="1090" width="560" height="14" fill="${C.gold}"/>`;
  g+=`<g transform="translate(640,875)"><rect x="-55" y="-45" width="110" height="80" rx="12" fill="#222"/><circle r="26" fill="#444" stroke="#888" stroke-width="5"/><circle r="10" fill="#6aa9ff"/><rect x="20" y="-60" width="26" height="16" rx="4" fill="#222"/></g>`;
  const arrive=s.vo_start+1.6; const wp=eio(lin(t,s.start,arrive)); const ax=-300+(560)*wp; const walking=t<arrive;
  g+=`<ellipse cx="${ax}" cy="1555" rx="150" ry="24" fill="#000" opacity=".12"/>`;
  g+=walker(ax,985,0.8,P(AMIR,{mouth:walking?'smile':'grin'}),t,walking);
  const np=pop(t,ev.name,0.45);
  if(np>0) g+=`<g transform="translate(${ax},780) scale(${np})"><rect x="-110" y="-46" width="220" height="80" rx="40" fill="${C.gold}" filter="url(#sh)"/><text y="12" text-anchor="middle" font-size="44" font-weight="900" fill="${C.navy}">Amir</text></g>`;
  const bp=pop(t,ev.bubble,0.45);
  if(bp>0) g+=`<g transform="translate(700,560) scale(${bp})" filter="url(#sh)"><rect x="-300" y="-95" width="600" height="160" rx="50" fill="#fff"/><path d="M 60 60 L 110 120 L 10 62 Z" fill="#fff"/><text y="-18" text-anchor="middle" font-size="44" font-weight="800" fill="${C.ink}">Silakan,</text><text y="38" text-anchor="middle" font-size="44" font-weight="800" fill="${C.ink}">ikut panduan ya!</text></g>`;
  return g;
},
tudung(t,lt,s){
  const ev=s.ev; let g=contentBg(t)+titleBar(4,'TUDUNG / PENUTUP KEPALA',lt);
  const A={x:60,y:335,w:470,h:540}, B={x:550,y:335,w:470,h:540};
  const ap=eo(lin(lt,0.2,0.7));
  let ia=`<g opacity="${ap}" transform="translate(0,${(1-ap)*60})">${bust(A.x+A.w/2,A.y+260,0.82,{skin:'#d9a27a',headwear:'tudung',tudungColor:'#1f2c55',shirt:'plain',shirtColor:'#6b2140',mouth:'smile',female:true,seed:0.7},t)}</g>`;
  ia+=`<g opacity="${ap}"><rect x="${A.x+24}" y="${A.y+96}" width="130" height="48" rx="24" fill="${C.navy}"/><text x="${A.x+89}" y="${A.y+129}" text-anchor="middle" font-size="28" font-weight="800" fill="#fff">Aina</text></g>`;
  ia+=badge(A.x+A.w-70,A.y+80,44,'ok',pop(t,ev.ok1));
  ia+=tag(A.x+A.w/2,A.y+A.h-75,'ok','DIBENARKAN','Tudung, muka jelas',pop(t,ev.ok1+0.15));
  g+=viewfinder('vfta',A.x,A.y,A.w,A.h,ia,t);
  const bp=eo(lin(t,ev.x1-0.6,ev.x1-0.1));
  const fixed=t>=ev.fix+0.12;
  let ib=`<g opacity="${bp}" transform="translate(0,${(1-bp)*60})">${bust(B.x+B.w/2,B.y+290,0.8,P(AMIR,{headwear:fixed?'songkok':'kopiah',mouth:fixed?'grin':(t>=ev.x1?'o':'smile')}),t)}</g>`;
  if(bp>0) ib+=`<g opacity="${bp}"><rect x="${B.x+24}" y="${B.y+96}" width="130" height="48" rx="24" fill="${C.navy}"/><text x="${B.x+89}" y="${B.y+129}" text-anchor="middle" font-size="28" font-weight="800" fill="#fff">Amir</text></g>`;
  if(!fixed){ ib+=badge(B.x+B.w-70,B.y+80,44,'no',pop(t,ev.x1)); ib+=tag(B.x+B.w/2,B.y+B.h-75,'no','TIDAK','Kopiah bercorak',pop(t,ev.x1+0.15)); }
  else { ib+=badge(B.x+B.w-70,B.y+80,44,'ok',pop(t,ev.fix+0.3)); ib+=tag(B.x+B.w/2,B.y+B.h-75,'ok','DIBENARKAN','Songkok gelap',pop(t,ev.fix+0.4)); }
  ib+=sparkles(B.x+B.w/2,B.y+260,t,ev.fix-0.1,12,200);
  g+=viewfinder('vftb',B.x,B.y,B.w,B.h,ib,t);
  g+=cardV(250,0,'ok',['Tudung hanya untuk','wanita beragama Islam'],lin(t,ev.ok1,ev.ok1+0.45));
  g+=cardV(405,0,'info',['Lelaki Sikh memakai turban','Wanita Sikh boleh tutup rambut'],lin(t,ev.ok1+0.9,ev.ok1+1.35));
  g+=cardV(560,0,'no',['Kopiah / songkok bercorak'],lin(t,ev.x1,ev.x1+0.45));
  g+=cardV(685,0,'ok',['Songkok / kopiah gelap','Dan tidak bercorak'],lin(t,ev.fix,ev.fix+0.45));
  return g;
},
siap(t,lt,s){
  const ev=s.ev; let g=contentBg(t);
  const shot=t>=ev.flash+0.08;
  const o=P(AMIR,{mouth:'grin'});
  if(!shot){
    g+=viewfinder('vfs',VF.x,VF.y,VF.w,VF.h,bust(BX,BY+40,BS,o,t),t);
    g+=`<text x="540" y="280" text-anchor="middle" font-size="56" font-weight="900" fill="${C.navy}">Senyum... 3, 2, 1!</text>`;
  } else {
    const p=eo(lin(t,ev.flash+0.1,ev.flash+0.9));
    const rot=-4*p, sc=0.66-0.05*p;
    g+=`<g transform="translate(540,${VF.y+VF.h/2+10}) rotate(${rot}) scale(${sc})"><rect x="-370" y="-400" width="740" height="840" rx="10" fill="#fff" filter="url(#sh)"/>
      <clipPath id="pol"><rect x="-330" y="-360" width="660" height="660"/></clipPath><rect x="-330" y="-360" width="660" height="660" fill="${C.sky}"/>
      <g clip-path="url(#pol)">${bust(0,-60,1.12,o,t)}</g>
      <text x="0" y="388" text-anchor="middle" font-size="44" font-weight="800" fill="${C.navy}" font-style="italic">Gambar Amir</text></g>`;
    const sp=pop(t,ev.flash+0.7,0.45);
    if(sp>0) g+=`<g transform="translate(760,${VF.y+VF.h-110}) rotate(-12) scale(${(2-sp)*0.8})" opacity="${clamp(sp)}"><rect x="-210" y="-55" width="420" height="110" rx="14" fill="#fff" fill-opacity=".85" stroke="${C.green}" stroke-width="9"/><text y="22" text-anchor="middle" font-size="58" font-weight="900" fill="${C.green}" letter-spacing="4">LULUS ✓</text></g>`;
  }
  const hp=eo(lin(t,ev.r1-0.5,ev.r1));
  g+=`<g opacity="${hp}" transform="translate(0,${(1-hp)*40})"><rect x="70" y="1060" width="940" height="100" rx="22" fill="${C.navy}"/><path d="M 130 1140 L 162 1084 L 194 1140 Z" fill="${C.gold}"/><text x="162" y="1134" text-anchor="middle" font-size="36" font-weight="900" fill="${C.navy}">!</text><text x="220" y="1128" font-size="46" font-weight="900" fill="${C.gold}" letter-spacing="2">PERINGATAN RINGKAS</text></g>`;
  const cy0=1180, gap=118;
  const rc=(i,txt,tt)=>`<g transform="translate(70,${cy0+i*gap}) scale(${CS})">${card(0,0,940/CS,'ok',[txt],lin(t,tt,tt+0.45))}</g>`;
  g+=rc(0,'Wajah mesti jelas',ev.r1)+rc(1,'Pakaian kemas dan sopan',ev.r2)+rc(2,'Elakkan aksesori berlebihan',ev.r3)+rc(3,'Imej ikut jantina asal',ev.r4);
  const fl=lin(t,ev.flash,ev.flash+0.55); if(fl>0&&fl<1) g+=`<rect width="${W}" height="${H}" fill="#fff" opacity="${fl<0.12?fl/0.12:1-(fl-0.12)/0.88}"/>`;
  return g;
},
outro(t,lt,s){
  let g=`<defs><radialGradient id="og" cx="50%" cy="30%" r="85%"><stop offset="0" stop-color="#2a4a8a"/><stop offset="1" stop-color="${C.navy2}"/></radialGradient></defs><rect width="${W}" height="${H}" fill="url(#og)"/>`;
  g+=`<rect y="${H-26}" width="${W}" height="9" fill="${C.gold}"/><rect y="${H-17}" width="${W}" height="17" fill="${C.red}"/>`;
  const jp=pop(lt,0.1,0.6);
  g+=`<g transform="translate(540,520) scale(${jp})"><image href="${JATA}" x="-260" y="-195" width="520" height="390"/></g>`;
  const a=fade(lt,0.5), b=fade(lt,0.8), c=fade(lt,1.1);
  g+=`<g opacity="${a}"><line x1="90" y1="826" x2="230" y2="826" stroke="${C.gold}" stroke-width="4"/><line x1="850" y1="826" x2="990" y2="826" stroke="${C.gold}" stroke-width="4"/>
     <text x="540" y="840" text-anchor="middle" font-size="36" font-weight="800" letter-spacing="4" fill="${C.gold}">BAHAGIAN KAD PENGENALAN</text>
     <text x="540" y="930" text-anchor="middle" font-size="54" font-weight="900" letter-spacing="2" fill="#fff">JABATAN PENDAFTARAN</text>
     <text x="540" y="995" text-anchor="middle" font-size="54" font-weight="900" letter-spacing="2" fill="#fff">NEGARA NEGERI JOHOR</text></g>`;
  const item=(y,ic,txt)=>`<g transform="translate(150,${y})"><circle r="42" fill="#fff"/><text y="14" text-anchor="middle" font-size="42" font-family="DejaVu Sans" fill="${C.navy}">${ic}</text><text x="70" y="15" font-size="42" font-weight="700" fill="#fff">${txt}</text></g>`;
  g+=`<g opacity="${b}">${item(1130,'☎','07 234 1690 / 07 234 1691')}${item(1240,'@','jpnjohor.official')}${item(1350,'✉','pppjb@jpn.gov.my')}</g>`;
  g+=`<g opacity="${c}" font-size="28" font-style="italic" fill="#c9d4ea" text-anchor="middle"><text x="540" y="1480">Rujukan: Peraturan 2, PPN 1990</text><text x="540" y="1520">&amp; Arahan Jabatan Bil. 10/2018</text></g>`;
  return g;
},
