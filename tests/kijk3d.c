/* kijk3d.c: after a hang, look at the target rectangle in card memory and at the bus status only (no 3D registers, those can freeze the Mac) */
#include <stdio.h>
#include <stdint.h>
#include <fcntl.h>
#include <endian.h>
#include <sys/mman.h>
int main(void){int f=open("/sys/bus/pci/devices/0000:0a:00.0/resource2",O_RDWR),g=open("/sys/bus/pci/devices/0000:0a:00.0/resource0",O_RDWR);volatile uint32_t*R=mmap(0,0x10000,3,MAP_SHARED,f,0),*F=mmap(0,1<<20,3,MAP_SHARED,g,32<<20);if(R==MAP_FAILED||F==MAP_FAILED){perror("map");return 1;}
for(int i=0;i<3;i++)printf("RBBM %08x ",le32toh(R[0xe40/4]));printf("\n");int n=0;for(int i=0;i<256*256;i++){uint32_t p=le32toh(F[i]);if(p&&i<256*64){if(n<12)printf("x %d y %d = %08x\n",i%256,i/256,p);n++;}}printf("non-empty pixels in the rectangle: %d of %d\n",n,256*64);}
