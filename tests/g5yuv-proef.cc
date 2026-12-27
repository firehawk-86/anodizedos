// g5yuv-proef.cc: compares src/g5yuv.h pixel by pixel with plain arithmetic (same rounding as SWGL's textureLinearRowR8 + YUVMatrix) and measures its speed
#include "../src/g5yuv.h"
#include <stdio.h>
#include <sys/mman.h>
#include <time.h>
#include <math.h>
using namespace g5yuv;
static int clampi(int v,int a,int b){return v<a?a:v>b?b:v;}
static int sat16(int v){return clampi(v,-32768,32767);}
static int samp(const Plane&p,double x,double y){int64_t X=(int64_t)floor(x*32768.0),Y=(int64_t)floor(y*128.0);int ix=X>>15,fx=(X>>8)&127,iy=Y>>7,fy=Y&127;if(ix<0){ix=0;fx=0;}if(ix>p.width-2){ix=p.width-1;fx=0;}
 bool nx=iy>=0&&iy<p.height-1;iy=clampi(iy,0,p.height-1);const uint8_t*a=p.buf+(ptrdiff_t)iy*p.stride,*b=nx?a+p.stride:a;if(!nx)fy=0;int i1=ix+1<p.width?ix+1:ix;
 int l=a[ix]+(((b[ix]-a[ix])*fy)>>7),r=a[i1]+(((b[i1]-a[i1])*fy)>>7);return l+(((r-l)*fx)>>7);}
static uint32_t seed=1;static int rnd(int n){seed=seed*1664525u+1013904223u;return (seed>>8)%n;}
// a plane whose last byte lies right before a page that may not be read
static Plane mk(int w,int h,int st,void**base,size_t*len){size_t n=(size_t)st*(h-1)+w,pg=65536,t=((n+pg-1)/pg+1)*pg;uint8_t*m=(uint8_t*)mmap(0,t+pg,PROT_READ|PROT_WRITE,MAP_PRIVATE|MAP_ANONYMOUS,-1,0);mprotect(m+t,pg,PROT_NONE);uint8_t*b=m+t-n;for(size_t i=0;i<n;i++)b[i]=rnd(4)?rnd(256):rnd(2)*255;*base=m;*len=t+pg;return Plane{b,w,h,st};}
static Matrix mat(bool full,bool r709){double ys=full?1:255.0/219,cs=full?1:255.0/224;double rv=(r709?1.5748:1.402)*cs,gu=-(r709?0.18732:0.34414)*cs,gv=-(r709?0.46812:0.71414)*cs,bu=(r709?1.8556:1.772)*cs;Matrix m;m.bu=int16_t(bu*64+.5);m.rv=int16_t(rv*64+.5);m.gu=-int16_t(-gu*64+.5);m.gv=-int16_t(-gv*64+.5);m.y=uint16_t(ys*128+.5);m.yBias=int16_t(((full?0:16)*ys-0.5)*64);m.uvBias=128;return m;}
int main(int c,char**v){int bad=0,n=0,refused=0,worst=0;long px=0;int T=c>1?atoi(v[1]):400;
 for(int t=0;t<T&&bad<5;t++){int w=2+rnd(t%3?200:1400),h=1+rnd(40),sub=rnd(3)!=0,cw=sub?(w+1)/2:w,ch=sub?(h+1)/2:h;if(cw<2)cw=2;void*b[3];size_t l[3];Plane Y=mk(w,h,w+rnd(40),&b[0],&l[0]);int cs=cw+rnd(40);Plane U=mk(cw,ch,cs,&b[1],&l[1]),V=mk(cw,ch,cs,&b[2],&l[2]);
  int span=1+rnd(t%3?300:2000),rows=1+rnd(50);double dx=rnd(4)==0?1:(w/(double)(1+rnd(3*w+8))),dy=rnd(4)==0?1:h/(double)(1+rnd(3*h+8));double x0=rnd(3)==0?0:rnd(w*4)/4.0-0.5*(rnd(2)),y0=rnd(3)==0?0:rnd(h*4)/4.0-0.5;double yx=x0+dx*.5-.5,yy=y0+dy*.5-.5,sx=(double)cw/w,sy=(double)ch/h,cx=(x0+dx*.5)*sx-.5,cy=(y0+dy*.5)*sy-.5;
  Matrix m=mat(rnd(2),rnd(2));int ds=span*4+rnd(64);int mis=rnd(3)?0:rnd(4)*4;if(!mis&&!rnd(3))ds=(ds+15)&~15;uint8_t*D=(uint8_t*)aligned_alloc(16,((size_t)ds*rows+80)&~15);memset(D,0xA5,((size_t)ds*rows+80)&~15);
  bool ok=convert(D+mis,ds,span,rows,Y,U,V,yx,yy,dx,dy,cx,cy,dx*sx,dy*sy,m);n++;if(!ok)refused++;
  else for(int r=0;r<rows&&bad<5;r++){for(int i=0;i<span;i++){int y=samp(Y,yx+i*dx,yy+r*dy),u=samp(U,cx+i*(dx*sx),cy+r*(dy*sy)),q=samp(V,cx+i*(dx*sx),cy+r*(dy*sy));int L=(int16_t)((uint16_t)(((uint16_t)(y*m.y))>>1)-m.yBias);u-=m.uvBias;q-=m.uvBias;int B=clampi(sat16(L+m.bu*u)>>6,0,255),R=clampi(sat16(L+m.rv*q)>>6,0,255),G=clampi(sat16(L+sat16(m.gu*u+m.gv*q))>>6,0,255);uint8_t*p=D+mis+(size_t)r*ds+i*4;px++;int e=abs(p[0]-B)|abs(p[1]-G)|abs(p[2]-R)|(p[3]!=255?256:0);if(e>worst)worst=e;if(e){bad++;printf("test %d w%d h%d span%d rows%d step %.4f at %d,%d: %d,%d,%d,%d must be %d,%d,%d\n",t,w,h,span,rows,dx,i,r,p[0],p[1],p[2],p[3],B,G,R);break;}}
   uint8_t*e=D+mis+(size_t)r*ds+span*4;if(r<rows-1)for(int k=0;k<ds-span*4;k++)if(e[k]!=0xA5){bad++;printf("test %d wrote past the row\n",t);break;}}
  free(D);for(int i=0;i<3;i++)munmap(b[i],l[i]);}
 printf("%d tests, %ld pixels, refused %d, wrong %d\n",n,px,refused,bad);
 struct{int w,h,W,H;}S[]={{854,480,854,480},{640,360,1280,720},{1280,720,854,480},{1280,720,1280,720},{854,480,1920,1080},{1920,1080,1920,1080}};
 if(c>2)for(auto&s:S){void*b[3];size_t l[3];Plane Y=mk(s.w,s.h,s.w+16&~15,&b[0],&l[0]),U=mk(s.w/2,s.h/2,s.w/2+16&~15,&b[1],&l[1]),V=mk(s.w/2,s.h/2,s.w/2+16&~15,&b[2],&l[2]);uint8_t*D=(uint8_t*)aligned_alloc(16,(size_t)s.W*4*s.H+16);Matrix m=mat(0,1);double dx=(double)s.w/s.W,dy=(double)s.h/s.H;timespec a,e;int N=20;for(int i=0;i<N+2;i++){if(i==2)clock_gettime(CLOCK_MONOTONIC,&a);if(!convert(D,s.W*4,s.W,s.H,Y,U,V,dx/2-.5,dy/2-.5,dx,dy,dx/4-.5,dy/4-.5,dx/2,dy/2,m))puts("refused");}clock_gettime(CLOCK_MONOTONIC,&e);printf("%dx%d -> %dx%d: %.2f ms per picture\n",s.w,s.h,s.W,s.H,((e.tv_sec-a.tv_sec)*1e3+(e.tv_nsec-a.tv_nsec)/1e6)/N);}
 return bad!=0;}
