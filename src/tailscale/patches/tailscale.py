#!/usr/bin/env python3
"""tailscale.py TAILSCALE WIREGUARD-GO: three byte order faults on 64-bit big endian. Every replacement has to fit exactly once.
1. TUNGETVNETHDRSZ, TUNGETVNETBE and TUNGETVNETLE give a C int of 4 bytes, IoctlGetInt reads it into 8: tailscaled does not start.
2. The kernel gives the UDP_GRO size as a C int of 4 bytes (udp_cmsg_recv), the code reads 2 bytes: always 0 on big endian, so large transfers hang."""
import sys
def sub(f,*prs):
    s=open(f).read()
    for a,b in prs:
        assert s.count(a)==1,(f,s.count(a),a[:80]); s=s.replace(a,b)
    open(f,'w').write(s)
T,G=sys.argv[1:3]
sub(G+'/tun/tun_linux.go',('size, err := unix.IoctlGetInt(fd, unix.TUNGETVNETHDRSZ)','size, err := unix.IoctlGetUint32(fd, unix.TUNGETVNETHDRSZ)'),('if size != virtioNetHdrLen {','if int(size) != virtioNetHdrLen {'),('v, err := unix.IoctlGetInt(fd, request)','v, err := unix.IoctlGetUint32(fd, request)'))
sub(G+'/conn/control_linux.go',('			var gso uint16\n','			// The kernel passes a C int; its first two bytes are only the size on little endian.\n			if len(data) >= 4 {\n				return int(*(*int32)(unsafe.Pointer(&data[0]))), nil\n			}\n			var gso uint16\n'))
sub(T+'/net/batching/conn_linux.go',('	if len(data) >= 2 {\n		return int(binary.NativeEndian.Uint16(data)), nil','	// The kernel passes a C int; its first two bytes are only the size on little endian.\n	if len(data) >= 4 {\n		return int(int32(binary.NativeEndian.Uint32(data))), nil\n	}\n	if len(data) >= 2 {\n		return int(binary.NativeEndian.Uint16(data)), nil'))
print('patched')
