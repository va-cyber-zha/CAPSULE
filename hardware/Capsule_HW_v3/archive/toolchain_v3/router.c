// Multi-source Dijkstra on a (L x H x W) routing grid. Own-net copper is nearly free to traverse.
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef struct { int32_t c; int32_t i; } nd;
static nd *hp; static int hn, hcap;
static void push(int32_t c, int32_t i){ if(hn==hcap){hcap*=2; hp=realloc(hp,sizeof(nd)*hcap);} int k=hn++; while(k>0){int p=(k-1)/2; if(hp[p].c<=c)break; hp[k]=hp[p]; k=p;} hp[k].c=c; hp[k].i=i; }
static nd pop(void){ nd t=hp[0]; nd x=hp[--hn]; int k=0; for(;;){int a=2*k+1; if(a>=hn)break; if(a+1<hn&&hp[a+1].c<hp[a].c)a++; if(hp[a].c>=x.c)break; hp[k]=hp[a]; k=a;} hp[k]=x; return t; }
int route(const uint8_t*blk,const uint8_t*viaok,const uint8_t*src,const uint8_t*dst,const uint8_t*own,const uint8_t*link,const uint16_t*pen,
          int L,int H,int W,int viacost,const int32_t*dirc,int x0,int y0,int x1,int y1,int32_t*path,int maxpath){
  long n=(long)L*H*W; int32_t*dist=malloc(sizeof(int32_t)*n); int32_t*prev=malloc(sizeof(int32_t)*n);
  for(long i=0;i<n;i++){dist[i]=0x7fffffff; prev[i]=-1;}
  hcap=1<<16; hn=0; hp=malloc(sizeof(nd)*hcap);
  for(int l=0;l<L;l++)for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){long i=((long)l*H+y)*W+x; if(src[i]){dist[i]=0; push(0,(int32_t)i);}}
  static const int dx[8]={1,-1,0,0,1,1,-1,-1}, dy[8]={0,0,1,-1,1,-1,1,-1};
  int32_t goal=-1;
  while(hn>0){ nd t=pop(); if(t.c!=dist[t.i])continue; if(dst[t.i]){goal=t.i;break;}
    int l=t.i/(H*W); int r=t.i-l*H*W; int y=r/W, x=r-y*W;
    for(int k=0;k<8;k++){ int nx=x+dx[k], ny=y+dy[k]; if(nx<x0||nx>x1||ny<y0||ny>y1)continue; long j=((long)l*H+ny)*W+nx;
      if(blk[j]&&!dst[j]&&!src[j]&&!own[j])continue;
      if(k>=4){ long a=((long)l*H+y)*W+nx, b=((long)l*H+ny)*W+x; if((blk[a]&&!dst[a]&&!src[a]&&!own[a])||(blk[b]&&!dst[b]&&!src[b]&&!own[b]))continue; }
      int32_t st; if(own[j]&&own[t.i]) st=1; else { if(k<2) st=10*dirc[l*2]/100; else if(k<4) st=10*dirc[l*2+1]/100; else st=14*(dirc[l*2]+dirc[l*2+1])/200; }
      int32_t c=t.c+st+(pen?pen[j]:0); if(c<dist[j]){dist[j]=c; prev[j]=t.i; push(c,(int32_t)j);} }
    if(L>1){ long p=(long)y*W+x; int free_link=link[p]; if(free_link||viaok[p]){ for(int m=0;m<L;m++){ if(m==l)continue; long j=((long)m*H+y)*W+x; if(blk[j]&&!dst[j]&&!src[j]&&!free_link&&!own[j])continue;
        int32_t c=t.c+(free_link?1:viacost)+(pen?pen[j]:0); if(c<dist[j]){dist[j]=c; prev[j]=t.i; push(c,(int32_t)j);} } } }
  }
  int np=0; if(goal>=0){ int32_t i=goal; while(i>=0&&np<maxpath){path[np++]=i; if(dist[i]==0&&src[i])break; i=prev[i];} if(np>=maxpath)np=-2; } else np=-1;
  free(dist); free(prev); free(hp); return np;
}
