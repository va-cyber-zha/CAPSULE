// Grid A* for a 2-layer PCB with direction state (8 dirs), turn penalties and vias.
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
static int W,H; static uint32_t *G=0; static uint8_t *PAR=0; static uint32_t *touched=0; static size_t ntouched=0, captouched=0;
static const int DX[8]={1,1,0,-1,-1,-1,0,1}, DY[8]={0,1,1,1,0,-1,-1,-1};
typedef struct {uint32_t f; uint32_t s;} HN;
static HN *heap=0; static size_t hn=0, hcap=0;
static void hpush(uint32_t f,uint32_t s){ if(hn==hcap){hcap=hcap?hcap*2:1<<20; heap=realloc(heap,hcap*sizeof(HN));}
  size_t i=hn++; while(i){size_t p=(i-1)/2; if(heap[p].f<=f)break; heap[i]=heap[p]; i=p;} heap[i].f=f; heap[i].s=s;}
static HN hpop(void){ HN top=heap[0]; HN last=heap[--hn]; size_t i=0; for(;;){size_t c=2*i+1; if(c>=hn)break; if(c+1<hn&&heap[c+1].f<heap[c].f)c++; if(heap[c].f>=last.f)break; heap[i]=heap[c]; i=c;} heap[i]=last; return top;}
int rt_init(int w,int h){ W=w;H=h; size_t n=(size_t)w*h*2*8; G=malloc(n*4); PAR=malloc(n); if(!G||!PAR)return -1; memset(G,0xff,n*4); return 0;}
static inline void touch(uint32_t s){ if(ntouched==captouched){captouched=captouched?captouched*2:1<<20; touched=realloc(touched,captouched*4);} touched[ntouched++]=s;}
static inline int hfun(int x,int y,int tx0,int ty0,int tx1,int ty1){ int dx= x<tx0?tx0-x:(x>tx1?x-tx1:0); int dy= y<ty0?ty0-y:(y>ty1?y-ty1:0); int mn=dx<dy?dx:dy, mx=dx<dy?dy:dx; return 14*mn+10*(mx-mn);}
// blk: [2][H][W] nonzero = track centre not allowed; viaok: [H][W]; tgt: [2][H][W]
// src: n triples x,y,l ; lcost[2]: per-layer step multiplier in percent ; out: triples x,y,l from target back to source
int rt_route(const uint8_t*blk,const uint8_t*viaok,const uint8_t*tgt,int nsrc,const int*src,const int32_t*HM,int viacost,const int*lcost,int*out,int maxout,long maxexp){
  size_t LS=(size_t)W*H; hn=0; for(size_t i=0;i<ntouched;i++)G[touched[i]]=0xffffffffu; ntouched=0;
  for(int i=0;i<nsrc;i++){int x=src[3*i],y=src[3*i+1],l=src[3*i+2]; for(int d=0;d<8;d++){uint32_t s=(uint32_t)(((size_t)l*LS+(size_t)y*W+x)*8+d); G[s]=0; PAR[s]=255; touch(s); hpush(HM[(size_t)y*W+x],s);}}
  long nexp=0; uint32_t goal=0xffffffffu;
  while(hn){ HN t=hpop(); uint32_t s=t.s; uint32_t g=G[s]; int d=s&7; size_t c=s>>3; int l=c>=LS; size_t cc=c-(l?LS:0); int y=cc/W, x=cc%W;
    if(t.f>g+HM[(size_t)y*W+x]) continue;
    if(tgt[c]){goal=s;break;}
    if(++nexp>maxexp)break;
    for(int k=-2;k<=2;k++){ int nd=(d+k+8)&7; int nx=x+DX[nd], ny=y+DY[nd]; if(nx<0||ny<0||nx>=W||ny>=H)continue; size_t nc=(l?LS:0)+(size_t)ny*W+nx; if(blk[nc]&&!tgt[nc])continue;
      int step=(nd&1)?14:10; step=step*lcost[l]/100; int pen= k==0?0:((k==1||k==-1)?12:45); if(PAR[s]==255)pen=0;
      uint32_t ng=g+step+pen; uint32_t ns=(uint32_t)(nc*8+nd); if(ng<G[ns]){ if(G[ns]==0xffffffffu)touch(ns); G[ns]=ng; PAR[ns]=d; hpush(ng+HM[(size_t)ny*W+nx],ns);} }
    if(viaok[cc]){ size_t oc=(l?0:LS)+cc; if(!blk[oc]){ uint32_t ng=g+viacost; for(int nd=0;nd<8;nd++){uint32_t ns=(uint32_t)(oc*8+nd); if(ng<G[ns]){ if(G[ns]==0xffffffffu)touch(ns); G[ns]=ng; PAR[ns]=8+d; hpush(ng+HM[(size_t)y*W+x],ns);} } } }
  }
  if(goal==0xffffffffu) return 0;
  int n=0; uint32_t s=goal;
  for(;;){ int d=s&7; size_t c=s>>3; int l=c>=LS; size_t cc=c-(l?LS:0); int y=cc/W,x=cc%W; if(n>=maxout)return -2; out[3*n]=x;out[3*n+1]=y;out[3*n+2]=l;n++;
    uint8_t p=PAR[s]; if(p==255)break; if(p<8){ size_t pc=(l?LS:0)+(size_t)(y-DY[d])*W+(x-DX[d]); s=(uint32_t)(pc*8+p);} else { size_t pc=(l?0:LS)+cc; s=(uint32_t)(pc*8+(p-8)); } }
  return n;
}
