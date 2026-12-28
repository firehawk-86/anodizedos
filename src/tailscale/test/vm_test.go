package g5

import (
	"crypto/sha256"
	"fmt"
	"io"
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

// TestVM is the PC side for the test machine that vm/start.sh starts.
func TestVM(t *testing.T) {
	out := filepath.Join(os.Getenv("W"), "uit", "vm")
	ctl := &testcontrol.Server{Logf: logger.Discard, DERPMap: integration.RunDERPAndSTUN(t, logger.Discard, "10.9.9.1"), AllNodesSameUser: true, AllOnline: true, ExplicitBaseURL: "http://10.9.9.1:18080"}
	l, err := net.Listen("tcp", "10.9.9.1:18080")
	if err != nil { t.Fatal(err) }
	ctl.HTTPTestServer = &httptest.Server{Listener: l, Config: &http.Server{Handler: ctl}}
	ctl.HTTPTestServer.Start()
	data := []byte(strings.Repeat("AnodizedOS on a Power Mac G5. ", 140000))
	wl, err := net.Listen("tcp", "127.0.0.1:18081")
	if err != nil { t.Fatal(err) }
	go http.Serve(wl, http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) { w.Write(data) }))
	n := &node{name: "pc", dir: t.TempDir(), cli: os.Getenv("W") + "/uit/pc/tailscale", socks: "127.0.0.1:18082"}
	n.sock = n.dir + "/s"
	log, _ := os.Create(out + "/pc-daemon.log")
	c := exec.Command(os.Getenv("W")+"/uit/pc/tailscaled", "--tun=userspace-networking", "--statedir="+n.dir, "--socket="+n.sock, "--socks5-server="+n.socks, "--no-logs-no-support")
	c.Env = append(os.Environ(), "TS_DISABLE_PORTMAPPER=1", "TS_ASSUME_NETWORK_UP_FOR_TEST=1", "HOME="+n.dir)
	c.Stdout, c.Stderr = log, log
	if err := c.Start(); err != nil { t.Fatal(err) }
	defer c.Process.Kill()
	time.Sleep(time.Second)
	if o, err := n.run(t, "up", "--login-server=http://10.9.9.1:18080", "--hostname=pc", "--timeout=20s"); err != nil { t.Fatal(o, err) }
	serial := func() string { b, _ := os.ReadFile(out + "/ser"); return string(b) }
	wait := func(s string, d time.Duration) bool { for e := time.Now().Add(d); time.Now().Before(e); time.Sleep(300 * time.Millisecond) { x := serial(); if strings.Contains(x, s) { return true }; if strings.Contains(x, "Kernel panic") || strings.Contains(x, "KLAAR") { return false } }; return false }
	if !wait("T taildrop sent", 90*time.Second) { t.Fatal("the G5 did not get that far") }
	ip := ""
	if o, _ := n.run(t, "status"); true { for _, l := range strings.Split(o, "\n") { if f := strings.Fields(l); len(f) > 1 && strings.HasPrefix(f[1], "g5") { ip = f[0] } }; t.Log(o) }
	p, _ := url.Parse("socks5://" + n.socks)
	hc := &http.Client{Transport: &http.Transport{Proxy: http.ProxyURL(p)}, Timeout: 25 * time.Second}
	get := func(u string) []byte { r, err := hc.Get("http://" + ip + u); if err != nil { t.Error(err); return nil }; defer r.Body.Close(); b, err := io.ReadAll(r.Body); if err != nil { t.Error(err) }; return b }
	som := string(get("/som")); t0 := time.Now(); b := get("/data")
	t.Logf("fetched %d bytes from the G5: right=%v, %.1f MB/s", len(b), strings.HasPrefix(som, fmt.Sprintf("%x", sha256.Sum256(b))), float64(len(b))/1e6/time.Since(t0).Seconds())
	t.Logf("sum the G5 should see for the download: %x", sha256.Sum256(data))
	in := t.TempDir(); o, err := n.run(t, "file", "get", in); g, _ := filepath.Glob(in + "/*")
	t.Logf("Taildrop from the G5: %v %v %v", g, o, err)
	if len(g) == 1 { x, _ := os.ReadFile(g[0]); t.Logf("  the first MB of data: %v", len(b) >= 1<<20 && string(x) == string(b[:1<<20])) }
	f := n.dir + "/van pc.bin"; os.WriteFile(f, data[:1<<20], 0o600); o, err = n.run(t, "file", "cp", f, ip+":")
	t.Logf("Taildrop to the G5: %v %v, sum %x", o, err, sha256.Sum256(data[:1<<20]))
	if !wait("KLAAR", 60*time.Second) { t.Error("the G5 did not finish") }
}
