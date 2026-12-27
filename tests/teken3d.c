/* teken3d.c look|upload|draw|fix+ps3+reset [pipes] ("clean" = zero every known 3D register, then reset, so nothing starts from power-on garbage; "clk" = force the 3D clocks on; "ps3" = clear the R500-only PS3 registers, "reset" = soft reset of all 3D blocks after that; "fix" = first write the 3D registers that only the PC ROM init sets, then draw; works without radeon loaded): one rectangle by direct register writes (no driver, no command processor), checking after every write whether the 3D engine is still alive */
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <fcntl.h>
#include <unistd.h>
#include <sys/mman.h>
#include <endian.h>
#include "radeon_reg.h"
static volatile uint32_t *R; static volatile uint32_t *F; static const char *stage="start"; static int n;
static uint32_t rd(uint32_t r){return le32toh(R[r/4]);}
static void wait_idle(uint32_t r,uint32_t v){uint32_t s=0;for(int i=0;i<2000;i++){s=rd(0xe40);if(!(s>>31)&&(s&0x7f)>=0x40)return;usleep(50);}printf("STUCK in stage '%s' after write %d: %04x=%08x  RBBM_STATUS %08x\n",stage,n,r,v,s);fflush(stdout);exit(3);}
static void W(uint32_t r,uint32_t v){R[r/4]=htole32(v);__sync_synchronize();n++;wait_idle(r,v);}
static void Wn(uint32_t r,uint32_t v){R[r/4]=htole32(v);__sync_synchronize();n++;}
static void S(const char*s){printf("ok: %-22s RBBM %08x\n",stage,rd(0xe40));fflush(stdout);stage=s;}
static uint32_t pll(int i){R[2]=htole32(i&0x3f);__sync_synchronize();return rd(0xc);}
static uint32_t mcr(int i){R[0x70/4]=htole32(0x7f0000|i);__sync_synchronize();uint32_t v=rd(0x74);R[0x70/4]=0;__sync_synchronize();return v;}
static void look(const char*t){static const int r[]={0x170c,0x208c,0x2140,0x2080,0x4018,0x4024,0x4124,0x4128,0x402c,0x4274,0x429c,0x42c8,0x4614,0x4000,0x4004,0x4008,0x4020,0x4114,0x4118,0x411c,0x4120,0x4258,0x4210,0x4218,0x4220,0x42cc,0x4284,0x0c54,0x0c5c,0x130,0x134,0xb00};printf("%s:",t);for(unsigned i=0;i<sizeof r/4;i++)printf(" %04x=%08x",r[i],rd(r[i]));printf("\n  pll:");static const int p[]={0,4,8,0xa,0xb,0xc,0xd,0xf,0x10,0x11,0x12,0x13,0x14,0x15,0x16,0x17,0x18,0x19,0x1a,0x1b,0x1c,0x1d,0x1e,0x26,0x27,0x28};for(unsigned i=0;i<sizeof p/4;i++)printf(" %02x=%08x",p[i],pll(p[i]));printf("\n  mc:");for(int i=0;i<12;i++)printf(" %02x=%08x",i,mcr(i));printf("\n");fflush(stdout);}
static const uint16_t leeg[]={0x4000,0x4004,0x4008,0x4010,0x4014,0x4018,0x401c,0x4020,0x4074,0x4078,0x407c,0x4080,0x4084,0x4088,0x408c,0x4090,0x4094,0x4098,0x409c,0x40a0,0x40a4,0x40a8,0x40ac,0x40b0,0x4104,0x4114,0x4118,0x411c,0x4120,0x4200,0x4204,0x4208,0x420c,0x4214,0x421c,0x4230,0x4234,0x4238,0x4258,0x4260,0x4264,0x4268,0x4278,0x427c,0x4280,0x4288,0x428c,0x4290,0x4294,0x4298,0x42a0,0x42a4,0x42a8,0x42ac,0x42b0,0x42b4,0x42b8,0x42c0,0x42c4,0x4300,0x4304,0x4320,0x4324,0x4328,0x432c,0x4330,0x4334,0x4338,0x433c,0x4340,0x4344,0x4348,0x434c,0x4350,0x4354,0x4358,0x435c,0x43a4,0x43a8,0x43b0,0x43b4,0x43b8,0x43bc,0x43c0,0x43c4,0x43c8,0x43cc,0x43d0,0x43e0,0x43e4,0x43e8,0x4440,0x4444,0x4448,0x444c,0x4450,0x4454,0x4458,0x445c,0x4460,0x4464,0x4468,0x446c,0x4470,0x4474,0x4478,0x447c,0x4580,0x4584,0x4588,0x458c,0x4590,0x4594,0x4598,0x459c,0x45a0,0x45a4,0x45a8,0x45ac,0x45b0,0x45b4,0x45b8,0x45bc,0x45c0,0x45c4,0x45c8,0x45cc,0x45d0,0x45d4,0x45d8,0x45dc,0x45e0,0x45e4,0x45e8,0x45ec,0x45f0,0x45f4,0x45f8,0x45fc,0x4600,0x4604,0x4620,0x4624,0x4630,0x4634,0x4638,0x4640,0x4644,0x4648,0x464c,0x4650,0x4654,0x4658,0x465c,0x4660,0x4664,0x4668,0x466c,0x4670,0x4674,0x4678,0x467c,0x46a4,0x46a8,0x46ac,0x46b0,0x46b4,0x46c0,0x46c4,0x4bc0,0x4bc4,0x4bc8,0x4bcc,0x4bd0,0x4bd4,0x4bd8,0x4be0,0x4e00,0x4e04,0x4e08,0x4e0c,0x4e10,0x4e14,0x4e18,0x4e1c,0x4e20,0x4e24,0x4e28,0x4e2c,0x4e30,0x4e34,0x4e38,0x4e3c,0x4e40,0x4e44,0x4e48,0x4e50,0x4e54,0x4e58,0x4e5c,0x4e60,0x4e64,0x4e68,0x4e6c,0x4e70,0x4e74,0x4e78,0x4e7c,0x4e88,0x4ea0,0x4ea4,0x4ef8,0x4efc,0x4f00,0x4f04,0x4f08,0x4f10,0x4f14,0x4f1c,0x4f20,0x4f24,0x4f28,0x4f30,0x4f34,0x4f44,0x4f54,0x4f58,0x4fd4};
static void pllw(int i,uint32_t v){R[2]=htole32((i&0x3f)|0x80);__sync_synchronize();R[3]=htole32(v);__sync_synchronize();R[2]=0;__sync_synchronize();rd(8);}
static void reset(const char*t){R[0xf0/4]=htole32(1<<2|1<<13);__sync_synchronize();rd(0xf0);usleep(20000);uint32_t in=rd(0x425c);R[0xf0/4]=0;__sync_synchronize();rd(0xf0);usleep(20000);uint32_t s=rd(0xe40);printf("reset %s: units idle at that moment %08x, RBBM %08x\n",t,in,s);fflush(stdout);if(s>>31){printf("busy after reset, stopping\n");exit(5);}}
static uint32_t fl(float f){uint32_t u;memcpy(&u,&f,4);return u;}
int main(int c,char**a){
 int f=open("/sys/bus/pci/devices/0000:0a:00.0/resource2",O_RDWR);R=mmap(0,0x10000,3,MAP_SHARED,f,0);
 int g=open("/sys/bus/pci/devices/0000:0a:00.0/resource0",O_RDWR);F=mmap(0,1<<20,3,MAP_SHARED,g,32<<20); if(R==MAP_FAILED||F==MAP_FAILED){perror("map");return 1;}
 look("found"); if(c<2||!strcmp(a[1],"look"))return 0;
 if(rd(0xe40)==0xffffffff||rd(0xe40)>>31){printf("card gone or already stuck\n");return 4;}
 uint32_t base=(mcr(4)&0xffff)<<16; printf("framebuffer starts at card address %08x\n",base);
 if(strstr(a[1],"ps3")){Wn(0x4114,0);Wn(0x4118,0);Wn(0x411c,0);Wn(0x4120,0);Wn(0x4258,0);wait_idle(0x4258,0);}
 if(strstr(a[1],"fix")){Wn(0x402c,(rd(0x402c)&0x3ffff)|0x40000);Wn(0x170c,rd(0x170c)|0x80000000);Wn(0x4024,0xffffffff);Wn(0x429c,0x400);Wn(0x4614,0x401);Wn(0x208c,0);wait_idle(0x208c,0);look("after fix");}
 if(strstr(a[1],"reset")){R[0xf0/4]=htole32(1<<2|1<<13);__sync_synchronize();rd(0xf0);usleep(20000);R[0xf0/4]=0;__sync_synchronize();rd(0xf0);usleep(20000);wait_idle(0xf0,0);look("after reset");
  if(strstr(a[1],"ps3")){Wn(0x4114,0);Wn(0x4118,0);Wn(0x411c,0);Wn(0x4120,0);Wn(0x4258,0);wait_idle(0x4258,0);} if(strstr(a[1],"fix")){Wn(0x4024,0xffffffff);Wn(0x429c,0x400);Wn(0x4614,0x401);wait_idle(0x4614,0);}}
 if(strstr(a[1],"clk")){static const int q[]={0x10,0x12,0x14,0x15,0x16,0x17,0x18,0x19,0x1a,0x1b,0x1c};for(unsigned i=0;i<sizeof q/4;i++)pllw(q[i],pll(q[i])|1);pllw(0xd,0xf1);usleep(5000);look("after clocks forced on");}
 if(strstr(a[1],"rom")){ /* what the maker's ROM does at start: add one bit to 402c and 170c, power the pipes, FIFO sizes, reset the 3D pipe */
  Wn(0x402c,(rd(0x402c)&0x3ffff)|0x40000);Wn(0x170c,rd(0x170c)|0x80000000);wait_idle(0x170c,0);uint32_t p0=pll(0xd),cur=rd(0x170c);pllw(0xd,(p0&0xfffefff0)|1<<((cur>>2)&3));usleep(1000);
  Wn(0x4024,0xffffffff);Wn(0x429c,0x400);usleep(1000);wait_idle(0x429c,0);Wn(0x4614,0x401);Wn(0x208c,0);wait_idle(0x208c,0);printf("rom steps done: 402c %08x 170c %08x pll 0d %08x->%08x 4024 %08x RBBM %08x\n",rd(0x402c),rd(0x170c),p0,pll(0xd),rd(0x4024),rd(0xe40));fflush(stdout);}
 if(strstr(a[1],"zero")){for(unsigned i=0;i<sizeof leeg/2;i++)if(leeg[i]!=0x4018)Wn(leeg[i],0);wait_idle(0x4fff,0);Wn(0x429c,0x400);usleep(1000);wait_idle(0x429c,0);Wn(0x42c8,0xf);Wn(0x4274,0xf);wait_idle(0x4274,0);printf("zeroed, RBBM %08x\n",rd(0xe40));fflush(stdout);}
 if(strstr(a[1],"idle")){Wn(0x425c,0);usleep(1000);printf("idle units now %08x\n",rd(0x425c));fflush(stdout);}
 if(strstr(a[1],"clean")){reset("1 (fresh)");reset("2 (nothing changed)");for(unsigned i=0;i<sizeof leeg/2;i++)Wn(leeg[i],0);wait_idle(0x4fff,0);Wn(0x429c,0x400);Wn(0x4024,0xffffffff);Wn(0x4128,0xff);Wn(0x402c,(rd(0x402c)&0x3ffff)|0x40000);Wn(0x42c8,0xf);Wn(0x4018,0x1f);Wn(0x4274,0xf);wait_idle(0x4274,0);reset("3 (registers cleaned)");reset("4 (again)");for(unsigned i=0;i<sizeof leeg/2;i++)if(leeg[i]!=0x4018)Wn(leeg[i],0);wait_idle(0x4ffe,0);look("after clean");}
 int pipes=c>2?atoi(a[2]):4; uint32_t pc=(int[]){0,0,3,6,7}[pipes];
 for(int i=0;i<256*64;i++)F[i]=0; printf("pipe select %08x, 2D pipes %08x, pll 0d %08x\n",rd(0x402c),rd(0x170c),pll(0xd)); printf("RBBM %08x CP_STAT %08x VAP_CNTL_STATUS %08x\n",rd(0xe40),rd(0x7c0),rd(0x2140));
 S("pipes"); W(R300_RB3D_DSTCACHE_CTLSTAT,0xa); W(0x4f18,3); W(0x401c,0); W(0x4008,0); W(0x42c8,(1<<pipes)-1); W(0x170c,rd(0x170c)|0x80000000); W(0x4018,0x11|pc<<1); W(0x4020,0); W(0x4010,0x66666666); W(0x4014,0x6666666); W(R300_GA_ENHANCE,3);
 printf("   tile config now %08x, reg dest %08x\n",rd(0x4018),rd(0x42c8));
 S("setup GA/SU"); W(R300_GA_POLY_MODE,0x120); W(R300_GA_ROUND_MODE,5); W(R300_GA_COLOR_CONTROL,0xaaaa); W(R300_GA_OFFSET,0); W(0x42a0,0); W(0x42b4,0); W(0x42b8,0); W(0x42c0,0x4b7fffff); W(0x42c4,0);
 S("setup SC"); W(0x43a4,0x1c); W(0x43a8,0x2da49525); W(0x43e8,0xffffff); W(0x43d0,0xaaaa); /* R500 counts from 0; the offset of 1440 is only for R300/R400 */ W(0x43e0,0); W(0x43e4,255|(63<<13)); for(int i=0;i<4;i++){W(0x43b0+i*8,0);W(0x43b4+i*8,4080|(4080<<13));}
 S("setup VAP"); W(R300_VAP_VTX_STATE_CNTL,0); W(R300_VAP_PVS_STATE_FLUSH_REG,0); W(R300_VAP_CNTL_STATUS,R300_PVS_BYPASS); W(R300_VAP_CNTL,(10<<R300_PVS_NUM_SLOTS_SHIFT)|(5<<R300_PVS_NUM_CNTLRS_SHIFT)|(5<<R300_VF_MAX_VTX_NUM_SHIFT)|(8<<R300_PVS_NUM_FPUS_SHIFT)); W(R300_VAP_PVS_STATE_FLUSH_REG,0); W(R300_VAP_VTE_CNTL,R300_VTX_XY_FMT|R300_VTX_Z_FMT); W(R300_VAP_PSC_SGN_NORM_CNTL,0); W(R300_VAP_CLIP_CNTL,R300_CLIP_DISABLE); W(R300_VAP_VTX_SIZE,4); W(0x2134,0xffffff); W(0x2138,0);
 W(R300_VAP_PROG_STREAM_CNTL_EXT_0,0xf688f688);
 W(R300_VAP_PROG_STREAM_CNTL_0,(R300_DATA_TYPE_FLOAT_2<<R300_DATA_TYPE_0_SHIFT)|(0<<R300_DST_VEC_LOC_0_SHIFT)|R300_SIGNED_0|(R300_DATA_TYPE_FLOAT_2<<R300_DATA_TYPE_1_SHIFT)|(6<<R300_DST_VEC_LOC_1_SHIFT)|R300_LAST_VEC_1|R300_SIGNED_1);
 W(R300_VAP_OUT_VTX_FMT_0,R300_VTX_POS_PRESENT); W(R300_VAP_OUT_VTX_FMT_1,2<<R300_TEX_0_COMP_CNT_SHIFT);
 S("setup RS"); W(R500_RS_IP_0,(0<<R500_RS_IP_TEX_PTR_S_SHIFT)|(1<<R500_RS_IP_TEX_PTR_T_SHIFT)|(R500_RS_IP_PTR_K0<<R500_RS_IP_TEX_PTR_R_SHIFT)|(R500_RS_IP_PTR_K1<<18)); W(R300_RS_COUNT,2|R300_RS_COUNT_HIRES_EN); W(R300_RS_INST_COUNT,0); W(R500_RS_INST_0,R500_RS_INST_TEX_CN_WRITE);
 S("setup US"); W(R500_US_CONFIG,2); W(R500_US_FC_CTRL,0); W(R300_US_PIXSIZE,1); W(R500_US_CODE_ADDR,0); W(R500_US_CODE_RANGE,0); W(R500_US_CODE_OFFSET,0); W(R300_US_OUT_FMT_0,R300_OUT_FMT_C4_8|R300_OUT_FMT_C0_SEL_BLUE|R300_OUT_FMT_C1_SEL_GREEN|R300_OUT_FMT_C2_SEL_RED|R300_OUT_FMT_C3_SEL_ALPHA); for(int i=1;i<4;i++)W(R300_US_OUT_FMT_0+4*i,15); W(R300_US_W_FMT,0);
 S("upload pixel program"); W(R500_GA_US_VECTOR_INDEX,R500_US_VECTOR_INST_INDEX(0));
 W(R500_GA_US_VECTOR_DATA,R500_INST_TYPE_OUT|R500_INST_TEX_SEM_WAIT|R500_INST_LAST|R500_INST_RGB_OMASK_R|R500_INST_RGB_OMASK_G|R500_INST_RGB_OMASK_B|R500_INST_ALPHA_OMASK|R500_INST_RGB_CLAMP|R500_INST_ALPHA_CLAMP);
 W(R500_GA_US_VECTOR_DATA,0); W(R500_GA_US_VECTOR_DATA,0);
 W(R500_GA_US_VECTOR_DATA,R500_ALU_RGB_SEL_A_SRC0|R500_ALU_RGB_R_SWIZ_A_1|R500_ALU_RGB_G_SWIZ_A_0|R500_ALU_RGB_B_SWIZ_A_1|R500_ALU_RGB_SEL_B_SRC1|R500_ALU_RGB_R_SWIZ_B_1|R500_ALU_RGB_G_SWIZ_B_1|R500_ALU_RGB_B_SWIZ_B_1);
 W(R500_GA_US_VECTOR_DATA,R500_ALPHA_OP_MAD|R500_ALPHA_SEL_A_SRC0|R500_ALPHA_SWIZ_A_1|R500_ALPHA_SEL_B_SRC1|R500_ALPHA_SWIZ_B_1);
 W(R500_GA_US_VECTOR_DATA,R500_ALU_RGBA_OP_MAD|R500_ALU_RGBA_R_SWIZ_0|R500_ALU_RGBA_G_SWIZ_0|R500_ALU_RGBA_B_SWIZ_0|R500_ALU_RGBA_A_SWIZ_0);
 S("setup FG/RB/ZB"); W(0x4bc0,0); W(0x4bd4,0); W(0x4bd8,0); W(0x4e00,0); W(0x4e04,0); W(0x4e08,0); W(0x4e0c,0xf); W(0x4e18,0); W(0x4e50,0); W(0x4e88,0); W(0x4f00,0); W(0x4f04,0); W(0x4f14,0); W(0x4f1c,0); W(R300_RB3D_COLOROFFSET0,base+(32<<20)); W(0x4e38,256|(6<<21)); W(0x4ea0,0); W(0x4ea4,0xffffffff); W(R300_TX_ENABLE,0); W(R300_TX_INVALTAGS,0);
 S("draw"); if(strstr(a[1],"upload")){S("");return 0;}
 float v[4][4]={{0,0,0,0},{0,64,0,1},{256,64,1,1},{256,0,1,0}};
 Wn(0x2084,(4<<16)|(3<<4)|13); for(int i=0;i<4;i++)for(int k=0;k<4;k++)Wn(0x2000+k*4,fl(v[i][k]+(k<2?0:0)));
 wait_idle(0x2084,0); S("flush"); W(R300_RB3D_DSTCACHE_CTLSTAT,0xa); W(0x4f18,3); W(0x1720,(1<<16)|(1<<17)); S("");
 int good=0,other=0;uint32_t ex=0;for(int i=0;i<256*64;i++){uint32_t p=le32toh(F[i]);if(p==0xffff00ff||p==0xff00ffff)good++;else if(p){other++;ex=p;}} printf("pixels right %d of %d, other %d (e.g. %08x)\n",good,256*64,other,ex);
 for(int y=0;y<64;y+=8){for(int x=0;x<256;x+=8)putchar(le32toh(F[y*256+x])?'#':'.');putchar('\n');}
 return 0;}
