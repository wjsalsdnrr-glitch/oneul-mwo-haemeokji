/* 병을 못 찾으면 가장자리를 조금 잘라 한 번 더 본다(테두리나 투명한 여백이 둘러진 사진) */
function bottleShape(m){const S=bottleFind(m);if(S)return S;const w=m.naturalWidth,h=m.naturalHeight;if(!w||!h)return null;try{const k=Math.min(1,640/h),c=document.createElement('canvas');c.width=Math.round(w*k);c.height=Math.round(h*k);const x=c.getContext('2d',{willReadFrequently:true});x.drawImage(m,0,0,c.width,c.height);const D=x.getImageData(0,0,c.width,c.height).data;let a=c.width,b=0,t=c.height,e=0,N=0;for(let y=0,i=3;y<c.height;y++)for(let X=0;X<c.width;X++,i+=4)if(D[i]>200){N++;if(X<a)a=X;if(X>b)b=X;if(y<t)t=y;if(y>e)e=y}
  if(N<(b-a+1)*(e-t+1)*.9)return null;const q=4,d=document.createElement('canvas');d.width=b-a+1-q*2;d.height=e-t+1-q*2;if(d.width<40||d.height<120)return null;d.getContext('2d').drawImage(c,-a-q,-t-q);const F=bottleFind(d);if(F)F.r=[(a+q)/c.width,(t+q)/c.height,d.width/c.width,d.height/c.height];return F}catch(_){return null}}
function bottleFind(m){const mw=m.naturalWidth||m.width,mh=m.naturalHeight||m.height,H=Math.min(640,mh),W=Math.round(mw*H/mh);if(!W||W>H*3)return null;const c=document.createElement('canvas');c.width=W;c.height=H;const x=c.getContext('2d',{willReadFrequently:true});x.drawImage(m,0,0,W,H);let D;try{D=x.getImageData(0,0,W,H).data}catch(e){return null}
  const at=(X,Y)=>{const i=(Y*W+X)*4;return [D[i],D[i+1],D[i+2],D[i+3]]},K=[at(1,1),at(W-2,1),at(1,H-2),at(W-2,H-2)],clear=K.filter(k=>k[3]<30).length>=3,bg=[0,1,2].map(i=>K.map(k=>k[i]).sort((a,b)=>a-b)[1]);
  /* 바탕(투명하면 흰 바탕에 놓고)과의 차이. 그림자는 옅고 완만하고 병 가장자리는 갑자기 진해진다 */
  const N=W*H,G=new Uint8Array(N);for(let i=0,j=0;i<N;i++,j+=4){const a=D[j+3]/255;if(clear)G[i]=a*255;else G[i]=Math.max(Math.abs(D[j]-bg[0]),Math.abs(D[j+1]-bg[1]),Math.abs(D[j+2]-bg[2]))}
  const ON=clear?90:22,cols=new Uint16Array(W);for(let y=0,i=0;y<H;y++)for(let X=0;X<W;X++,i++)if(G[i]>ON)cols[X]++;
  /* 세로로 이어진 덩어리 가운데 가장 큰 것이 병. 옆에 찍힌 점수 표시 같은 것은 뺀다 */
  let best=null,s=-1,sum=0,gap=0;for(let X=0;X<=W;X++){if(X<W&&cols[X]>H*.012){if(s<0){s=X;sum=0}sum+=cols[X];gap=0}else if(s>=0&&(++gap>3||X===W)){const e=X-gap;if(!best||sum>best[2])best=[s,e,sum];s=-1;gap=0}}if(!best)return null;const [x0,x1]=best;
  const cl=(X,y)=>G[y*W+Math.max(0,Math.min(W-1,X))],edge=(y,a,z,d)=>{for(let X=a;d>0?X<=z:X>=z;X+=d){if(cl(X,y)>ON&&(clear||cl(X+d*5,y)-cl(X-d*3,y)>(clear?34:60)||cl(X,y)>150))return X}return -1};
  const L=[],R=[];for(let y=0;y<H;y++){const a=edge(y,x0,x1,1);L.push(a);R.push(a<0?-1:edge(y,x1,x0,-1))}
  let t=0,e=H-1;while(t<H&&!(L[t]>=0&&R[t]-L[t]>H*.03))t++;while(e>t&&!(L[e]>=0&&R[e]-L[e]>H*.03))e--;if(e-t<H*.3)return null;const C=[];for(let y=t;y<=e;y++)if(L[y]>=0&&R[y]>L[y])C.push((L[y]+R[y])/2);C.sort((a,b)=>a-b);
  /* 병 가운데: 양쪽 가장자리가 모두 또렷한 줄만 믿는다(그림자 쪽으로 치우치지 않게) */
  const V=[],sharp=(X,y,d)=>cl(X+d*3,y)-cl(X-d*3,y)>90;for(let y=t;y<=e;y++)if(L[y]>=0&&R[y]>L[y]&&sharp(L[y],y,1)&&sharp(R[y],y,-1))V.push((L[y]+R[y])/2);V.sort((a,b)=>a-b);const cx=V.length>(e-t)*.15?V[V.length>>1]:C[C.length>>1];
  const q=[];let pv=H*.04;for(let y=t;y<=e;y++){const v=L[y]<0||R[y]<=L[y]?-1:Math.min(cx-L[y],R[y]-cx);if(v>H*.015)pv=v;q.push(pv)}
  const md=q.map((_,i)=>{const v=q.slice(Math.max(0,i-5),i+6).sort((a,b)=>a-b);return v[v.length>>1]});
  /* 어깨 아래로는 병이 좁아지지 않는다. 흰 바탕의 흰 라벨에서 가장자리를 놓쳐도 폭을 지킨다 */
  let h=md.length;const body=md.slice(Math.floor(h*.5),Math.floor(h*.92)).sort((a,b)=>a-b),B0=body[Math.floor(body.length*.8)]||0;let bw=B0;while(h>40&&md[h-1]<bw*.5)h--;md.length=h;
  /* 바닥이 몸통보다 넓게 잡혔으면 옅은 몸통의 옆선을 놓친 것. 바닥 폭으로 맞춘다 */
  const bt=md.slice(Math.floor(h*.93),Math.floor(h*.98)).sort((a,b)=>a-b),bm=bt[bt.length>>1]||0;if(bm>bw*1.03&&bm<bw*1.25&&body[Math.floor(body.length*.85)]<body[Math.floor(body.length*.15)]*1.15){bw=bm;for(let i=Math.floor(h*.42);i<h*.98;i++)if(md[i]>B0*.94)md[i]=Math.max(md[i],bw)}
  /* 옅은 색 목은 흰 바탕에 묻혀 끊긴다. 너무 가는 줄은 위아래에서 제대로 잡힌 목 폭으로 메운다 */
  for(let i=Math.floor(h*.015),pw=0;i<h*.6;i++){if(md[i]>=bw*.26){pw=md[i];continue}let j=i;while(j<h*.6&&md[j]<bw*.26)j++;const nx=md[Math.min(j,h-1)],v=pw?Math.min(pw,nx,bw*.45):Math.min(nx,bw*.34);for(;i<j;i++)md[i]=v;i--}
  /* 어깨가 몸통보다 넓거나 바닥이 더 넓으면 옅은 병의 옆선을 놓친 것이라 오리지 않는다 */
  const top=Math.max(...md.slice(0,Math.floor(h*.29)));
  /* 아래로 갈수록 살짝 좁아지는 병: 몸통에서 바닥까지 곧게 이어 계단이 생기지 않게 한다 */
  const i0=Math.floor(h*.42),tp=bm>=bw*.86&&bm<bw*.985&&md[i0]>bw*.96;if(tp)for(let i=i0;i<h*.975;i++){const l=bw+(bm-bw)*Math.min(1,(i-i0)/(h*.95-i0));md[i]=Math.max(l,Math.min(md[i],l*1.012))}
  let mxv=0;for(let i=Math.floor(h*.3);i<(tp?i0:h*.93);i++){md[i]=Math.min(md[i],bw*1.03);mxv=Math.max(mxv,md[i]);md[i]=mxv}
  const n=110,P=[];for(let i=0;i<=n;i++){const y=(h-1)*i/n,j=Math.floor(y),f=y-j;P.push(md[j]*(1-f)+(md[Math.min(h-1,j+1)])*f)}
  const mx=Math.max(...P)/h;/* 목이 몸통만큼 넓으면 병 하나가 아니다(선물 상자가 같이 찍힌 사진) */if(Math.max(P[6],P[14],P[20])/h>mx*.72||mx<.07||mx>.36||top>bw*1.08||P[n-2]>bw*1.06||P.some((v,i)=>i>2&&i<n-1&&v<h*.02))return null;return {c,cx,t,h,P,W,H}}