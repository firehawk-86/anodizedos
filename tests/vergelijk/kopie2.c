/* kopie2.c: what makes copying large blocks fast on a G5? 32 MB, AltiVec, per variant the best of 3.
   V = how far ahead dcbt reads (0 = leave it to the processor), Z = how far ahead the destination line is made with dcbzl (-1 = not), B = block copied through the cache first. */
#define _GNU_SOURCE
#include <altivec.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/time.h>
#define N (32u<<20)
static double nu(void){struct timeval t;gettimeofday(&t,0);return t.tv_sec+t.tv_usec/1e6;}
static inline void lijn(unsigned char *p,const unsigned char *q){vector unsigned char a=vec_ld(0,q),b=vec_ld(16,q),c=vec_ld(32,q),e=vec_ld(48,q),f=vec_ld(64,q),g=vec_ld(80,q),h=vec_ld(96,q),i=vec_ld(112,q);
 vec_st(a,0,p);vec_st(b,16,p);vec_st(c,32,p);vec_st(e,48,p);vec_st(f,64,p);vec_st(g,80,p);vec_st(h,96,p);vec_st(i,112,p);}
static void gewoon(unsigned char *d,const unsigned char *s,int v,int z){for(unsigned i=0;i<N;i+=128){if(v)__asm__ volatile("dcbt 0,%0"::"b"(s+i+v));if(z>=0&&i+z<N)__asm__ volatile("dcbzl 0,%0"::"b"(d+i+z):"memory");lijn(d+i,s+i);}}
static void blok(unsigned char *d,const unsigned char *s,int b,int z){for(unsigned i=0;i<N;i+=b){unsigned x=0;for(unsigned j=0;j<(unsigned)b;j+=128)x+=*(volatile const unsigned char*)(s+i+j);(void)x;for(unsigned j=0;j<(unsigned)b;j+=128){if(z)__asm__ volatile("dcbzl 0,%0"::"b"(d+i+j):"memory");lijn(d+i+j,s+i+j);}}}
static void meet(const char *w,unsigned char *a,unsigned char *b){static const int V[]={0,128,256,512,1024,2048,4096};double t,m;int r;printf("== %s\n",w);
#define M(...) for(m=9,r=0;r<3;r++){t=nu();__VA_ARGS__;t=nu()-t;if(t<m)m=t;}
 M(memcpy(b,a,N));printf("memcpy %.0f\n",N/m/1e6);
 for(int i=0;i<7;i++){printf("ahead %4d:",V[i]);M(gewoon(b,a,V[i],-1));printf(" no dcbz %.0f",N/m/1e6);M(gewoon(b,a,V[i],0));printf(" dcbz %.0f",N/m/1e6);M(gewoon(b,a,V[i],512));printf(" dcbz+512 %.0f\n",N/m/1e6);}
 for(int k=4096;k<=262144;k*=4){M(blok(b,a,k,0));printf("block %d: %.0f",k,N/m/1e6);M(blok(b,a,k,1));printf(" dcbz %.0f\n",N/m/1e6);}
 {volatile unsigned long s=0;M(for(unsigned i=0;i<N;i+=128)s+=*(unsigned long*)(a+i));printf("read only %.0f",N/m/1e6);M(for(unsigned i=0;i<N;i+=128)__asm__ volatile("dcbzl 0,%0"::"b"(b+i):"memory"));printf(", write only (dcbz) %.0f\n",N/m/1e6);}
 if(memcmp(a,b,1)>=0)fflush(stdout);}
int main(void){unsigned char *a,*b;if(posix_memalign((void**)&a,1<<24,N)||posix_memalign((void**)&b,1<<24,N))return 1;madvise(a,N,MADV_NOHUGEPAGE);madvise(b,N,MADV_NOHUGEPAGE);memset(a,1,N);memset(b,2,N);meet("small pages",a,b);
 if(posix_memalign((void**)&a,1<<24,N)||posix_memalign((void**)&b,1<<24,N))return 1;if(madvise(a,N,MADV_HUGEPAGE)||madvise(b,N,MADV_HUGEPAGE))puts("no huge pages");memset(a,1,N);memset(b,2,N);meet("large pages",a,b);return 0;}
