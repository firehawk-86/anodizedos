// jsmeet.js: small benchmark set for the JavaScript shell; prints "name ms" per item (best of R rounds). js jsmeet.js [filter] [rounds]
"use strict";
var F = scriptArgs[0] || "", R = +(scriptArgs[1] || 3);
var now = () => performance.now(), items = [], sink = 0;
function item(name, f, setup) { items.push([name, f, setup]); }

// ---- calls between compiled code and C++
item("call-js", () => { function f(a, b) { return a + b | 0; } with_(f, 3e6); function with_(g, n) { let s = 0; for (let i = 0; i < n; i++) s = g(s, i); sink += s; } });
item("call-js-poly", () => { let fs = []; for (let i = 0; i < 8; i++) fs.push(new Function("a", "b", "return a+b+" + i + "|0")); let s = 0; for (let i = 0; i < 2e6; i++) s = fs[i & 7](s, i); sink += s; });
item("call-native", () => { let s = 0, m = Math, o = {}; for (let i = 0; i < 4e5; i++) { s += Number.parseInt("7"); o.hasOwnProperty("x"); } sink += s; });
item("call-native-callback", () => { let a = []; for (let i = 0; i < 2000; i++) a.push((i * 7919) % 2003); let s = 0; for (let k = 0; k < 6; k++) { let b = a.slice(); b.sort((x, y) => x - y); s += b[5]; } sink += s; });
item("replace-callback", () => { let t = "abcdefghij".repeat(200), s = 0; for (let k = 0; k < 8; k++) s += t.replace(/[aeiou]/g, m => m + k).length; sink += s; });
item("apply-call-bind", () => { function f(a, b, c) { return a + b + c + this.z; } let o = { z: 3 }, g = f.bind(o, 1), s = 0; for (let i = 0; i < 6e5; i++) { s += f.call(o, i, 1, 2) + f.apply(o, [i, 2, 3]) + g(i, 2); s |= 0; } sink += s; });
item("apply-arguments", () => { function f(a, b, c) { return (a + b + c) | 0; } function w() { return f.apply(this, arguments); } function r(...a) { return f(...a); } let s = 0; for (let i = 0; i < 6e5; i++) { s = w(s, i, 1); s = r(s, i, 2); } sink += s; });
item("reflect-apply", () => { function f(a, b) { return (a + b) | 0; } let s = 0; for (let i = 0; i < 3e5; i++) s = Reflect.apply(f, null, [s, i]); sink += s; });
// ---- objects
item("prop-mono", () => { class P { constructor(x, y) { this.x = x; this.y = y; } add(o) { this.x = (this.x + o.x) | 0; this.y = (this.y + o.y) | 0; } } let p = new P(1, 2), q = new P(3, 4); for (let i = 0; i < 2e6; i++) p.add(q); sink += p.x; });
item("prop-poly", () => { let os = []; for (let i = 0; i < 6; i++) { let o = {}; for (let j = 0; j < i; j++) o["k" + j] = j; o.v = i; os.push(o); } let s = 0; for (let i = 0; i < 2e6; i++) s = (s + os[i % 6].v) | 0; sink += s; });
item("prop-mega", () => { let os = []; for (let i = 0; i < 200; i++) { let o = {}; for (let j = 0; j < i % 23; j++) o["k" + i + "_" + j] = j; o.v = i; o.w = 1; os.push(o); } let s = 0; for (let i = 0; i < 1e6; i++) { let o = os[i % 200]; s = (s + o.v) | 0; o.w = s; } sink += s; });
item("prop-computed", () => { let o = {}, ks = []; for (let i = 0; i < 64; i++) { ks.push("key" + i); o["key" + i] = i; } let s = 0; for (let i = 0; i < 1e6; i++) s = (s + o[ks[i & 63]]) | 0; sink += s; });
item("getter-setter", () => { let o = { a_: 1, get a() { return this.a_; }, set a(v) { this.a_ = v; } }; for (let i = 0; i < 1e6; i++) o.a = (o.a + 1) | 0; sink += o.a; });
item("proxy", () => { let p = new Proxy({ a: 1, b: 2 }, { get(t, k) { return t[k]; }, has(t, k) { return k in t; } }); let s = 0; for (let i = 0; i < 1.5e5; i++) { s = (s + p.a + p.b) | 0; if ("a" in p) s++; } sink += s; });
item("object-create", () => { let k = 0; for (let i = 0; i < 6e5; i++) { let o = { a: i, b: { c: i, d: [i, i + 1] } }; k = (k + o.b.d[1]) | 0; } sink += k; });
item("object-spread-keys", () => { let b = { a: 1, b: 2, c: 3, d: 4 }, s = 0; for (let i = 0; i < 6e4; i++) { let o = { ...b, e: i }; for (let k in o) s = (s + o[k]) | 0; s += Object.keys(o).length + Object.assign({}, o).e; s |= 0; } sink += s; });
item("instanceof-in-typeof", () => { class A { } class B extends A { } class C extends B { } let xs = [new A, new B, new C, {}, 1, "s", null, undefined], s = 0; for (let i = 0; i < 1.5e6; i++) { let x = xs[i & 7]; if (x instanceof A) s++; if (typeof x === "object") s++; if (x === undefined) s++; } sink += s; });
item("destruct-default", () => { function f({ a = 1, b = 2, c } = {}, [d, e] = [1, 2]) { return (a + b + c + d + e) | 0; } let s = 0, o = { a: 5, c: 1 }, l = [3, 4]; for (let i = 0; i < 2e5; i++) s = (s + f(o, l)) | 0; sink += s; });
// ---- functions
item("closures", () => { let s = 0; function mk(i) { let c = i; return { inc: () => ++c, get: () => c }; } for (let i = 0; i < 4e5; i++) { let q = mk(i); q.inc(); s = (s + q.get()) | 0; } sink += s; });
item("array-hof", () => { let a = Array.from({ length: 1000 }, (_, i) => i), s = 0; for (let k = 0; k < 250; k++) s += a.map(x => x * 2).filter(x => x % 3 == 0).reduce((p, x) => p + x, 0); a.forEach(x => { s += x; }); sink += s; });
item("generators", () => { function* g(n) { for (let i = 0; i < n; i++) yield i; } let s = 0; for (let k = 0; k < 60; k++) for (let x of g(2000)) s += x; sink += s; });
item("promises", () => { let s = 0; async function f(n) { for (let i = 0; i < n; i++) { await null; s++; } } for (let k = 0; k < 20; k++) f(1500); drainJobQueue(); sink += s; });
item("try-catch", () => { let s = 0; function t(i) { if (i % 16 == 0) throw new Error("x"); return i; } for (let i = 0; i < 2e5; i++) { try { s += t(i); } catch (e) { s--; } finally { s++; } } sink += s; });
item("fib", () => { function fib(n) { return n < 2 ? n : fib(n - 1) + fib(n - 2); } sink += fib(29); });
item("switch-string", () => { let ks = ["alpha", "beta", "gamma", "delta", "eps", "zeta"], s = 0; function f(k) { switch (k) { case "alpha": return 1; case "beta": return 2; case "gamma": return 3; case "delta": return 4; case "eps": return 5; default: return 6; } } for (let i = 0; i < 1.5e6; i++) s = (s + f(ks[i % 6])) | 0; sink += s; });
// ---- strings and data
item("string-build", () => { let s = 0; for (let i = 0; i < 3e5; i++) { let t = "a" + i + ":" + (i & 15); s = (s + t.length + t.charCodeAt(2)) | 0; } sink += s; });
item("string-atoms", () => { let o = {}, s = 0; for (let i = 0; i < 1.5e5; i++) { let k = "k" + (i % 5000); o[k] = (o[k] || 0) + 1; } for (let k in o) s += o[k]; sink += s; });
item("string-ops", () => { let t = "The quick brown fox jumps over the lazy dog; ".repeat(20), s = 0; for (let i = 0; i < 1200; i++) { s += t.split(" ").join("-").length + t.indexOf("dog", i % 800) + t.toUpperCase().length + t.slice(i % 40, 300).trim().length; } sink += s; });
item("regexp", () => { let t = "user=john.doe@example.com; id=12345; path=/a/b/c?x=1&y=2 ".repeat(20), s = 0; for (let i = 0; i < 60; i++) { let m, r = /(\w+)=([^;\s]+)/g; while ((m = r.exec(t))) s += m[2].length; s += /[\w.]+@[\w.]+/.test(t) ? 1 : 0; } sink += s; });
item("json", () => { let o = { a: [], b: "text \"q\"", c: { d: 1.5, e: null, f: true } }; for (let i = 0; i < 300; i++) o.a.push({ id: i, name: "n" + i, v: i / 3 }); let s = 0; for (let i = 0; i < 25; i++) s += JSON.stringify(JSON.parse(JSON.stringify(o))).length; sink += s; });
item("map-set", () => { let m = new Map, z = new Set, s = 0; for (let i = 0; i < 2e5; i++) { m.set("k" + (i & 1023), i); z.add(i & 4095); s += m.get("k" + (i & 511)) | 0; if (z.has(i)) s++; } sink += s; });
item("array-ops", () => { let s = 0; for (let k = 0; k < 6e4; k++) { let a = [1, 2, 3]; a.push(k, k + 1); a.shift(); a = a.concat([4, 5]); s = (s + a.indexOf(5) + a.slice(1, 3).length + a.length) | 0; } sink += s; });
item("array-sum", () => { let a = Array.from({ length: 1000 }, (_, i) => i), s = 0; for (let k = 0; k < 2500; k++) for (let i = 0; i < a.length; i++) s = (s + a[i]) | 0; sink += s; });
item("typed-array", () => { let a = new Int32Array(4096), b = new Uint8Array(4096), s = 0; for (let k = 0; k < 300; k++) for (let i = 0; i < 4096; i++) { a[i] = (a[i] + i * k) | 0; b[i] = a[i]; s = (s + b[i]) | 0; } sink += s; });
item("float-math", () => { let s = 0, f = new Float64Array(1024); for (let k = 0; k < 500; k++) for (let i = 0; i < 1024; i++) { f[i] = f[i] * 0.99 + Math.sqrt(i) + 0.5; s += f[i] | 0; } sink += Math.floor(s); });
item("math-round", () => { let s = 0; for (let i = 0; i < 1e6; i++) { let x = i * 0.37; s += Math.floor(x) + Math.round(x) + Math.max(x, 5) + Math.abs(-x); } sink += s | 0; });
item("int-div-mod", () => { let s = 1; for (let i = 1; i < 1.5e6; i++) { s = (s * 31 + i) % 65521; s += (i / 7) | 0; s ^= i << 3; } sink += s; });
// ---- memory and start-up
item("gc-churn", () => { let keep = []; for (let i = 0; i < 1.2e5; i++) { let o = { i, l: [i], s: "x" + i }; if (i % 8 == 0) keep[(i >> 3) % 10000] = o; } sink += keep.length; });
item("gc-major", () => { let root = null; for (let i = 0; i < 1e5; i++) root = { n: i % 100 ? root : null, v: [i] }; for (let i = 0; i < 2; i++) gc(); sink += root ? 1 : 0; });
var big = ""; for (let i = 0; i < 3000; i++) big += "function f" + i + "(a,b){var c=a+b*" + i + ";if(c>10){for(var i=0;i<c;i++){c-=i;}}else{return {x:c,y:[a,b],z:'s" + i + "'};}return c;}\n";
item("parse-lazy", () => { for (let k = 0; k < 2; k++) new Function(big + "//" + Math.random()); });
item("parse-run", () => { let s = ""; for (let i = 0; i < 700; i++) s += "f" + i + "(" + i + ",2);"; new Function(big + s + "//" + Math.random())(); });
item("coldcode", () => { let s = 0; for (let k = 0; k < 40; k++) { let t = "let s=0;"; for (let i = 0; i < 60; i++) t += "function g" + i + "(o){return o.p" + (i % 9) + "+(o.q|0)+" + k + "} for(let j=0;j<40;j++) s+=g" + i + "({p" + (i % 9) + ":j,q:2});"; s += new Function(t + "return s")(); } sink += s; });

var tot = 0, lg = 0, n = 0;
for (let [name, f] of items) {
  if (F && !name.match(F)) continue;
  let best = 1e9; for (let r = 0; r < R; r++) { gc(); let t = now(); f(); t = now() - t; if (t < best) best = t; }
  print(name.padEnd(22) + best.toFixed(1)); tot += best; lg += Math.log(best); n++;
}
print("TOTAL".padEnd(22) + tot.toFixed(1)); print("GEOMEAN".padEnd(22) + Math.exp(lg / n).toFixed(2));
