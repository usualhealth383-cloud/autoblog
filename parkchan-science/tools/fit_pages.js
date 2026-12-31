// 본책 개념 쪽: 본문 끝과 「바로바로 체크」 점선 사이가 2 mm 보다 좁은 쪽을 찾아 간격을 필요한 만큼만 조인다(t1 → t3).
// 2026-12-31: qa_check 는 이 겹침을 잡지 못한다(본문이 점선을 넘어도 PASS). 사용: node tools/fit_pages.js [--check]
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
const ROOT=path.resolve(__dirname,'..');const CHECK=process.argv.includes('--check');const MIN=2;
const CSS=`
  /* 빠듯한 쪽 간격 조임(tools/fit_pages.js) */
  .cols.t1 .main figure{ margin:2.6mm 0; } .cols.t1 .expoint, .cols.t1 .saem{ margin:2.8mm 0; } .cols.t1 .gist{ margin:3mm 0; }
  .cols.t2 .main figure{ margin:2mm 0; } .cols.t2 .expoint, .cols.t2 .saem{ margin:2mm 0; } .cols.t2 .gist{ margin:2.4mm 0; } .cols.t2 p.body{ line-height:1.84; margin-bottom:2.8mm; }
  .cols.t3 .main figure{ margin:1.6mm 0; } .cols.t3 .expoint, .cols.t3 .saem{ margin:1.6mm 0; } .cols.t3 .gist{ margin:2mm 0; padding:2.2mm 1.8mm 2mm; } .cols.t3 p.body{ line-height:1.76; margin-bottom:2.2mm; }
`;
(async()=>{const b=await chromium.launch();const files=[];
for(const bk of ['book','book2'])for(const d of fs.readdirSync(path.join(ROOT,bk)).filter(x=>/^chapter-/.test(x)))files.push(path.join(ROOT,bk,d,'chapter.html'));
let left=0;const one=async f=>{const p=await b.newPage({viewport:{width:1000,height:1200}});await p.goto('file://'+f);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(250);
 const r=await p.evaluate(([css,min,check])=>{const st=document.createElement('style');st.textContent=css;if(!check)document.head.appendChild(st);const mm=96/25.4;
  const gap=pg=>{const m=pg.querySelector('.main'),q=pg.querySelector('.quickcheck');if(!m||!q)return null;let e=0;[...m.children].forEach(c=>e=Math.max(e,c.getBoundingClientRect().bottom));return (q.getBoundingClientRect().top-e)/mm};
  return [...document.querySelectorAll('.cols')].map((c,k)=>{const pg=c.closest('.page');const no=[...document.querySelectorAll('.page')].indexOf(pg)+1;const had=(c.className.match(/t\d/)||[''])[0];
   let g=gap(pg);if(g===null)return null;const g0=g;let lv=had;if(!check)for(const t of ['t1','t2','t3']){if(g>=min)break;if(had&&t<=had)continue;c.classList.remove('t1','t2','t3');c.classList.add(t);lv=t;g=gap(pg)}
   return {k,no,g0:+g0.toFixed(1),g:+g.toFixed(1),lv,had}}).filter(Boolean)},[CSS,MIN,CHECK]);
 await p.close();const n=path.relative(ROOT,f).split('/')[0]+'/'+path.basename(path.dirname(f)).slice(8);
 for(const x of r)if(x.g<MIN){left++;console.log('좁음',n,x.no+'쪽',x.g0,'→',x.g)}else if(x.lv!==x.had)console.log('맞춤',n,x.no+'쪽',x.g0,'→',x.g,x.lv);
 if(!CHECK&&r.some(x=>x.lv!==x.had)){let s=fs.readFileSync(f,'utf8'),i=-1;const m=new Map(r.map(x=>[x.k,x]));
  s=s.replace(/<div class="cols(?: t\d)?"/g,a=>{i++;const x=m.get(i);return x&&x.lv?`<div class="cols ${x.lv}"`:a});
  if(!s.includes('빠듯한 쪽 간격 조임'))s=s.replace('</style>',CSS.trimEnd()+'\n</style>');fs.writeFileSync(f,s)}};
for(let i=0;i<files.length;i+=6)await Promise.all(files.slice(i,i+6).map(one));
console.log('남은 좁은 쪽',left);await b.close()})()
