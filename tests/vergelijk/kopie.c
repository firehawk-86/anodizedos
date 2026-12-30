/* kopie.c: how fast can a G5 copy memory? memcpy of the system against our own loops, per size.
   16 = 16 bytes at a time with AltiVec; 16z = the same, and the destination line is made in the cache (dcbzl, 128 bytes on a 970) instead of read first.
   Both read ahead with dcbt. Aligned to 128 bytes: this is the most that can be won, not a finished memcpy. */
#define _GNU_SOURCE
#include <altivec.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/time.h>
static double nu(void){struct timeval t;gettimeofday(&t,0);return t.tv_sec+t.tv_usec/1e6;}
#define LUS(NAAM,Z) static void *NAAM(void *d,const void *s,size_t n){unsigned char *p=d;const unsigned char *q=s;for(;n>=128;n-=128,p+=128,q+=128){ \
 __asm__ volatile("dcbt 0,%0"::"b"(q+512));if(Z)__asm__ volatile("dcbzl 0,%0"::"b"(p):"memory"); \
 vector unsigned char a=vec_ld(0,q),b=vec_ld(16,q),c=vec_ld(32,q),e=vec_ld(48,q),f=vec_ld(64,q),g=vec_ld(80,q),h=vec_ld(96,q),i=vec_ld(112,q); \
 vec_st(a,0,p);vec_st(b,16,p);vec_st(c,32,p);vec_st(e,48,p);vec_st(f,64,p);vec_st(g,80,p);vec_st(h,96,p);vec_st(i,112,p);}return d;}
LUS(kaal,0)
LUS(nul,1)
int main(void){static const int m[]={128,512,2048,8192,32768,131072,524288,2097152,8388608,33554432};void *(*volatile f[3])(void*,const void*,size_t)={memcpy,kaal,nul};
 unsigned char *a,*b;if(posix_memalign((void**)&a,4096,33554432)||posix_memalign((void**)&b,4096,33554432))return 1;
 memset(a,1,33554432);memset(b,2,33554432);nul(b,a,33554432);if(memcmp(a,b,33554432)){puts("computes wrong");return 1;}
 printf("%10s %8s %8s %8s MB/s\n","bytes","memcpy","16","16z");
 for(int i=0;i<10;i++){printf("%10d",m[i]);for(int k=0;k<3;k++){double beste=0;for(int r=0;r<3;r++){long n=(1<<27)/m[i];if(m[i]<=131072)n*=2;double t=nu();for(long j=0;j<n;j++)f[k](b,a,m[i]);t=nu()-t;double v=(double)n*m[i]/t/1e6;if(v>beste)beste=v;}printf(" %8.0f",beste);}puts("");}
 return 0;}
