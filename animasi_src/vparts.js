function titleBar(num,title,lt){
  const p=eo(lin(lt,0.05,0.55)); const w=title.length*33+170;
  return `<g transform="translate(${-w+(w+60)*p},205)"><rect width="${w}" height="96" rx="18" fill="${C.navy}" filter="url(#sh)"/><rect x="${w-18}" width="18" height="96" fill="${C.gold}" rx="4"/>
   <circle cx="58" cy="48" r="32" fill="${C.gold}"/><text x="58" y="62" text-anchor="middle" font-size="40" font-weight="900" fill="${C.navy}">${num}</text>
   <text x="110" y="64" font-size="48" font-weight="800" fill="#fff" letter-spacing="1">${esc(title)}</text></g>`;
}
function header(){
  return `<g opacity=".95"><image href="${JATA}" x="60" y="92" width="110" height="82"/><text x="184" y="128" font-size="28" font-weight="800" fill="${C.navy}" letter-spacing="2">JPN NEGERI JOHOR</text><text x="184" y="162" font-size="24" font-weight="600" fill="${C.gold2}" letter-spacing="1">Panduan Kad Pengenalan</text></g>`;
}
function contentBg(t){
  let s=`<rect width="${W}" height="${H}" fill="${C.cream}"/>`;
  s+=`<circle cx="${960+Math.sin(t*.4)*20}" cy="1700" r="380" fill="${C.gold}" opacity=".10"/><circle cx="${90+Math.cos(t*.3)*20}" cy="200" r="240" fill="${C.navy}" opacity=".05"/>`;
  s+=`<rect width="${W}" height="${H}" fill="url(#dots)"/>`;
  return s+header();
}
const CS=0.85;
function cardV(y,cw,kind,lines,p){ return `<g transform="translate(70,${1075+(y-250)*CS}) scale(${CS})">${card(0,0,940/CS,kind,lines,p)}</g>`; }
const AMIR={skin:'#c98b5e',hairColor:'#1c1512',shirt:'collar',shirtColor:'#1d3466',mouth:'smile',seed:0.3};
const P=(base,over)=>Object.assign({},base,over);
const VF={x:70,y:335,w:940,h:540}; const BX=VF.x+VF.w/2, BY=VF.y+215, BS=1.18;
const SUBY={intro:1450,datang:1620};
