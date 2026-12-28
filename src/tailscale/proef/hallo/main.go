package main

import ("fmt"; "math"; "runtime"; "time")

func main() {
	x := []int{3, 1, 2}
	go func() { x[0]++ }()
	time.Sleep(10 * time.Millisecond)
	fmt.Println("hello from", runtime.GOARCH, runtime.NumCPU() > 0, x, math.Floor(-2.5), float32(int64(1<<62+1)), 1.0/3)
}
