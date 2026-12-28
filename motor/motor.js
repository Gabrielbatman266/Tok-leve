/* Motor: analise e previsao. Roda igual no app, no .exe e no node (testes). */
(function(G){
const TZ=-3*3600, DIA=86400;
const norm=s=>(s||'').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/[^a-z0-9 ]+/g,' ').replace(/\s+/g,' ').trim();
const TEMAS=[
 ['Pina e Luca',/\b(luca|pina)\b/],['Taca o foda-se',/foda ?se|fodas? e pro|fodasi/],['Pessoa específica',/pessoa especifica|\bex\b|crush|mensagem|mandou|pessoa que voce/],
 ['Desapego',/desapeg|quanto mais voce solta|solta que|nao se importe|nao quer|soltar/],['Pedestal e ego',/pedestal|endeus|\bego\b|superior/],
 ['Dinheiro',/dinheiro|\brico|riqueza|prosper/],['Ansiedade e pensamentos',/ansios|ansiedade|insegur|\bmedos?\b|pensamento/],
 ['Tarot',/\btaro\b|tarot|baralho|cigano/],['Como manifestar',/manifesta/],['Magia e simpatia',/simpatia|\bmagia|telepat|hack/]];
const GANCHO=[['Pergunta',/^(por ?que|porque|como|sabe|voce ja|qual|quem|quando)\b/],['Ordem direta',/^(para de|pare|taca|assista|nao se|solta|faz|escuta|presta)\b/],
 ['Promessa do vídeo',/nesse video|esse video|este video|ultimo video|nenhum video/],['Você não precisa',/voce (nao|so|apenas) precisa|nao precisa/]];
const med=a=>{if(!a.length)return 0;a=[...a].sort((x,y)=>x-y);const m=a.length>>1;return a.length%2?a[m]:(a[m-1]+a[m])/2};
const quant=(a,p)=>{if(!a.length)return 0;a=[...a].sort((x,y)=>x-y);const i=p*(a.length-1),l=Math.floor(i);return a[l]+(a[Math.min(l+1,a.length-1)]-a[l])*(i-l)};
const hora=t=>Math.floor(((t+TZ)%DIA)/3600), sem=t=>(Math.floor((t+TZ)/DIA)+4)%7;
const temas=x=>TEMAS.filter(t=>t[1].test(x)).map(t=>t[0]);
const gancho=x=>{const h=x.split(' ').slice(0,14).join(' ');const g=GANCHO.find(z=>z[1].test(h));return g?g[0]:'Outro'};
const toks=x=>[...new Set(x.split(' ').filter(w=>w.length>3))];
function parecido(a,b){if(!a.length||!b.length)return 0;const s=new Set(b);let n=0;for(const w of a)if(s.has(w))n++;return n/(a.length+b.length-n)}

/* v: {id,t,d,v,l,c,s,f,x} = id, hora do post, duracao, views, curtidas, comentarios, compart., salvos, fala */
function preparar(vs){
  const L=vs.filter(v=>v.v!=null&&v.t).map(v=>({...v})).sort((a,b)=>a.t-b.t);
  L.forEach((v,i)=>{v.n=norm(v.x);v.k=toks(v.n);v.y=Math.log10(v.v+10)});
  L.forEach((v,i)=>{contexto(v,L.slice(0,i))});
  return L}
function contexto(v,antes){
  const mad=antes.filter(a=>v.t-a.t>2*DIA).slice(-30);
  v.base=mad.length?med(mad.map(a=>a.y)):null;
  v.dia=antes.filter(a=>v.t-a.t<DIA).length;
  v.rep=v.k.length>8?antes.slice(-250).reduce((m,a)=>Math.max(m,parecido(v.k,a.k)),0):0;
  v.repN=v.k.length>8?antes.filter(a=>parecido(v.k,a.k)>.55).length:0;
  // como foram os videos parecidos, comparado ao normal da epoca deles
  let s=0,w=0;if(v.k.length>8)for(const a of antes.slice(-400)){if(a.base==null||v.t-a.t<2*DIA)continue;const p=parecido(v.k,a.k);if(p>.08){s+=p*p*(a.y-a.base);w+=p*p}}
  v.viz=s/(w+.08)}
function traços(v){
  const h=hora(v.t),T=temas(v.n),g=gancho(v.n);
  return [1,Math.log(Math.max(5,v.d)/90),v.d<=100?1:0,v.d>300?1:0,h>=17&&h<=22?1:0,h>=0&&h<6?1:0,Math.min(6,v.dia)/3,Math.min(4,v.repN)/2,v.viz,v.n?1:0,
    ...TEMAS.map(t=>T.includes(t[0])?1:0),...GANCHO.map(x=>g===x[0]?1:0)]}
function ridge(X,Y,W,lam){
  const p=X[0].length,A=Array.from({length:p},()=>new Float64Array(p+1));
  X.forEach((x,i)=>{for(let a=0;a<p;a++){const q=x[a]*W[i];if(!q)continue;for(let b=0;b<p;b++)A[a][b]+=q*x[b];A[a][p]+=q*Y[i]}});
  for(let a=0;a<p;a++)A[a][a]+=a?lam:1e-6;
  for(let a=0;a<p;a++){let m=a;for(let r=a+1;r<p;r++)if(Math.abs(A[r][a])>Math.abs(A[m][a]))m=r;[A[a],A[m]]=[A[m],A[a]];const d=A[a][a]||1e-9;
    for(let r=0;r<p;r++)if(r!==a){const f=A[r][a]/d;if(f)for(let c=a;c<=p;c++)A[r][c]-=f*A[a][c]}}
  return A.map((r,i)=>r[p]/(r[i]||1e-9))}
const LAM=25,MEIA=120;
function treinar(L,ate){
  const U=L.filter(v=>v.base!=null&&ate-v.t>2*DIA);if(U.length<40)return null;
  return ridge(U.map(traços),U.map(v=>v.y-v.base),U.map(v=>Math.pow(.5,(ate-v.t)/DIA/MEIA)),LAM)}
const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0);

/* teste honesto: para cada video recente, treina so com o que veio antes */
function testar(L,n){
  const alvo=L.filter(v=>v.base!=null&&L[L.length-1].t-v.t>2*DIA).slice(-n),R=[];let w=null,q=0;
  for(const v of alvo){if(!w||q++%10===0)w=treinar(L.filter(a=>a.t<v.t),v.t);if(!w)continue;const an=R.filter(r=>v.t-r.v.t>2*DIA).slice(-60);R.push({v,q:v.base+dot(traços(v),w),p:v.base+dot(traços(v),w)+(an.length>15?med(an.map(r=>r.v.y-r.q)):0)})}
  const e=R.map(r=>r.v.y-r.p),eb=R.map(r=>r.v.y-r.v.base);
  const rk=a=>{const o=a.map((x,i)=>[x,i]).sort((x,y)=>x[0]-y[0]);const r=[];o.forEach((x,i)=>r[x[1]]=i);return r};
  const b=rk(R.map(r=>r.v.y)),m=(R.length-1)/2;const co=f=>{const a=rk(R.map(f));let c=0,s=0;a.forEach((x,i)=>{c+=(x-m)*(b[i]-m);s+=(x-m)**2});return c/s};
  const o=[...R].sort((x,y)=>y.p-x.p),k=Math.floor(R.length/4);
  return {n:R.length,res:e,erro:med(e.map(Math.abs)),erroBase:med(eb.map(Math.abs)),ordem:co(r=>r.p),ordemBase:co(r=>r.v.base),vies:med(R.slice(-60).map(r=>r.v.y-r.q)),topo:Math.pow(10,med(o.slice(0,k).map(r=>r.v.y))),fundo:Math.pow(10,med(o.slice(-k).map(r=>r.v.y))),
    dentro:0}}
function modelo(vs,agora){
  const L=preparar(vs),t=testar(L,250),w=treinar(L,agora);
  t.dentro=t.res.filter(e=>e>=quant(t.res,.1)&&e<=quant(t.res,.9)).length/t.n;
  return {L,w,t,agora}}
function prever(M,o){
  const v={t:o.t,d:o.d,n:norm(o.x)};v.k=toks(v.n);contexto(v,M.L.filter(a=>a.t<o.t));
  const f=traços(v),c=v.base+dot(f,M.w)+M.t.vies,r=M.t.res,V=y=>Math.max(1,Math.pow(10,y)-10);
  const chance=n=>r.filter(e=>c+e>=Math.log10(n+10)).length/r.length;
  const sim=M.L.filter(a=>a.n).map(a=>({a,p:parecido(v.k,a.k)})).filter(z=>z.p>.07).sort((x,y)=>y.p-x.p).slice(0,4).map(z=>({...z.a,p:z.p}));
  return {v,c,meio:V(c+quant(r,.5)),baixo:V(c+quant(r,.2)),alto:V(c+quant(r,.8)),chance,sim,normal:V(v.base),temas:temas(v.n),gancho:gancho(v.n)}}

/* crescimento depois de postado: views finais / views ate o dia N (medido em 106 videos no Studio) */
const CRESC=[[1.23,1.5,2.32],[1.11,1.25,1.62],[1.06,1.14,1.29],[1.04,1.08,1.18],[1.02,1.04,1.1],[1.01,1.02,1.04]];
function final7(v,agora){const h=(agora-v.t)/3600;if(h<20||h>=144)return null;const m=CRESC[Math.min(5,Math.floor((h-12)/24))]||CRESC[0];return m.map(x=>Math.round(v.v*x))}

function grupos(L,chave,min){const g={};for(const v of L){if(v.base==null)continue;for(const k of [].concat(chave(v)))(g[k]=g[k]||[]).push(v)}
  return Object.entries(g).filter(([k,a])=>a.length>=(min||5)).map(([k,a])=>({k,n:a.length,med:Math.round(med(a.map(v=>v.v))),forca:Math.pow(10,med(a.map(v=>v.y-v.base))),
    hit:a.filter(v=>v.v>=5000).length/a.length,seg:0})).sort((a,b)=>b.forca-a.forca)}
const faixa=d=>d<=30?'até 30 s':d<=60?'31 a 60 s':d<=100?'1:01 a 1:40':d<=180?'1:41 a 3 min':d<=300?'3 a 5 min':'mais de 5 min';
const turno=t=>{const h=hora(t);return h<6?'madrugada':h<12?'manhã':h<15?'12h às 15h':h<18?'15h às 18h':h<21?'18h às 21h':'21h à meia-noite'};
G.Motor={norm,temas,gancho,preparar,modelo,prever,testar,treinar,traços,grupos,final7,faixa,turno,hora,sem,med,quant,TEMAS,GANCHO,parecido,toks,DIA};
})(typeof window!=='undefined'?window:globalThis);
