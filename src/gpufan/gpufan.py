#!/usr/bin/python3 -I
"""anodizedos-gpufan [status]: let the fan chip on Apple's Radeon X1900 (LM64 at 0x18) follow the temperature.

Mac OS sets this chip up itself; without that the fan runs at full speed. The
chip then regulates on its own, so it keeps working whatever Linux does.
"""
import ctypes, glob, mmap, struct, sys, time

M, A, EN, Y = 0x7e60, 0x7e64, 0x7e68, 0x7e6c   # I2C pads of the thermal bus
C, D, CHIP = 1, 0x100, 0x18
# chip temperature in C -> fan duty in percent; the last step is full speed
CURVE = ((0, 28), (46, 33), (53, 42), (59, 53), (65, 65), (71, 78), (77, 90), (83, 100))


def card():
    for p in glob.glob('/sys/bus/pci/devices/*/'):
        ids = [int(open(p + n).read(), 16) for n in ('vendor', 'device', 'class')]
        if ids[0] == 0x1002 and 0x7240 <= ids[1] <= 0x7291 and ids[2] >> 16 == 3:
            return p
    return None


p = card()
if not p:
    sys.exit(0)
regs = open(p + 'resource2', 'r+b')
mm = mmap.mmap(regs.fileno(), 0x10000)
R = (ctypes.c_uint32 * 0x4000).from_buffer(mm)
sw = (lambda v: struct.unpack('<I', struct.pack('>I', v))[0]) if sys.byteorder == 'big' else (lambda v: v)
rd = lambda r: sw(R[r // 4])


def wr(r, v):
    R[r // 4] = sw(v)
    rd(r)


def line(bit, high):   # open drain: enable means pull low
    v = rd(EN)
    wr(EN, v & ~bit if high else v | bit)
    time.sleep(0.00001)


def start(): line(D, 1); line(C, 1); line(D, 0); line(C, 0)
def stop(): line(D, 0); line(C, 1); line(D, 1)


def put(x):
    for i in range(7, -1, -1):
        line(D, x >> i & 1); line(C, 1); line(C, 0)
    line(D, 1); line(C, 1)
    ack = not rd(Y) & D
    line(C, 0)
    return ack


def read(r):
    start()
    ok = put(CHIP << 1) and put(r)
    start()
    ok = ok and put(CHIP << 1 | 1)
    v = 0
    for _ in range(8):
        line(C, 1); v = v << 1 | bool(rd(Y) & D); line(C, 0)
    line(C, 1); line(C, 0)
    stop()
    if not ok:
        raise OSError('fan chip does not answer')
    return v


def write(r, v):
    start()
    ok = put(CHIP << 1) and put(r) and put(v)
    stop()
    if not ok:
        raise OSError('fan chip does not answer')


def status():
    n = read(0x46) & 0xfc | read(0x47) << 8
    return '%.0f C, %d rpm' % (read(1) + 16 + read(0x10) / 256, 5400000 // n if 0 < n < 0xfffc else 0)


old = [rd(r) for r in (M, A, EN)]
try:
    wr(M, old[0] | C | D); wr(A, old[1] & ~(C | D)); wr(EN, old[2] & ~(C | D))
    if read(0xfe) != 1 or read(0xff) != 0x51:
        sys.exit(0)
    if sys.argv[1:] != ['status']:
        top = 2 * read(0x4d)
        try:
            write(0x4a, read(0x4a) | 0x20)                    # unlock the table
            write(0x4c, top); write(0x4a, 0x30)               # inverted wiring: this is full speed
            for i, (temp, duty) in enumerate(CURVE):
                write(0x50 + 2 * i, max(0, temp - 16)); write(0x51 + 2 * i, round(top * duty / 100))
            want = [(max(0, t - 16), round(top * d / 100)) for t, d in CURVE]
            if [(read(0x50 + 2 * i), read(0x51 + 2 * i)) for i in range(8)] != want:
                raise OSError('fan table was not stored')
            write(0x4f, 3); write(0x4a, 0x10)                 # follow the table
        except OSError:
            write(0x4a, 0x20); write(0x4c, 0)                 # back to full speed
            raise
    else:   # only on request: at the start it cost 3 s in front of the login screen, and the table was read back above
        print('graphics card: ' + status())
finally:
    for r, v in zip((EN, A, M), (old[2], old[1], old[0])):
        wr(r, v)
