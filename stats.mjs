export const DAY=86400000, MONTH=365.2425/12;
export const groups=['small','open','closed'];
export const groupMatch=(p,g)=>g==='small'?p.access==='open'&&Number.isFinite(p.params)&&p.params<=40:p.access===g;
export const time=p=>Date.parse(p.date+'T00:00:00Z');
export function effortKey(value){const s=String(value||'').toLowerCase().trim();if(s==='as benchmarked')return s;if(/unknown/.test(s))return 'unspecified';const m=s.match(/(?:^|[,;\s])(?:xhigh|max|high|medium|low|minimal|none)(?=$|[,;\s])/);if(m)return m[0].trim().replace(/^[,;]\s*/,'');if(/no thinking|non-reasoning|instant/.test(s))return 'none';const k=s.match(/\d+k thinking/);if(k)return k[0];if(/reasoning|thinking/.test(s))return 'thinking';return 'unspecified'}
export function dedupe(points,effort='all'){
 const m=new Map(); for(const p of points){if(effort!=='all'&&effortKey(p.effort)!==effort)continue;const k=p.base+'|'+p.org+'|'+p.date+'|'+p.access; if(!m.has(k)||p.score>m.get(k).score)m.set(k,p)} return [...m.values()].sort((a,b)=>time(a)-time(b)||b.score-a.score)
}
export function frontier(points,group){const out=[];let best=-Infinity;for(const p of points.filter(x=>groupMatch(x,group)).sort((a,b)=>time(a)-time(b)||b.score-a.score)){if(p.score>best){out.push(p);best=p.score}}return out}
export function firstReach(frontier,threshold){const p=frontier.find(p=>p.score>=threshold);return p?time(p):null}
export function lag(a,b){if(a.length<2||b.length<2)return null;const lo=Math.max(a[0].score,b[0].score),hi=Math.min(a.at(-1).score,b.at(-1).score);if(!(hi>lo))return null;const vals=Array.from({length:21},(_,i)=>{const q=lo+(hi-lo)*i/20;return (firstReach(a,q)-firstReach(b,q))/DAY/MONTH}).sort((a,b)=>a-b);return {median:vals[10],n:vals.length,min:vals[0],max:vals.at(-1),lo,hi}}
export function fit(f){if(f.length<3)return null;const origin=time(f[0]);const xs=f.map(p=>(time(p)-origin)/DAY),ys=f.map(p=>p.score);const mean=a=>a.reduce((s,v)=>s+v,0)/a.length;const mx=mean(xs),my=mean(ys),ss=xs.reduce((s,x)=>s+(x-mx)**2,0);if(!ss)return null;const slope=xs.reduce((s,x,i)=>s+(x-mx)*(ys[i]-my),0)/ss,intercept=my-slope*mx;const predict=t=>intercept+slope*(t-origin)/DAY;const rmse=Math.sqrt(ys.reduce((s,y,i)=>s+(y-(intercept+slope*xs[i]))**2,0)/(ys.length-2));return {predict,slope,intercept,rmse,n:xs.length}}
export function stepPoints(f,start,end){const result=[];let prev=null;for(const p of f){const t=time(p);if(t<start){prev=p;continue}if(t>end)break;if(!result.length&&prev)result.push([start,prev.score]);if(prev)result.push([t,prev.score]);result.push([t,p.score]);prev=p}if(prev&&!result.length)result.push([start,prev.score]);if(prev&&result.length&&end>=start)result.push([end,prev.score]);return result}
export function filterPoints(points,{query='',org='',effort='all'}={}){const q=query.toLocaleLowerCase().trim();return dedupe(points.filter(p=>(!org||p.org===org)&&(!q||`${p.model} ${p.org}`.toLocaleLowerCase().includes(q))),effort)}
export function extent(values){let min=Math.min(...values),max=Math.max(...values);if(!Number.isFinite(min))return [0,1];if(min===max){min-=1;max+=1}const pad=(max-min)*.09;return [min-pad,max+pad]}

// Connect record-setting data points with line segments for display only.
export const projectionAllowed=id=>!['aa-intelligence','livebench','helm','helm-lite','livebench1'].includes(id);
export function linearPath(f,end,x,y){const records=f.filter(p=>time(p)<=end);if(!records.length)return '';let path=records.map((p,i)=>(i?'L':'M')+x(time(p))+' '+y(p.score)).join(' ');if(end>time(records.at(-1)))path+=' L'+x(end)+' '+y(records.at(-1).score);return path}
export function visibleRecordIds(series,active){return new Set([...active].flatMap(g=>(series[g]||[]).map(p=>p.id)))}
// Keep the fitted historical slope, but anchor the future at the observed frontier.
export function forecastAt(f,reg,end,target){return f.at(-1).score+reg.slope*(target-end)/DAY}
