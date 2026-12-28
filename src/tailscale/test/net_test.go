package g5

import (
	"net"
	"net/http"
	"net/http/httptest"
	"net/netip"
	"os"
	"os/exec"
	"path/filepath"
	"strconv"
	"strings"
	"testing"
	"time"

	"tailscale.com/tailcfg"
	"tailscale.com/tstest/integration"
	"tailscale.com/tstest/integration/testcontrol"
	"tailscale.com/types/logger"
)

// TestNet is a private network with invented computers, for looking at the window in the bar. It runs until the file $D/stop appears.
// NET_IP: address of the server; new computers have to log in: opening the login address is enough. Files for one of them land in $D/<name>/in; "naar" in $D/stuur sends a file to the computer named there.
func TestNet(t *testing.T) {
	d, ip := os.Getenv("D"), os.Getenv("NET_IP")
	if d == "" { t.Skip("only by hand") }
	ctl := &testcontrol.Server{Logf: logger.Discard, DERPMap: integration.RunDERPAndSTUN(t, logger.Discard, ip), AllNodesSameUser: true, AllOnline: true, ExplicitBaseURL: "http://" + ip + ":18080", MagicDNSDomain: "voorbeeld.ts.net", DNSConfig: &tailcfg.DNSConfig{Proxied: true, Domains: []string{"voorbeeld.ts.net"}}}
	l, err := net.Listen("tcp", ip+":18080")
	if err != nil { t.Fatal(err) }
	ctl.HTTPTestServer = &httptest.Server{Listener: l, Config: &http.Server{Handler: http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if strings.HasPrefix(r.URL.Path, "/auth/") { t.Log("login", ctl.CompleteAuth(ctl.BaseURL()+r.URL.Path)); w.Write([]byte("logged in\n")); return }
		ctl.ServeHTTP(w, r)
	})}}
	ctl.HTTPTestServer.Start()
	names := strings.Fields(os.Getenv("NAMEN"))
	nodes := map[string]*node{}
	for i, name := range names {
		n := &node{name: name, dir: filepath.Join(d, name), cli: os.Getenv("W") + "/uit/pc/tailscale"}
		os.MkdirAll(n.dir+"/in", 0o755); n.sock = n.dir + "/s"; nodes[name] = n
		c := exec.Command(os.Getenv("W")+"/uit/pc/tailscaled", "--tun=userspace-networking", "--statedir="+n.dir, "--socket="+n.sock, "--no-logs-no-support", "--port="+strconv.Itoa(42000+i))
		c.Env = append(os.Environ(), "TS_DISABLE_PORTMAPPER=1", "TS_ASSUME_NETWORK_UP_FOR_TEST=1", "HOME="+n.dir)
		log, _ := os.Create(n.dir + "/log"); c.Stdout, c.Stderr = log, log
		if err := c.Start(); err != nil { t.Fatal(err) }
		defer c.Process.Kill()
		for e := time.Now().Add(10 * time.Second); time.Now().Before(e); time.Sleep(100 * time.Millisecond) { if _, err := os.Stat(n.sock); err == nil { break } }
		a := []string{"up", "--login-server=" + ctl.BaseURL(), "--hostname=" + name, "--timeout=20s"}
		if name == "nas" { a = append(a, "--advertise-exit-node") }
		if o, err := n.run(t, a...); err != nil { t.Fatal(o, err) }
	}
	for _, x := range ctl.AllNodes() { if strings.HasPrefix(x.Name, "nas") || x.Hostinfo.Hostname() == "nas" { ctl.SetSubnetRoutes(x.Key, []netip.Prefix{netip.MustParsePrefix("0.0.0.0/0"), netip.MustParsePrefix("::/0")}) } }
	ctl.RequireAuth = true
	os.WriteFile(d+"/klaar", nil, 0o644)
	for { time.Sleep(300 * time.Millisecond)
		if _, err := os.Stat(d + "/stop"); err == nil { return }
		if b, err := os.ReadFile(d + "/stuur"); err == nil { os.Remove(d + "/stuur"); f := d + "/Foto's van de zolder.zip"; os.WriteFile(f, []byte(strings.Repeat("x", 300000)), 0o644); o, err := nodes[names[0]].run(t, "file", "cp", f, strings.TrimSpace(string(b))+":"); os.WriteFile(d+"/gestuurd", []byte(o), 0o644); t.Log("sent", o, err) }
		if b, err := os.ReadFile(d + "/uit"); err == nil { os.Remove(d + "/uit"); ctl.AllOnline = false // these computers are off from now on, for everybody
			off := map[string]bool{}; for _, x := range strings.Fields(string(b)) { off[x] = true }
			all := ctl.AllNodes(); var p []*tailcfg.PeerChange
			for _, x := range all { on := !off[x.Hostinfo.Hostname()]; p = append(p, &tailcfg.PeerChange{NodeID: x.ID, Online: &on}) }
			for _, x := range all { t.Log("off", x.Hostinfo.Hostname(), ctl.AddRawMapResponse(x.Key, &tailcfg.MapResponse{PeersChangedPatch: p})) } }
		for _, n := range nodes { n.run(t, "file", "get", "--conflict=rename", n.dir+"/in") }
	}
}
