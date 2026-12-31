// 본책 개념 쪽: 본문 끝과 「바로바로 체크」 점선 사이가 2 mm 보다 좁은 쪽을 찾아 간격을 필요한 만큼만 조인다(t1 → t3).
// 2026-12-31: qa_check 는 이 겹침을 잡지 못한다(본문이 점선을 넘어도 PASS). 사용: node tools/fit_pages.js [--check]
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
const ROOT=path.resolve(__dirname,'..');const CHECK=process.argv.includes('--check');const MIN=2;
const CSS=`
  /* 빠듯한 쪽 간격 조임(tools/fit_pages.js) */
  .cols.t1 .main figure{ margin:2.6mm 0; } .cols.t1 .expoint, .cols.t1 .saem{ margin:2.8mm 0; } .cols.t1 .gist{ margin:3mm 0; }
  .cols.t2 .main figure{ margin:2mm 0; } .cols.t2 .expoint, .cols.t2 .saem{ margin:2mm 0; } .cols.t2 .gist{ margin:2.4mm 0; } .cols.t2 p.body{ line-height:1.84; margin-bottom:2.8mm; }
  .cols.t3 .main figure{ margin:1.6mm 0; } .cols.t3 .expoint, .cols.t3 .saem{ margin:1.6mm 0; } .cols.t3 .gist{ margin:2mm 0; padding:2.2mm 1.8mm 2mm; } .cols.t3 p.body{ line-height:1.76; margin-bottom:2.2mm; }

  .runhead.t1 ~ .plus-sec .pkey{ margin:1.2mm 0 2mm; } .runhead.t1 ~ .plus-sec h3.psec{ margin:3.4mm 0 1.8mm; } .runhead.t1 ~ .plus-sec p.body{ margin-bottom:2.6mm; line-height:1.86; }
  .runhead.t2 ~ .plus-sec .pkey{ margin:1mm 0 1.4mm; } .runhead.t2 ~ .plus-sec h3.psec{ margin:2.8mm 0 1.4mm; } .runhead.t2 ~ .plus-sec p.body{ margin-bottom:2mm; line-height:1.78; }
  .runhead.t3 ~ .plus-sec .pkey{ margin:0.8mm 0 1mm; line-height:1.42; } .runhead.t3 ~ .plus-sec h3.psec{ margin:2.2mm 0 1.2mm; } .runhead.t3 ~ .plus-sec p.body{ margin-bottom:1.6mm; line-height:1.68; }
`;
(async()=>{const b=await chromium.launch();const files=[];
for(const bk of ['book','book2'])for(const d of fs.readdirSync(path.join(ROOT,bk)).filter(x=>/^chapter-/.test(x)))files.push(path.join(ROOT,bk,d,'chapter.html'));
let left=0;const one=async f=>{const p=await b.newPage({viewport:{width:1000,height:1200}});await p.goto('file://'+f);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(250);
 const r=await p.evaluate(([css,min,check])=>{const st=document.createElement('style');st.textContent=css;if(!check)document.head.appendChild(st);const mm=96/25.4;
  const gap=pg=>{const m=pg.querySelector('.main'),q=pg.querySelector('.quickcheck');if(!m||!q)return null;let e=0;[...m.children].forEach(c=>e=Math.max(e,c.getBoundingClientRect().bottom));return (q.getBoundingClientRect().top-e)/mm};
  const run=(list,gap,min)=>list.map((c,k)=>{const pg=c.closest('.page');const no=[...document.querySelectorAll('.page')].indexOf(pg)+1;const had=(c.className.match(/t\d/)||[''])[0];
   let g=gap(pg);if(g===null)return null;const g0=g;let lv=had;if(!check)for(const t of ['t1','t2','t3']){if(g>=min)break;if(had&&t<=had)continue;c.classList.remove('t1','t2','t3');c.classList.add(t);lv=t;g=gap(pg)}
   return {k,no,g0:+g0.toFixed(1),g:+g.toFixed(1),lv,had,min}}).filter(Boolean);
  const pgap=pg=>{const k=[...pg.children].filter(c=>!c.classList.contains('folio')&&!c.classList.contains('runhead'));const e=Math.max(...k.map(c=>c.getBoundingClientRect().bottom));return 256-(e-pg.getBoundingClientRect().top)/mm};
  return [run([...document.querySelectorAll('.cols')],gap,min),run([...document.querySelectorAll('.runhead')],pg=>pg.classList.contains('plus')?pgap(pg):null,0.2)]},[CSS,MIN,CHECK]);
 await p.close();const n=path.relative(ROOT,f).split('/')[0]+'/'+path.basename(path.dirname(f)).slice(8);
 for(const x of r.flat())if(x.g<x.min){left++;console.log('좁음',n,x.no+'쪽',x.g0,'→',x.g)}else if(x.lv!==x.had)console.log('맞춤',n,x.no+'쪽',x.g0,'→',x.g,x.lv);
 if(!CHECK&&(r.flat().some(x=>x.lv!==x.had)||(r.flat().some(x=>x.had)&&!fs.readFileSync(f,'utf8').includes('빠듯한 쪽 간격 조임')))){let s=fs.readFileSync(f,'utf8');for(const [j,cl] of [[0,'cols'],[1,'runhead']]){let i=-1;const m=new Map(r[j].map(x=>[x.k,x]));
  s=s.replace(new RegExp(`<div class="${cl}(?: t\\d)?"`,'g'),a=>{i++;const x=m.get(i);return x&&x.lv?`<div class="${cl} ${x.lv}"`:a})}
  const a=s.indexOf('\n  /* 빠듯한 쪽 간격 조임'),e=s.indexOf('</style>');s=(a>=0?s.slice(0,a):s.slice(0,e).trimEnd())+CSS.trimEnd()+'\n'+s.slice(e);fs.writeFileSync(f,s)}};
for(let i=0;i<files.length;i+=6)await Promise.all(files.slice(i,i+6).map(one));
console.log('남은 좁은 쪽',left);await b.close()})()
