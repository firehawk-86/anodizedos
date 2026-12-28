"""naamserver.py: a name server for the closed network: internet.test is 10.9.9.1, everything else does not exist. Without one that answers, every name that is not ours takes 20 seconds."""
import socket
s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.bind(("10.9.9.1", 53))
while True:
    d, a = s.recvfrom(2000); e = d.index(b"\0", 12) + 5; q = d[12:e]; goed = q.lower().startswith(b"\x08internet\x04test\0"); ja = goed and q[-4:-2] == b"\0\1"
    s.sendto(d[:2] + (b"\x81\x80" if goed else b"\x81\x83") + b"\0\1" + (b"\0\1" if ja else b"\0\0") + b"\0\0\0\0" + q + (b"\xc0\x0c\0\1\0\1\0\0\0\x3c\0\4\x0a\x09\x09\1" if ja else b""), a)
