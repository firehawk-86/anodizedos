package getal

import ("math"; "math/big"; "math/bits"; "math/rand"; "testing"; "bytes")

//go:noinline
func f32(x int64) float32 { return float32(x) }
//go:noinline
func f32u(x uint64) float32 { return float32(x) }
//go:noinline
func f32i(x int32) float32 { return float32(x) }
//go:noinline
func f64(x int64) float64 { return float64(x) }
//go:noinline
func back(x float64) int64 { return int64(x) }
//go:noinline
func sel(c bool, a, b int) int { if c { a = b }; return a }
//go:noinline
func shl(x uint64, n uint) uint64 { return x << n }

type blok struct{ a [77]byte; b int32; c [131]byte }
//go:noinline
func kopie(p *blok) blok { return *p }

func TestConversions(t *testing.T) {
	r := rand.New(rand.NewSource(7))
	for i := 0; i < 400000; i++ {
		x := r.Int63() >> uint(r.Intn(63)); if i&1 == 0 { x = -x }
		if i%5 == 0 { x = (int64(1)<<uint(r.Intn(62)) | int64(1)<<uint(r.Intn(62))) + int64(r.Intn(5)-2) } // just beside the halfway points
		w, _ := new(big.Float).SetInt64(x).Float32()
		if g := f32(x); g != w { t.Fatalf("float32(%d) = %v, want %v", x, g, w) }
		wu, _ := new(big.Float).SetUint64(uint64(x)).Float32()
		if g := f32u(uint64(x)); g != wu { t.Fatalf("float32(uint64 %d) = %v, want %v", uint64(x), g, wu) }
		wd, _ := new(big.Float).SetInt64(x).Float64()
		if g := f64(x); g != wd { t.Fatalf("float64(%d)", x) }
		wi, _ := new(big.Float).SetInt64(int64(int32(x))).Float32()
		if g := f32i(int32(x)); g != wi { t.Fatalf("float32(int32 %d)", int32(x)) }
		if y := x >> 12; back(f64(y)) != y { t.Fatalf("back %d", y) }
		tz := 0; for ; tz < 64 && uint64(x)>>uint(tz)&1 == 0; tz++ {}
		if bits.TrailingZeros64(uint64(x)) != tz { t.Fatalf("ctz64 %x", x) }
		if g := bits.TrailingZeros32(uint32(x)); g != min(tz, 32) { t.Fatalf("ctz32 %x: %d", x, g) }
		if g := bits.TrailingZeros16(uint16(x)); g != min(tz, 16) { t.Fatalf("ctz16 %x: %d", x, g) }
		if g := bits.TrailingZeros8(uint8(x)); g != min(tz, 8) { t.Fatalf("ctz8 %x: %d", x, g) }
		n := 0; for v := uint64(x); v != 0; v &= v - 1 { n++ }
		if bits.OnesCount64(uint64(x)) != n { t.Fatal("popcnt") }
		s := uint(r.Intn(130)); ws := uint64(0); if s < 64 { ws = uint64(x) << s }
		if shl(uint64(x), s) != ws { t.Fatalf("shift %d", s) }
		if sel(i&2 == 0, 1, 2) != 1+(1-(i>>1&1)) { t.Fatal("select") }
	}
	for _, v := range []float64{0, math.Copysign(0, -1), -2.5, 2.5, 1e300, math.Inf(1)} {
		if math.Signbit(math.Copysign(3, v)) != math.Signbit(v) || math.Floor(-2.5) != -3 || math.Ceil(-2.5) != -2 || math.Round(2.5) != 3 { t.Fatal(v) }
	}
}

func TestMemory(t *testing.T) {
	r := rand.New(rand.NewSource(9)); a := make([]byte, 760); w := make([]byte, 760)
	for i := 0; i < 120000; i++ {
		r.Read(a[:]); copy(w, a); n, s, d := r.Intn(300), r.Intn(400), r.Intn(400); if i%3 == 0 { d = s + r.Intn(40) - 20; if d < 0 { d = 0 } }
		tmp := make([]byte, n); for k := range tmp { tmp[k] = a[s+k] }
		for k := range tmp { w[d+k] = tmp[k] }
		copy(a[d:d+n], a[s:s+n])
		for k := range a { if a[k] != w[k] { t.Fatalf("memmove n=%d s=%d d=%d at %d", n, s, d, k) } }
		if !bytes.Equal(a[d:d+n], tmp) { t.Fatal("equal") }
		if n > 0 { k := r.Intn(n); tmp[k] ^= 1; if bytes.Equal(a[d:d+n], tmp) { t.Fatalf("not equal n=%d k=%d", n, k) } }
		clear(a[d : d+n]); for k := range a { x := w[k]; if k >= d && k < d+n { x = 0 }; if a[k] != x { t.Fatalf("memclr n=%d d=%d at %d", n, d, k) } }
	}
	var b blok; b.a[76], b.b, b.c[0], b.c[130] = 1, 2, 3, 4; if kopie(&b) != b { t.Fatal("struct") }
}
