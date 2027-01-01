// LD_PRELOAD: note for every piece that goes to ALSA how loud it is
#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdio.h>
#include <math.h>
#include <time.h>
typedef struct { void *addr; unsigned first, step; } area;
static FILE *f; static const area *last; static unsigned long off0;
static void nu(void){ if(!f) f=fopen("/tmp/aud/blokjes.txt","a"); struct timespec t; clock_gettime(CLOCK_REALTIME,&t); fprintf(f,"%ld.%03ld ",(long)t.tv_sec%1000,t.tv_nsec/1000000); }
int snd_pcm_mmap_begin(void*p,const area**a,unsigned long*o,unsigned long*n){ static int(*r)(void*,const area**,unsigned long*,unsigned long*); if(!r) r=dlsym(RTLD_NEXT,"snd_pcm_mmap_begin"); int e=r(p,a,o,n); last=*a; off0=*o; return e; }
long snd_pcm_mmap_commit(void*p,unsigned long o,unsigned long n){ static long(*r)(void*,unsigned long,unsigned long); if(!r) r=dlsym(RTLD_NEXT,"snd_pcm_mmap_commit"); float m=0; if(last) for(unsigned long i=0;i<n;i++){ float v=fabsf(*(float*)((char*)last[0].addr+(last[0].first+(o+i)*last[0].step)/8)); if(v>m)m=v; } nu(); fprintf(f,"commit %lu peak %.4f\n",n,m); fflush(f); return r(p,o,n); }
long snd_pcm_writei(void*p,const void*b,unsigned long n){ static long(*r)(void*,const void*,unsigned long); if(!r) r=dlsym(RTLD_NEXT,"snd_pcm_writei"); float m=0; for(unsigned long i=0;i<n*2;i+=2){ float v=fabsf(((const float*)b)[i]); if(v>m)m=v; } nu(); fprintf(f,"write %lu peak %.4f\n",n,m); fflush(f); return r(p,b,n); }
int snd_pcm_start(void*p){ static int(*r)(void*); if(!r) r=dlsym(RTLD_NEXT,"snd_pcm_start"); nu(); fprintf(f,"START\n"); fflush(f); return r(p); }
int snd_pcm_prepare(void*p){ static int(*r)(void*); if(!r) r=dlsym(RTLD_NEXT,"snd_pcm_prepare"); nu(); fprintf(f,"PREPARE\n"); fflush(f); return r(p); }
