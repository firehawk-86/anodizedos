/* SPDX-License-Identifier: GPL-2.0 OR MIT */
/* Just enough of the kernel to compile the unmodified radeon ATOM files in
 * user space. Register access ends in ../model.c. */
#ifndef KSTUB_H
#define KSTUB_H
#include <stdint.h>
#include <stddef.h>
#include <stdbool.h>
#include <stdarg.h>
#include <string.h>
#include <strings.h>
#include <stdio.h>
#include <stdlib.h>
#include <errno.h>
#include <endian.h>
/* glibc always defines this; for the kernel it means "this machine is" */
#undef __BIG_ENDIAN
#ifndef __LITTLE_ENDIAN
#define __LITTLE_ENDIAN 1234
#endif
#include <sys/types.h>
#undef __BIG_ENDIAN
#if __BYTE_ORDER__ == __ORDER_BIG_ENDIAN__	/* make CC=powerpc64-linux-gnu-gcc: the same tests on a CPU like the G5's */
#undef __LITTLE_ENDIAN
#define __BIG_ENDIAN 4321
#endif

typedef uint8_t u8, __u8; typedef uint16_t u16, __u16; typedef uint32_t u32, __u32;
typedef uint64_t u64; typedef unsigned long long __u64;
typedef int8_t s8, __s8; typedef int16_t s16, __s16; typedef int32_t s32, __s32;
typedef int64_t s64; typedef long long __s64;
typedef u16 __le16; typedef u32 __le32; typedef u64 __le64; typedef u32 __be32; typedef u16 __be16;
typedef u64 dma_addr_t; typedef u64 resource_size_t; typedef u64 phys_addr_t; typedef unsigned gfp_t;
typedef long long loff_t_; typedef unsigned int uint;
#define __user
#define __iomem
#define __rcu
#define __init
#define __exit
#define __force
#define __packed __attribute__((packed))
#define __aligned(x) __attribute__((aligned(x)))
#define __printf(a, b) __attribute__((format(printf, a, b)))
#define __maybe_unused __attribute__((unused))
#define __counted_by(x)
#define fallthrough __attribute__((fallthrough))
#define likely(x) (x)
#define unlikely(x) (x)
#define BIT(n) (1UL << (n))
#define ARRAY_SIZE(a) (sizeof(a) / sizeof((a)[0]))
#define container_of(p, t, m) ((t *)((char *)(p) - offsetof(t, m)))
#define min(a, b) ({ __auto_type _a = (a); __auto_type _b = (b); _a < _b ? _a : _b; })
#define max(a, b) ({ __auto_type _a = (a); __auto_type _b = (b); _a > _b ? _a : _b; })
#define min_t(t, a, b) min((t)(a), (t)(b))
#define max_t(t, a, b) max((t)(a), (t)(b))
#define clamp(v, l, h) min(max(v, l), h)
#define abs_diff(a, b) ((a) > (b) ? (a) - (b) : (b) - (a))
#define DIV_ROUND_UP(n, d) (((n) + (d) - 1) / (d))
#define DIV_ROUND_CLOSEST(x, d) ({ typeof(x) _x = (x); typeof(d) _d = (d); \
	(((typeof(x))-1) > 0 || ((typeof(d))-1) > 0 || (((_x) > 0) == ((_d) > 0))) ? (((_x) + ((_d) / 2)) / (_d)) : (((_x) - ((_d) / 2)) / (_d)); })
#define ALIGN(x, a) (((x) + (a) - 1) & ~((typeof(x))(a) - 1))
#define do_div(n, b) ({ u32 _r = (n) % (b); (n) = (n) / (b); _r; })
static inline u64 div_u64(u64 n, u32 d) { return n / d; }
static inline u64 div64_u64(u64 n, u64 d) { return n / d; }
static inline s64 div64_s64(s64 n, s64 d) { return n / d; }
static inline s64 div_s64(s64 n, s32 d) { return n / d; }
static inline u64 div_u64_rem(u64 n, u32 d, u32 *r) { *r = n % d; return n / d; }
static inline u32 lower_32_bits(u64 v) { return v; }
static inline u32 upper_32_bits(u64 v) { return v >> 32; }
static inline int fls64(u64 v) { return v ? 64 - __builtin_clzll(v) : 0; }
static inline unsigned long gcd(unsigned long a, unsigned long b)
{ while (b) { unsigned long t = a % b; a = b; b = t; } return a; }
static inline u32 hweight32(u32 v) { return __builtin_popcount(v); }
#undef ffs
#define ffs(x) __builtin_ffs(x)
#define swap(a, b) do { typeof(a) _t = (a); (a) = (b); (b) = _t; } while (0)
#define cpu_to_le16 htole16
#define cpu_to_le32 htole32
#define le16_to_cpu le16toh
#define le32_to_cpu le32toh
#define __cpu_to_le32 htole32
#define get_unaligned_le16(p) ({ const u8 *_p = (const u8 *)(p); (u16)(_p[0] | _p[1] << 8); })
#define get_unaligned_le32(p) ({ const u8 *_p = (const u8 *)(p); (u32)_p[0] | _p[1] << 8 | _p[2] << 16 | (u32)_p[3] << 24; })

/* log */
extern int kstub_verbose;
#define printk(...) do { if (kstub_verbose) printf("" __VA_ARGS__); } while (0)
/* atom.c reports its own trouble with pr_info: count that as an error */
#define pr_info(f, ...) do { if (strstr(f, "out of range") || strstr(f, "implemented") || strstr(f, "Bad ") || \
	strstr(f, "Unknown") || strstr(f, "Undefined") || strstr(f, "Invalid")) kstub_errors++; \
	printk(f, ##__VA_ARGS__); } while (0)
#define pr_warn printk
#define pr_err printk
#define pr_cont printk
#define KERN_DEBUG
#define KERN_CONT
#define KERN_INFO
extern int kstub_errors;
#define DRM_ERROR(...) do { kstub_errors++; printk("ERROR " __VA_ARGS__); } while (0)
#define DRM_INFO printk
#define DRM_WARN printk
#define DRM_DEBUG(...) do { } while (0)
#define DRM_DEBUG_KMS(...) do { } while (0)
#define DRM_DEBUG_DRIVER(...) do { } while (0)
#define dev_err(d, ...) DRM_ERROR(__VA_ARGS__)
#define dev_warn(d, ...) printk(__VA_ARGS__)
#define dev_info(d, ...) printk(__VA_ARGS__)
#define drm_dbg_kms(d, ...) do { } while (0)
#define WARN_ON(x) ({ bool _w = !!(x); if (_w) { kstub_errors++; printk("WARN %s\n", #x); } _w; })
#define WARN_ON_ONCE WARN_ON
#define WARN(x, ...) WARN_ON(x)
#define WARN_ONCE(x, ...) WARN_ON(x)
#define BUG_ON(x) do { if (x) abort(); } while (0)
#define BUG() abort()

/* memory, time, locks */
#define GFP_KERNEL 0
#define kzalloc(n, g) calloc(1, n)
#define kmalloc(n, g) malloc(n)
#define kcalloc(n, s, g) calloc(n, s)
#define kzalloc_obj(p, ...) calloc(1, sizeof(p))
#define kzalloc_objs(p, n, ...) calloc(n, sizeof(p))
#define kmalloc_obj(p, ...) malloc(sizeof(p))
#define kmalloc_objs(p, n, ...) malloc((n) * sizeof(p))
#define kmemdup(p, n, g) memcpy(malloc(n), p, n)
#define kfree(p) free((void *)(p))
extern unsigned long jiffies;                   /* model time, 1 per ms */
void model_delay(unsigned int us);
#define udelay(n) model_delay(n)
#define mdelay(n) model_delay((n) * 1000)
#define msleep(n) model_delay((n) * 1000)
#define time_after(a, b) ((long)((b) - (a)) < 0)
#define jiffies_to_msecs(j) (j)
#define msecs_to_jiffies(j) (j)
#define usecs_to_jiffies(j) (j)
#define HZ 1000
#define drm_can_sleep() true
#define str_yes_no(v) ((v) ? "yes" : "no")
static inline ssize_t strscpy_(char *d, const char *s, size_t n) { snprintf(d, n, "%s", s); return strlen(d); }
#define strscpy(d, s, ...) strscpy_(d, s, sizeof(d))
struct mutex { int n; };
#define mutex_init(m) ((m)->n = 0)
static inline void mutex_lock(struct mutex *m) { if (m->n++) abort(); }
static inline void mutex_unlock(struct mutex *m) { if (--m->n) abort(); }
typedef struct { int n; } spinlock_t;
#define spin_lock_irqsave(l, f) ((void)(f), (void)(l))
#define spin_unlock_irqrestore(l, f) ((void)(f), (void)(l))
typedef struct { int counter; } atomic_t; typedef struct { s64 counter; } atomic64_t;
struct list_head { struct list_head *next, *prev; };
#define INIT_LIST_HEAD(l) ((l)->next = (l)->prev = (l))
#define list_empty(l) ((l)->next == (l))
static inline void list_add_tail(struct list_head *n, struct list_head *h)
{ n->prev = h->prev; n->next = h; h->prev->next = n; h->prev = n; }
#define list_for_each_entry(p, h, m) \
	for (p = container_of((h)->next, typeof(*p), m); &p->m != (h); p = container_of(p->m.next, typeof(*p), m))

/* opaque things that only have to exist */
#define ERESTARTSYS 512
#define DECLARE_BITMAP(n, b) unsigned long n[((b) + 63) / 64]
#define IS_ENABLED(x) 0
#define TTM_PL_SYSTEM 0
#define TTM_PL_TT 1
#define TTM_PL_VRAM 2
typedef unsigned vm_fault_t; struct vm_fault; struct dev_pm_domain { int dummy; };
struct drm_clip_rect { u16 x1, y1, x2, y2; }; struct drm_tex_region { u8 a, b, c, d; u32 age; };
struct dma_fence_ops; struct dma_fence { const struct dma_fence_ops *ops; };
#define ttm_bo_reserve(...) 0
#define ttm_bo_unreserve(...) do { } while (0)
#define drm_vma_node_offset_addr(n) 0
static inline u64 div64_u64_rem(u64 n, u64 d, u64 *r) { *r = n % d; return n / d; }
#define DUMMY(n) struct n { int dummy; }
DUMMY(work_struct); DUMMY(delayed_work); DUMMY(wait_queue_entry); DUMMY(wait_queue_head);
DUMMY(rw_semaphore); DUMMY(interval_tree_node); DUMMY(mmu_interval_notifier); DUMMY(notifier_block);
DUMMY(ttm_place); DUMMY(ttm_placement); DUMMY(ttm_bo_kmap_obj);
DUMMY(drm_suballoc_manager); DUMMY(drm_exec); DUMMY(rb_root_cached); DUMMY(hlist_head); DUMMY(idr);
DUMMY(drm_dp_aux); DUMMY(i2c_algo_bit_data); DUMMY(attribute_group); DUMMY(timer_list);
DUMMY(drm_property); DUMMY(drm_property_blob); DUMMY(kref); DUMMY(ttm_validate_buffer); DUMMY(module);
DUMMY(tasklet_struct); DUMMY(completion); DUMMY(drm_exec_); DUMMY(dmi_system_id);
DUMMY(drm_crtc_funcs); DUMMY(drm_connector_funcs); DUMMY(drm_mode_config_funcs);
typedef struct wait_queue_entry wait_queue_entry_t; typedef struct wait_queue_head wait_queue_head_t;
enum ttm_bo_type { ttm_bo_type_device }; enum dma_data_direction { DMA_NONE_ };
enum dma_resv_usage { DMA_RESV_USAGE_KERNEL };
struct drm_gem_object { u64 size; void *resv; struct drm_device *dev; int vma_node; };
struct ttm_resource { u64 start; u32 mem_type; };
struct ttm_device { int dummy; };
struct ttm_buffer_object { struct drm_gem_object base; struct ttm_resource *resource; u32 page_alignment; struct ttm_device *bdev; };
struct drm_suballoc { u64 soffset, eoffset; void *manager; };
struct drm_audio_component; struct dma_resv; struct ttm_tt; struct sg_table; struct pci_controller;
struct edid; struct drm_edid; struct drm_file; struct drm_mode_create_dumb;
struct drm_dp_mst_topology_mgr { int dummy; }; struct hdmi_avi_infoframe; struct firmware;
struct drm_pending_vblank_event; struct seq_file { void *private; }; struct file; struct ktime; typedef s64 ktime_t;
struct agp_kern_info { int dummy; }; struct agp_version { int dummy; }; struct agp_bridge_data; struct agp_memory;
static inline u64 drm_suballoc_soffset(struct drm_suballoc *s) { return s->soffset; }
static inline u64 drm_suballoc_eoffset(struct drm_suballoc *s) { return s->eoffset; }
#define DECLARE_HASHTABLE(n, b) struct hlist_head n[1 << (b)]
#define PAGE_SIZE 4096UL
#define PAGE_SHIFT 12
/* rdev->rmmio points into this array, so an address is a register number */
extern u8 model_mmio[];
u32 model_read(u32 reg);
void model_write(u32 reg, u32 val);
#define readl(p) model_read((u8 *)(p) - model_mmio)
#define writel(v, p) model_write((u8 *)(p) - model_mmio, v)

/* PCI, I2C */
struct device { void *driver_data; };
struct pci_dev { u16 vendor, device, subsystem_vendor, subsystem_device; u8 revision; struct device dev; };
struct i2c_adapter { char name[48]; void *algo_data; };
struct i2c_board_info { char type[20]; u16 addr; };
struct i2c_client;
#define i2c_new_client_device(a, b) ((struct i2c_client *)NULL)
#define I2C_NAME_SIZE 20
#define PCI_VENDOR_ID_DELL 0x1028
#define PCI_VENDOR_ID_ATI 0x1002
#define PCI_VENDOR_ID_SONY 0x104d
#define PCI_VENDOR_ID_ASUSTEK 0x1043
#define dmi_check_system(x) 0

#define PCI_VENDOR_ID_APPLE 0x106b
#define to_pci_dev(d) container_of(d, struct pci_dev, dev)
#define DMI_PRODUCT_NAME 0
#define dmi_match(a, b) 0
#define struct_size(p, m, n) (sizeof(*(p)) + sizeof((p)->m[0]) * (n))
#define IS_ERR(p) ((unsigned long)(p) >= (unsigned long)-4095)

/* backlight: compiled, never used here */
enum backlight_type { BACKLIGHT_RAW = 1 };
#define BACKLIGHT_POWER_ON 0
struct backlight_properties { int brightness, max_brightness, power; enum backlight_type type; };
struct backlight_device { struct backlight_properties props; };
struct backlight_ops { int (*get_brightness)(struct backlight_device *); int (*update_status)(struct backlight_device *); };
#define acpi_video_backlight_use_native() 0
#define acpi_video_register_backlight() do { } while (0)
#define backlight_device_register(...) ((struct backlight_device *)NULL)
#define backlight_device_unregister(b) do { } while (0)
#define backlight_update_status(b) do { } while (0)
#define bl_get_data(b) ((void *)NULL)

/* only for rs600.c and rv515.c, never reached */
#define DEFINE_SHOW_ATTRIBUTE(n) static int n##_unused
#define debugfs_create_file(...) do { } while (0)
#define atomic_read(a) ((a)->counter)
#define drm_handle_vblank(d, c) 0
#define pci_clear_master(p) do { } while (0)
#define pci_resource_len(p, n) 0
#define pci_resource_start(p, n) 0
#define pci_restore_state(p) do { } while (0)
#define pci_save_state(p) do { } while (0)
#define schedule_delayed_work(w, d) do { } while (0)
#define schedule_work(w) do { } while (0)
#define wake_up(w) do { } while (0)
#define writeq(v, p) abort()
#define IRQ_HANDLED 1
#define IRQ_NONE 0
#define seq_printf(...) do { } while (0)

/* DRM */
#include "uapi/drm/drm_mode.h"
#include "uapi/drm/drm_fourcc.h"
#define DRM_CONNECTOR_POLL_HPD 1
#define DRM_CONNECTOR_POLL_CONNECT 2
#define DRM_CONNECTOR_POLL_DISCONNECT 4
#define DRM_MODE_SCALE_NONE 0
#define DRM_CONNECTOR_MAX_ENCODER 3
enum drm_connector_status { connector_status_connected = 1, connector_status_disconnected, connector_status_unknown };
enum drm_connector_force { DRM_FORCE_UNSPECIFIED, DRM_FORCE_OFF, DRM_FORCE_ON, DRM_FORCE_ON_DIGITAL };
enum drm_mode_status { MODE_OK, MODE_CLOCK_HIGH, MODE_PANEL, MODE_BAD };
enum mode_set_atomic { LEAVE_ATOMIC_MODE_SET, ENTER_ATOMIC_MODE_SET };
enum drm_scanout_position_flags { SCANOUT_X };
#define DRM_DISPLAY_MODE_LEN 32
#define DRM_MODE_TYPE_DRIVER 0x40
#define DRM_MODE_TYPE_PREFERRED 8
struct drm_display_mode {
	int clock;
	u16 hdisplay, hsync_start, hsync_end, htotal, hskew;
	u16 vdisplay, vsync_start, vsync_end, vtotal, vscan;
	u32 flags;
	int crtc_clock;
	u16 crtc_hdisplay, crtc_hblank_start, crtc_hblank_end, crtc_hsync_start, crtc_hsync_end, crtc_htotal, crtc_hskew;
	u16 crtc_vdisplay, crtc_vblank_start, crtc_vblank_end, crtc_vsync_start, crtc_vsync_end, crtc_vtotal;
	u16 width_mm, height_mm;
	u8 type;
	struct list_head head;
	char name[DRM_DISPLAY_MODE_LEN];
};
struct drm_format_info { u32 format; u8 cpp[4]; };
struct drm_framebuffer { const struct drm_format_info *format; u32 pitches[4]; u64 modifier; u32 width, height; struct drm_gem_object *obj[4]; };
struct drm_mode_object { u32 id; };
struct drm_plane { struct drm_framebuffer *fb; };
struct drm_crtc { struct drm_device *dev; struct list_head head; struct drm_mode_object base; struct drm_plane *primary;
	bool enabled; struct drm_display_mode mode, hwmode; int x, y; const void *helper_private; void *funcs; };
struct drm_encoder { struct drm_device *dev; struct list_head head; struct drm_mode_object base; int encoder_type;
	u32 possible_crtcs, possible_clones; struct drm_crtc *crtc; const void *helper_private; };
struct drm_display_info { unsigned bpc; bool is_hdmi, has_audio; int max_tmds_clock; };
struct drm_connector { struct drm_device *dev; struct list_head head; struct drm_mode_object base; int connector_type;
	enum drm_connector_force force; struct drm_encoder *encoder; struct drm_display_info display_info;
	u8 polled; bool interlace_allowed, doublescan_allowed; struct device *kdev; u8 eld[128]; const void *helper_private;
	struct i2c_adapter *ddc; };
struct drm_mode_config { struct list_head crtc_list, encoder_list, connector_list; int num_crtc, num_encoder;
	struct drm_property *scaling_mode_property, *tv_mode_property, *legacy_tv_mode_property; };
struct drm_minor { struct device *kdev; int index; };
struct drm_device { void *dev_private; struct drm_mode_config mode_config; struct device *dev; void *driver; int num_crtcs; struct drm_minor *primary; };
#define drm_info(d, ...) printk(__VA_ARGS__)
#define drm_err(d, ...) DRM_ERROR(__VA_ARGS__)
#define drm_crtc_vblank_on(c) do { } while (0)
#define drm_crtc_vblank_off(c) do { } while (0)
#define drm_edid_alloc(p, n) ((const struct drm_edid *)NULL)
#define drm_edid_valid(e) 0
#define drm_edid_free(e) do { } while (0)
#define drm_encoder_mask(e) 1
bool drm_helper_encoder_in_use(struct drm_encoder *e);
int drm_connector_attach_encoder(struct drm_connector *c, struct drm_encoder *e);
struct drm_connector_list_iter { int dummy; };
#define drm_connector_list_iter_begin(d, i) ((void)(i))
#define drm_connector_list_iter_end(i) ((void)(i))
#define drm_for_each_connector_iter(c, i) list_for_each_entry(c, &kstub_dev->mode_config.connector_list, head)
extern struct drm_device *kstub_dev;
#define drm_connector_for_each_possible_encoder(c, e) list_for_each_entry(e, &(c)->dev->mode_config.encoder_list, head)
struct drm_crtc_helper_funcs { void (*dpms)(struct drm_crtc *, int); void (*prepare)(struct drm_crtc *); void (*commit)(struct drm_crtc *);
	bool (*mode_fixup)(struct drm_crtc *, const struct drm_display_mode *, struct drm_display_mode *);
	int (*mode_set)(struct drm_crtc *, struct drm_display_mode *, struct drm_display_mode *, int, int, struct drm_framebuffer *);
	int (*mode_set_base)(struct drm_crtc *, int, int, struct drm_framebuffer *);
	int (*mode_set_base_atomic)(struct drm_crtc *, struct drm_framebuffer *, int, int, enum mode_set_atomic);
	void (*disable)(struct drm_crtc *);
	bool (*get_scanout_position)(struct drm_crtc *, bool, int *, int *, ktime_t *, ktime_t *, const struct drm_display_mode *); };
struct drm_encoder_helper_funcs { void (*dpms)(struct drm_encoder *, int);
	bool (*mode_fixup)(struct drm_encoder *, const struct drm_display_mode *, struct drm_display_mode *);
	void (*prepare)(struct drm_encoder *); void (*commit)(struct drm_encoder *);
	void (*mode_set)(struct drm_encoder *, struct drm_display_mode *, struct drm_display_mode *);
	enum drm_connector_status (*detect)(struct drm_encoder *, struct drm_connector *); void (*disable)(struct drm_encoder *); };
struct drm_encoder_funcs { void (*destroy)(struct drm_encoder *); void (*reset)(struct drm_encoder *); };
struct drm_connector_helper_funcs { int dummy; };
#define drm_crtc_helper_add(c, f) ((c)->helper_private = (f))
#define drm_encoder_helper_add(e, f) ((e)->helper_private = (f))
#define drm_encoder_init(d, e, f, t, n) do { (e)->dev = (d); (e)->encoder_type = (t); list_add_tail(&(e)->head, &(d)->mode_config.encoder_list); } while (0)
#define drm_encoder_cleanup(e) do { } while (0)
#define drm_dev_get_drvdata(d) ((d)->dev_private)
#define drm_mode_set_crtcinfo kstub_set_crtcinfo
void kstub_set_crtcinfo(struct drm_display_mode *m, int flags);
#define CRTC_INTERLACE_HALVE_V 1
#define CRTC_STEREO_DOUBLE 2
#define DP_SET_POWER_D0 1
#define DP_SET_POWER_D3 2
#define DP_MAX_DOWNSPREAD 3
#define DP_RECEIVER_CAP_SIZE 0xf
#define DP_LINK_STATUS_SIZE 6
#define DP_DPCD_REV 0
enum acpi_backlight_type { acpi_backlight_native };
#define module_param(a, b, c)
#define MODULE_PARM_DESC(a, b)
#define MODULE_FIRMWARE(a)
#define EXPORT_SYMBOL(a)
#endif
