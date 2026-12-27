import re,sys
s=open('/work/src/linux-7.3.10/drivers/gpu/drm/sysfb/ofdrm.c').read()
defs='\n'.join(l for l in s.split('\n') if re.match(r'#define\s+(AVIVO_|OFDRM_GAMMA)',l))
def fn(name):
    m=re.search(r'^static [^\n;]*\b'+name+r'\(.*?^}',s,re.S|re.M); return m[0]
body=fn('ofdrm_avivo_test_big_endian')+'\n'+fn('ofdrm_avivo_setup_scanout')
lut=fn('ofdrm_avivo_cmap_write')
open('/tmp/mock.c','w').write(r'''
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <stdbool.h>
#include <errno.h>
typedef uint32_t u32; typedef uint64_t u64; typedef uint8_t u8; typedef uint64_t resource_size_t;
#define __iomem
#define BIT(n) (1u<<(n))
#define PAGE_SIZE 4096
#define ALIGN(x,a) (((x)+(a)-1)&~((a)-1))
#define OF_BAD_ADDR ((u64)-1)
#define DRM_FORMAT_XRGB8888 0x34325258
#define DRM_FORMAT_BGRX8888 0x34325842
#define mb() __sync_synchronize()
#define drm_info(d,f,...) do{ if(verbose) printf("   info: " f,##__VA_ARGS__);}while(0)
#define drm_warn(d,f,...) printf("   warn: " f,##__VA_ARGS__)
#define pa llx
static int verbose=1;
struct device_node{int x;}; struct drm_device{void*dev;}; struct drm_format_info{u32 format;}; struct pci_dev{int x;};
struct ofdrm_device; struct funcs{void(*cmap_write)(struct ofdrm_device*,unsigned char,unsigned char,unsigned char,unsigned char);};
struct ofdrm_device{struct{struct drm_device dev;}sysfb; void*cmap_base; const struct funcs*funcs;};
static u8 *vram; static u32 reg[0x4000]; static char mmio_tag[0x10000]; static u32 mc_base,lut[2][256]; static bool swapper_works=true; static u64 V=0x90000000ull,VL=0x10000000;
static struct pci_dev P; static struct pci_dev*ofdrm_avivo_get_pci_dev(struct device_node*n){return &P;}
#define pci_resource_start(p,b) ((b)==0?V:0xa0000000ull)
#define pci_resource_len(p,b) ((b)==0?VL:0x10000ull)
#define pci_dev_put(p)
static void*devm_ioremap(void*d,u64 a,u64 l){return mmio_tag;}
static void*ioremap(u64 a,u64 l){return vram+(a-V);}
#define iounmap(x)
static u32 gpu_rd(u32 o){return vram[o]|vram[o+1]<<8|vram[o+2]<<16|(u32)vram[o+3]<<24;}
static u32 readl(const void*a){u32 o=(const char*)a-mmio_tag; if(o==4) return gpu_rd(reg[0]&0x7fffffff); return reg[o/4];}
static void writel(u32 v,void*a){u32 o=(char*)a-mmio_tag; reg[o/4]=v; if(o==0x6494) lut[reg[0x6480/4]&1][reg[0x6488/4]&255]=v;}
static void writeb(u8 v,void*a){writel(v,a);}
static bool sw(void){return swapper_works && (reg[0xb00/4]&(1u<<21));}
static u32 __raw_readl(const void*a){u8 b[4];memcpy(b,a,4); if(sw()){u8 t=b[0];b[0]=b[3];b[3]=t;t=b[1];b[1]=b[2];b[2]=t;} u32 v;memcpy(&v,b,4);return v;}
static void __raw_writel(u32 v,void*a){u8 b[4];memcpy(b,&v,4); if(sw()){u8 t=b[0];b[0]=b[3];b[3]=t;t=b[1];b[1]=b[2];b[2]=t;} memcpy(a,b,4);}
static const struct drm_format_info F[2]={{DRM_FORMAT_XRGB8888},{DRM_FORMAT_BGRX8888}};
static const struct drm_format_info*drm_format_info(u32 f){return &F[f==DRM_FORMAT_BGRX8888];}
'''+defs+'\n'+lut.replace('unsigned char index,','unsigned char index,')+'\n'+body.replace('%pa','%pp').replace('"R5xx vram=%pp','"R5xx vram=%p')+r'''
static const struct funcs fn={ofdrm_avivo_cmap_write};
static int fails; 
#define CHECK(c) do{ if(!(c)){fails++; printf("   FAIL line %d: %s\n",__LINE__,#c);} }while(0)
static void head(int c,u32 surf,int w,int h){u32 o=c*0x800; reg[(0x6080+o)/4]=1|0x10000; reg[(0x6100+o)/4]=1; reg[(0x6104+o)/4]=0; reg[(0x6110+o)/4]=mc_base+surf; reg[(0x6120+o)/4]=ALIGN(w,256); reg[(0x6134+o)/4]=w; reg[(0x6138+o)/4]=h;}
static int run(const char*n,int w,int h,u64 of,int*rc,u64*fb,int*lb,const struct drm_format_info**f,struct ofdrm_device*o){printf("== %s\n",n); memset(o,0,sizeof*o); o->funcs=&fn; struct device_node d; *lb=ALIGN(w,256); *f=0; *fb=0; *rc=ofdrm_avivo_setup_scanout(o,&d,w,h,of,fb,lb,f); return *rc;}
static void reset(u32 mc){memset(reg,0,sizeof reg); memset(lut,0,sizeof lut); memset(vram,0x5a,0x1000000); reg[0xf8/4]=0x10000000; mc_base=mc; reg[0x134/4]=(((mc+0x0fffffff)>>16)<<16)|(mc>>16);}
int main(void){ vram=malloc(0x10000000); struct ofdrm_device o; int rc,lb; u64 fb; const struct drm_format_info*f; const u32 one=1; printf("host is %s-endian\n",*(const u8*)&one?"little":"big");
 reset(0); head(0,0,1680,1050); run("single 1680x1050 at start of VRAM, MC 0",1680,1050,V,&rc,&fb,&lb,&f,&o); CHECK(!rc&&fb==V&&lb==1728*4&&f->format==DRM_FORMAT_BGRX8888&&reg[0x6104/4]==2&&reg[0x6120/4]==1728&&!(reg[0x6144/4]&(1<<16))); CHECK(vram[0]==0x5a&&vram[3]==0x5a);
  for(int i=0;i<256;i++) CHECK(lut[0][i]==(u32)((i<<22)|(i<<12)|(i<<2))&&lut[1][i]==lut[0][i]);
  __raw_writel(0x00ff0000,vram); CHECK(gpu_rd(0)==0x00ff0000); /* a red big-endian pixel is red for the GPU */
 reset(0x90000000); head(1,0x8000,2560,1600); run("second head, 2560x1600, MC base = PCI address, offset 0x8000",2560,1600,V+0x8000,&rc,&fb,&lb,&f,&o); CHECK(!rc&&fb==V+0x8000&&lb==2560*4&&reg[0x6904/4]==2&&reg[0x6104/4]==0);
 reset(0); head(0,0,1920,1200); head(1,0x300000,1280,1024); run("two monitors, second buffer overlaps",1920,1200,V,&rc,&fb,&lb,&f,&o); CHECK(!rc&&reg[0x6900/4]==0&&reg[0x6100/4]==1);
 reset(0); head(0,0,1920,1200); head(1,0x2000000,1280,1024); run("two monitors, no overlap",1920,1200,V,&rc,&fb,&lb,&f,&o); CHECK(!rc&&reg[0x6900/4]==1);
 reset(0); head(0,0x100000,1920,1080); run("firmware gives no address",1920,1080,OF_BAD_ADDR,&rc,&fb,&lb,&f,&o); CHECK(!rc&&fb==V+0x100000);
 reset(0); swapper_works=false; head(0,0,1920,1080); run("byte swapper has no effect",1920,1080,V,&rc,&fb,&lb,&f,&o); CHECK(!rc&&f->format==DRM_FORMAT_XRGB8888); swapper_works=true;
 reset(0); run("no head active",1920,1080,V,&rc,&fb,&lb,&f,&o); CHECK(rc==-ENODEV&&reg[0x6104/4]==0);
 reset(0); reg[0xf8/4]=0xffffffff; head(0,0,1920,1080); run("registers unreadable",1920,1080,V,&rc,&fb,&lb,&f,&o); CHECK(rc==-EIO);
 printf(fails?"%d FAILED\n":"ALL OK\n",fails); return !!fails; }
''')
