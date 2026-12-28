// Package g5: a G5 program (under qemu) and a PC program talk to each other through a private control and relay server on this PC.
package g5

import (
	"bytes"
	"crypto/sha256"
	"encoding/json"
	"fmt"
	"io"
	"math/rand"
	"net"
	"net/http"
	"net/http/httptest"
	"net/url"
	"os"
	"os/exec"
	"path/filepath"
	"strings"
	"testing"
	"time"

	"tailscale.com/tstest/integration"
	"tailscale.com/tstest/integration/testcontrol"
	"tailscale.com/types/logger"
)

var qcpu, g5dir = cmp(os.Getenv("QCPU"), "970fx"), cmp(os.Getenv("G5DIR"), "g5")

func cmp(a, b string) string { if a != "" { return a }; return b }

type node struct{ name, dir, sock, cli, ip, socks string; web *httptest.Server }

func (n *node) run(t *testing.T, args ...string) (string, error) {
	c := exec.Command(n.cli, append([]string{"--socket=" + n.sock}, args...)...)
	c.Env = append(os.Environ(), "QEMU_CPU="+qcpu, "TS_LOGS_DIR="+n.dir)
	b, err := c.CombinedOutput()
	return strings.TrimSpace(string(b)), err
}

func freePort(t *testing.T) string {
	l, err := net.Listen("tcp", "127.0.0.1:0")
	if err != nil { t.Fatal(err) }
	defer l.Close()
	return l.Addr().String()
}

func TestG5(t *testing.T) {
	w := os.Getenv("W")
	derp := integration.RunDERPAndSTUN(t, logger.Discard, "127.0.0.1")
	ctl := &testcontrol.Server{Logf: logger.Discard, DERPMap: derp, AllNodesSameUser: true, AllOnline: true, MagicDNSDomain: "proef.test"}
	ctl.HTTPTestServer = httptest.NewUnstartedServer(ctl)
	ctl.HTTPTestServer.Start()
	defer ctl.HTTPTestServer.Close()

	data := make([]byte, 1<<20)
	rand.New(rand.NewSource(1)).Read(data)
	sum := sha256.Sum256(data)
	mk := func(name, daemon, cli string) *node {
		n := &node{name: name, dir: t.TempDir(), cli: cli, socks: freePort(t)}
		n.sock = filepath.Join(n.dir, "s")
		log, _ := os.Create(filepath.Join(w, "uit", "net-"+g5dir+"-"+name+".log"))
		c := exec.Command(daemon, "--tun=userspace-networking", "--statedir="+n.dir, "--socket="+n.sock, "--port=0", "--socks5-server="+n.socks, "--no-logs-no-support")
		c.Env = append(os.Environ(), "QEMU_CPU="+qcpu, "TS_LOGS_DIR="+n.dir, "TS_PANIC_IF_HIT_MAIN_CONTROL=1", "TS_DISABLE_PORTMAPPER=1", "TS_ASSUME_NETWORK_UP_FOR_TEST=1", "HOME="+n.dir)
		c.Stdout, c.Stderr = log, log
		if err := c.Start(); err != nil { t.Fatal(err) }
		t.Cleanup(func() { c.Process.Signal(os.Interrupt); done := make(chan error, 1); go func() { done <- c.Wait() }(); select { case e := <-done: t.Logf("%s stopped: %v", name, e); case <-time.After(10 * time.Second): c.Process.Kill(); t.Errorf("%s did not stop", name) } })
		n.web = httptest.NewServer(http.HandlerFunc(func(rw http.ResponseWriter, r *http.Request) {
			if r.Method == "POST" { b, _ := io.ReadAll(r.Body); fmt.Fprintf(rw, "%x", sha256.Sum256(b)); return }
			rw.Write(data)
		}))
		t.Cleanup(func() { n.web.CloseClientConnections(); n.web.Close() })
		return n
	}
	bin := func(s string) string { return filepath.Join(w, "uit", s) }
	g5 := mk("g5", bin(g5dir+"/tailscaled"), bin(g5dir+"/tailscale"))
	pc := mk("pc", bin("pc/tailscaled"), bin("pc/tailscale"))
	for _, n := range []*node{g5, pc} {
		t0 := time.Now()
		for { if _, err := os.Stat(n.sock); err == nil { break }; if time.Since(t0) > 30*time.Second { t.Fatal(n.name, "no socket") }; time.Sleep(100 * time.Millisecond) }
		if out, err := n.run(t, "up", "--login-server="+ctl.BaseURL(), "--hostname="+n.name, "--accept-routes", "--timeout=30s"); err != nil { t.Fatalf("%s up: %v %s", n.name, err, out) }
		out, err := n.run(t, "ip", "-4")
		if err != nil { t.Fatal(out, err) }
		n.ip = out
		t.Logf("%s is up after %.1f s with %s", n.name, time.Since(t0).Seconds(), n.ip)
	}
	for _, p := range [][2]*node{{g5, pc}, {pc, g5}} {
		out, err := p[0].run(t, "ping", "--c=5", "--timeout=10s", p[1].ip)
		t.Logf("%s pings %s: %v\n%s", p[0].name, p[1].name, err, out)
		if !strings.Contains(out, "pong") { t.Error("no pong") }
		proxy, _ := url.Parse("socks5://" + p[0].socks)
		hc := &http.Client{Transport: &http.Transport{Proxy: http.ProxyURL(proxy)}, Timeout: 8 * time.Second}
		_, port, _ := net.SplitHostPort(p[1].web.Listener.Addr().String())
		t0 := time.Now()
		r, err := hc.Get("http://" + p[1].ip + ":" + port + "/")
		if err != nil { t.Error(err); continue }
		b, err := io.ReadAll(r.Body)
		ok := sha256.Sum256(b) == sum
		t.Logf("%s fetched 1 MB from %s: right=%v %v, %.1f MB/s", p[0].name, p[1].name, ok, err, 1/time.Since(t0).Seconds())
		if !ok { t.Error("download differs") }
		r, err = hc.Post("http://"+p[1].ip+":"+port+"/", "application/octet-stream", bytes.NewReader(data))
		if err != nil { t.Error(err); continue }
		b, _ = io.ReadAll(r.Body)
		if string(b) != fmt.Sprintf("%x", sum) { t.Error("upload differs") } else { t.Logf("%s sent 1 MB to %s: right", p[0].name, p[1].name) }
		// Taildrop
		f := filepath.Join(p[0].dir, "foto van "+p[0].name+".bin")
		os.WriteFile(f, data[:700<<10], 0o600)
		out, err = p[0].run(t, "file", "cp", f, p[1].ip+":")
		in := t.TempDir()
		out2, err2 := p[1].run(t, "file", "get", in)
		got, _ := os.ReadFile(filepath.Join(in, filepath.Base(f)))
		same := bytes.Equal(got, data[:700<<10])
		t.Logf("Taildrop %s -> %s: right=%v (%v %s | %v %s)", p[0].name, p[1].name, same, err, out, err2, out2)
		if !same { t.Error("Taildrop failed") }
	}
	out, err := g5.run(t, "status", "--json")
	var st struct{ BackendState string; Self struct{ HostName, OS string }; Peer map[string]struct{ HostName, OS, CurAddr string; Active bool } }
	if json.Unmarshal([]byte(out), &st) != nil { t.Error("status:", err, out) }
	t.Logf("status on the G5: %+v", st)
	if out, err := g5.run(t, "down"); err != nil { t.Error("down", out, err) }
	if out, err := g5.run(t, "up", "--login-server="+ctl.BaseURL(), "--hostname=g5", "--accept-routes", "--timeout=30s"); err != nil { t.Error("up again", out, err) }
	out, _ = g5.run(t, "netcheck")
	t.Logf("netcheck:\n%s", out)
}
