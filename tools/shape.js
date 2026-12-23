function bottleShape(m){const H=Math.min(640,m.naturalHeight),W=Math.round(m.naturalWidth*H/m.naturalHeight);if(!W||W>H*3)return null;const c=document.createElement('canvas');c.width=W;c.height=H;const x=c.getContext('2d',{willReadFrequently:true});x.drawImage(m,0,0,W,H);let D;try{D=x.getImageData(0,0,W,H).data}catch(e){return null}
  const at=(X,Y)=>{const i=(Y*W+X)*4;return [D[i],D[i+1],D[i+2],D[i+3]]},K=[at(1,1),at(W-2,1),at(1,H-2),at(W-2,H-2)],clear=K.filter(k=>k[3]<30).length>=3,bg=[0,1,2].map(i=>K.map(k=>k[i]).sort((a,b)=>a-b)[1]);
  /* 바탕(투명하면 흰 바탕에 놓고)과의 차이. 그림자는 옅고 완만하고 병 가장자리는 갑자기 진해진다 */
  const N=W*H,G=new Uint8Array(N);for(let i=0,j=0;i<N;i++,j+=4){const a=D[j+3]/255;if(clear)G[i]=a*255;else G[i]=Math.max(Math.abs(D[j]-bg[0]),Math.abs(D[j+1]-bg[1]),Math.abs(D[j+2]-bg[2]))}
  const ON=clear?90:22,cols=new Uint16Array(W);for(let y=0,i=0;y<H;y++)for(let X=0;X<W;X++,i++)if(G[i]>ON)cols[X]++;
  /* 세로로 이어진 덩어리 가운데 가장 큰 것이 병. 옆에 찍힌 점수 표시 같은 것은 뺀다 */
  let best=null,s=-1,sum=0,gap=0;for(let X=0;X<=W;X++){if(X<W&&cols[X]>H*.012){if(s<0){s=X;sum=0}sum+=cols[X];gap=0}else if(s>=0&&(++gap>3||X===W)){const e=X-gap;if(!best||sum>best[2])best=[s,e,sum];s=-1;gap=0}}if(!best){window._w='빈';return null}const [x0,x1]=best;
  const cl=(X,y)=>G[y*W+Math.max(0,Math.min(W-1,X))],edge=(y,a,z,d)=>{for(let X=a;d>0?X<=z:X>=z;X+=d){if(cl(X,y)>ON&&(clear||cl(X+d*5,y)-cl(X-d*3,y)>(clear?34:60)||cl(X,y)>150))return X}return -1};
  const L=[],R=[];for(let y=0;y<H;y++){const a=edge(y,x0,x1,1);L.push(a);R.push(a<0?-1:edge(y,x1,x0,-1))}
  let t=0,e=H-1;while(t<H&&!(L[t]>=0&&R[t]-L[t]>H*.03))t++;while(e>t&&!(L[e]>=0&&R[e]-L[e]>H*.03))e--;if(e-t<H*.3){window._w='짧음 '+[e-t,H,W,x0,x1,clear,bg.join('/')];return null}const C=[];for(let y=t;y<=e;y++)if(L[y]>=0&&R[y]>L[y])C.push((L[y]+R[y])/2);C.sort((a,b)=>a-b);
  /* 병 가운데: 양쪽 가장자리가 모두 또렷한 줄만 믿는다(그림자 쪽으로 치우치지 않게) */
  const V=[],sharp=(X,y,d)=>cl(X+d*3,y)-cl(X-d*3,y)>90;for(let y=t;y<=e;y++)if(L[y]>=0&&R[y]>L[y]&&sharp(L[y],y,1)&&sharp(R[y],y,-1))V.push((L[y]+R[y])/2);V.sort((a,b)=>a-b);const cx=V.length>(e-t)*.15?V[V.length>>1]:C[C.length>>1];
  const q=[];let pv=H*.04;for(let y=t;y<=e;y++){const v=L[y]<0||R[y]<=L[y]?-1:Math.min(cx-L[y],R[y]-cx);if(v>H*.015)pv=v;q.push(pv)}
  const md=q.map((_,i)=>{const v=q.slice(Math.max(0,i-5),i+6).sort((a,b)=>a-b);return v[v.length>>1]});
  /* 어깨 아래로는 병이 좁아지지 않는다. 흰 바탕의 흰 라벨에서 가장자리를 놓쳐도 폭을 지킨다 */
  const h=md.length,body=md.slice(Math.floor(h*.5),Math.floor(h*.92)).sort((a,b)=>a-b),bw=body[Math.floor(body.length*.8)]||0;let mxv=0;for(let i=Math.floor(h*.3);i<h*.93;i++){md[i]=Math.min(md[i],bw*1.03);mxv=Math.max(mxv,md[i]);md[i]=mxv}
  const n=110,P=[];for(let i=0;i<=n;i++){const y=(h-1)*i/n,j=Math.floor(y),f=y-j;P.push(md[j]*(1-f)+(md[Math.min(h-1,j+1)])*f)}
  const mx=Math.max(...P)/h;window._w='비율 '+[mx.toFixed(3),(Math.max(P[6],P[14],P[20])/h/mx).toFixed(2),h,W,H,cx,x0,x1,clear?1:0,bg.join('/'),P.filter((_,i)=>i%11==0).map(v=>v|0).join(' ')];/* 목이 몸통만큼 넓으면 병 하나가 아니다(선물 상자가 같이 찍힌 사진) */if(Math.max(P[6],P[14],P[20])/h>mx*.72||mx<.09||mx>.36||P.some((v,i)=>i>2&&i<n-1&&v<h*.02))return null;return {c,cx,t,h,P,W,H}}
