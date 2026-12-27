/* speed of the kernel's 32-bit copy loop and of 64-bit stores into VRAM (offscreen, 32 MB in), guarded and write-combined */
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <fcntl.h>
#include <sys/mman.h>
#include <time.h>
static double now(void){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec+t.tv_nsec/1e9;}
int main(void){const char*n[]={"resource0","resource0_wc"};size_t sz=9216000/4096*4096;uint32_t*src=aligned_alloc(4096,sz);memset(src,0x5a,sz);
for(int k=0;k<2;k++){char p[99];sprintf(p,"/sys/bus/pci/devices/0000:0a:00.0/%s",n[k]);int f=open(p,O_RDWR);void*m=mmap(0,sz,PROT_READ|PROT_WRITE,MAP_SHARED,f,32<<20);if(m==MAP_FAILED){perror(p);continue;}
double t=now();{volatile uint32_t*d=m;for(size_t i=0;i<sz/4;i++)d[i]=((volatile uint32_t*)src)[i];}__sync_synchronize();double a=now()-t;
t=now();{volatile uint64_t*d=m;for(size_t i=0;i<sz/8;i++)d[i]=((volatile uint64_t*)src)[i];}__sync_synchronize();double b=now()-t;
printf("%-13s 32-bit %5.0f MB/s (%.0f ms per full screen)   64-bit %5.0f MB/s (%.0f ms)\n",n[k],sz/a/1e6,a*1e3,sz/b/1e6,b*1e3);}return 0;}
