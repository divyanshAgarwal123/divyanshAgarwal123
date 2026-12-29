// Original vector lettering and panel layout. Called by draw.py with the public activity panel on stdin.
const fs = require('node:fs')
const path = require('node:path')
const assets = path.resolve(__dirname,'../assets')
const eyes = require('./eyes.cjs')
if (process.stdin.isTTY) throw Error('Use python3 -B source/draw.py to build the full illustrated cover.')
const activity=fs.readFileSync(0, 'utf8')
if (!activity.includes('id="speech"')) throw Error('Missing activity and commit balloon.')
const photo = fs.readFileSync(path.join(assets, 'portrait.png')).toString('base64')
const K='#121c30', Y='#ffdc65', B='#2287b7', R='#ed5265', P='#fffcef', G='#32b8a5'

// Display alphabet in 100-unit caps. Slant, bounce and tracking are set separately.
const alphabet={
 D:[67,'M2 1L31 0Q67 -1 67 45Q69 99 28 100H0Z M26 20L25 80Q42 80 42 47Q43 18 26 20Z'],
 I:[31,'M2 0H31L27 100H0Z'],
 V:[70,'M0 -1H27L34 71L47 0H71L48 100L16 101Z'],
 Y:[73,'M0 0L28 -1L38 37L51 0H74L48 61L47 100H19L23 60Z'],
 A:[74,'M0 101L21 0L56 -1L74 100H47L45 83L28 84L25 100Z M30 63H43L38 22Z'],
 N:[71,'M1 2L26 0L47 53L45 -1H71L68 100L44 101L23 49L25 100H0Z'],
 S:[65,'M64 32L40 33Q43 17 33 17Q25 17 25 26C25 40 65 43 64 71Q63 103 31 102Q-3 102 1 67L25 65Q23 85 33 83Q41 82 39 73C38 60 0 56 1 29Q1 -2 34 -2Q65 -3 64 32Z'],
 H:[70,'M0 1L26 0L25 38L44 37L45 0L71 -1L68 100H42L43 59L24 60L23 101H-1Z'],
 G:[69,'M68 34L43 36Q44 16 35 17Q24 16 25 52Q24 85 35 82Q45 82 44 63H32L34 45L68 44L66 99L51 100L49 93Q43 102 28 102Q-2 102 0 49Q0 -2 36 -2Q69 -2 68 34Z'],
 R:[69,'M1 0H37Q68 -1 67 27Q67 49 53 54L70 99L42 101L29 62H25L24 100H0Z M26 18L25 44Q42 46 42 30Q42 17 26 18Z'],
 W:[96,'M0 1L26 0L28 61L42 1H60L66 61L74 0H97L77 99L53 101L46 54L35 101L10 100Z'],
 L:[56,'M3 0H30L26 79L57 77L55 99L0 101Z']
}
function type(name,width,offsets,spacing) {
  let x=0
  let chars=Array.from(name,(c,i)=>{
    const [w,d]=alphabet[c]
    if (i) x+=({YA:-21,WA:-12,IV:-1,VY:-5,NS:1,RW:-4})[name.slice(i-1,i+1)]||0
    const g='<path transform="translate('+x+' '+offsets[i]+')" d="'+d+'"/>'
    x+=w+spacing
    return g
  })
  return '<g fill-rule="evenodd" transform="scale('+(width/(x-spacing))+' 1)">'+chars.join('')+'</g>'
}
function dot(id,step,r,fill){
  return '<pattern id="'+id+'" patternUnits="userSpaceOnUse" width="'+step+'" height="'+step+'" patternTransform="rotate(35)"><circle r="'+r+'" cx="'+step/2+'" cy="'+step/2+'" fill="'+fill+'"/></pattern>'
}
function rays(x,y,n,fill,inner,outer,taper=0.38){
  let d=''
  for(let i=0;i<n;i++){
    const a=i*Math.PI*2/n, b=a+Math.PI*2/n*taper, m=(a+b)/2
    const xy=(r,t)=>[Math.round(x+r*Math.cos(t)),Math.round(y+r*Math.sin(t))].join(' ')
    d+='M'+xy(inner,m)+'L'+xy(outer,a)+' '+xy(outer,b)+'Z'
  }
  return '<path fill="'+fill+'" d="'+d+'"/>'
}
const bolt='M0 0H39L22 35L43 31L-2 100L9 53L-12 58Z'
function stamp(x,y,angle,size,d,fill,cls){
 return '<g transform="translate('+x+' '+y+') rotate('+angle+') scale('+size+')"><g class="'+cls+'" stroke="'+K+'" stroke-width="5" stroke-linejoin="round"><path transform="translate(-3 4)" fill="'+K+'" d="'+d+'"/><path fill="'+fill+'" d="'+d+'"/></g></g>'
}
const artwork = `<svg class="masthead" width="1200" height="700" viewBox="0 0 1200 700" xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" role="img" aria-labelledby="popTitle popDesc">
<title id="popTitle">Divyansh Agarwal</title>
<desc id="popDesc">Hand-lettered type on a blue halftone backdrop. Divyansh blinks and shares recent public commits in a speech balloon next to the Pune contribution skyline.</desc>
<defs>
  ${dot('blueDots',9,2.1,'#0b375d')}${dot('goldDots',9,2.1,'#ce6d47')}${dot('seaDots',9,2.2,'#126673')}
  <clipPath id="leftPane"><path d="M0 0H789L691 410H0Z"/></clipPath>
  <clipPath id="rightPane"><path d="M805 0H1200V410H707Z"/></clipPath>
  <g id="namePaths" stroke-linejoin="round">
    <g transform="translate(0 0) skewX(-8)">${type('DIVYANSH',587,[3,2,0,-1,1,2,-1,-1],6)}</g>
    <g transform="translate(2 109) skewX(-8)">${type('AGARWAL',585,[-2,1,-1,-2,0,1,2],6)}</g>
  </g>
</defs>
<style>
@media(prefers-reduced-motion:no-preference){
  ${eyes.css}
  .popFlash {animation:popFlash 7.6s ease-in-out infinite;transform-origin:14px 42px}
  @keyframes popFlash{0%,100%{transform:translateY(0) rotate(-2deg)}50%{transform:translateY(-5px) rotate(2deg)}}
  .popStreaks{animation:zoomInk 19s ease-in-out infinite;transform-origin:956px 219px}
  @keyframes zoomInk{0%,100%{transform:rotate(-2deg)}50%{transform:rotate(3deg)}}
  .popLogo{animation:letterIn 1.1s cubic-bezier(.22,.7,.28,1) both;transform-origin:366px 203px}
  @keyframes letterIn{0%{transform:translateY(10px) scale(.98)}100%{transform:translateY(0) scale(1)}}
}
</style>
<path fill="${P}" d="M0 0H1200V410H0Z"/>
<g clip-path="url(#leftPane)">
  <path fill="${B}" d="M0 0H800V410H0Z"/>
  <path fill="url(#blueDots)" opacity=".62" d="M0 0H800V410H0Z"/>
  <path fill="#115e91" d="M0 0H700L0 109ZM0 408L786 288V410H0Z"/>
  <path fill="#7bcbe1" opacity=".52" d="M0 129L423 48L0 115ZM0 100L242 53L0 92ZM492 344L740 308V315ZM532 355L740 329V335Z"/>
  <path fill="${P}" d="M0 385L374 342L0 394ZM0 367L218 345L0 371Z" opacity=".68"/>
</g>
<g clip-path="url(#rightPane)">
  <path fill="${G}" d="M675 0H1200V410H675Z"/>
  <path fill="url(#seaDots)" opacity=".62" d="M675 0H1200V410H675Z"/>
  <circle fill="${Y}" cx="967" cy="216" r="201"/>
  <g class="popStreaks" opacity=".19">${rays(956,219,19,'#ffbb29',10,390,.43)}</g>
  <circle fill="url(#goldDots)" opacity=".34" cx="967" cy="216" r="201"/>
  <path d="M1070 410L1200 234V410Z" fill="${R}"/>
</g>
<path stroke="${K}" stroke-width="4" d="M789 -2L690 412M806 -2L707 412"/>
<g class="popLogo">
  <g transform="translate(68 100) rotate(-4) skewX(-2) scale(1.04 1.12)" stroke-linejoin="round">
    <use xlink:href="#namePaths" x="-4" y="12" fill="${K}" stroke="${K}" stroke-width="10"/>
    <use xlink:href="#namePaths" x="-2" y="8" fill="${R}" stroke="${K}" stroke-width="10"/>
    <use xlink:href="#namePaths" x="-2" y="8" fill="${R}" stroke="${R}" stroke-width="3"/>
    <use xlink:href="#namePaths" fill="${Y}" stroke="${K}" stroke-width="7" paint-order="stroke fill"/>
    <use xlink:href="#namePaths" fill="${Y}"/>
  </g>
</g>
<image x="745" y="15" width="445" height="445" xlink:href="data:image/png;base64,${photo}"/>
${eyes.markup}
${stamp(788,87,13,.90,bolt,P,'popFlash')}
<path fill="none" stroke="${K}" stroke-width="10" d="M0 0H1200V410H0Z"/>
${activity}
</svg>`
fs.writeFileSync(path.join(assets,'cover.svg'),artwork)
