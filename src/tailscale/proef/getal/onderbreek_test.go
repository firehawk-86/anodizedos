package getal

import ("runtime"; "sync"; "sync/atomic"; "testing"; "time")

// Conversions go through the stack: nothing may come in between, however often the goroutine is interrupted.
func TestInterrupted(t *testing.T) {
	var stop atomic.Bool; var wg sync.WaitGroup; var n, bad atomic.Int64
	for g := 0; g < 6; g++ {
		wg.Add(1)
		go func(g int64) { defer wg.Done()
			x := g*7919 + 1; k := int64(0)
			for ; k&0xffff != 0 || !stop.Load(); k++ { // tight loop, only asynchronous preemption gets in
				f := float64(x); y := int64(f * 2); h := float32(int32(x)); if y != 2*x || int32(h) != int32(x) { bad.Add(1) }
				x = (x*31 + 17) & 0x7fffff
			}
			n.Add(k)
		}(int64(g))
	}
	var before, after runtime.MemStats; runtime.ReadMemStats(&before)
	for e := time.Now().Add(12 * time.Second); time.Now().Before(e); { runtime.GC(); _ = make([]byte, 1<<16) }
	stop.Store(true); wg.Wait(); runtime.ReadMemStats(&after)
	t.Logf("%d conversions, %d garbage collections in between, %d wrong", n.Load(), after.NumGC-before.NumGC, bad.Load())
	if bad.Load() != 0 { t.Fail() }
}
