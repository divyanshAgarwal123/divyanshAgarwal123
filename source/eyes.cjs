// Ink cels drawn in the portrait's original coordinate system. Both upper
// lashes move over the pupils while the lower lid lifts only on full closure.
const keyPoses = [
  ['M424 447 C450 425 520 422 559 443','M652 444 C682 429 732 425 783 455'],
  ['M424 447 C457 441 515 441 559 443','M652 444 C690 443 740 444 783 455'],
  ['M424 447 C461 451 512 459 559 443','M652 444 C688 458 736 458 783 455'],
  ['M424 447 C460 469 518 463 559 443','M652 444 C692 470 742 468 783 455']
]
// Additional in-between drawings follow the curved lash line, preserving the
// corners of each eye. No part of the original portrait is stretched.
const poses=[]
for(let i=0;i<keyPoses.length-1;i++){
  const from=keyPoses[i], to=keyPoses[i+1]
  poses.push(from,from.map((curve,j)=>{
    const other=to[j].match(/\d+/g)
    let k=0
    return curve.replace(/\d+/g,n=>(Number(n)+Number(other[k++]))/2)
  }))
}
poses.push(keyPoses[keyPoses.length-1])
const upper=[
  ' C533 399 464 407 424 447 Z',
  ' C747 407 681 405 652 444 Z'
]
const closure=[
  'M428 447Q495 470 559 443Q540 456 519 466Q481 472 428 451Z',
  'M652 444Q726 474 782 454Q752 468 718 469Q683 466 652 444Z'
]
const fold=[
  'M430 438Q485 400 546 429Q486 407 430 438',
  'M660 432Q716 405 775 444Q712 410 660 432'
]
function eye(lash,i,step) {
  const lid=lash+upper[i]
  const skin=i?'#fa714c':'#ff985e'
  const under=step===poses.length-1?closure[i]:''
  return `<path fill="${skin}" d="${lid} ${under}"/>
  <path fill="url(#lidInk)" d="${lid} ${under}"/>
  <path fill="#651c24" d="${fold[i]}"/>
  <path d="${lash}" stroke="#170e13" stroke-width="${step===poses.length-1?11:9}" stroke-linecap="round" fill="none"/>`
}
const markup=`<defs>
<pattern id="lidInk" width="9" height="9" patternTransform="rotate(37)" patternUnits="userSpaceOnUse"><circle cx="4" cy="4" r="1.86" fill="#451820"/></pattern>
</defs>
<g id="expression" transform="translate(745 15) scale(${445/1254})">
${poses.map((eyes,i)=>'<g class="eyelids lid'+i+'" opacity="0">'+eyes.map((lash,j)=>eye(lash,j,i)).join('')+'</g>').join('')}
</g>`
// Lift a little more slowly than the lids fall. The staggered rhythm repeats
// independently of the six-second commit panels. No animation means open eyes.
const duration=16000
const timeline=[[0,-1]]
for (const start of [1290,5150,9970,13040]){
  for(const [ms,cel] of [[0,0],[17,1],[32,2],[46,3],[60,4],[77,5],[98,6],[157,5],[184,4],[207,3],[228,2],[250,1],[276,0],[307,-1]])
    timeline.push([start+ms,cel])
}
const css=poses.map((_,i)=>{
  const track=timeline.map(([ms,step])=>`${ms*100/duration}%{opacity:${step===i?1:0}}`).join('')
  return `.lid${i}{animation:inkBlink${i} ${duration}ms steps(1,end) infinite}@keyframes inkBlink${i}{${track}100%{opacity:0}}`
}).join('\n')
module.exports={markup,css}
