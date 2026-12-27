// js.js: short JavaScript speed test for the js shell; prints milliseconds per part (each part does typical web page work)
var T={};function t(n,f){var s=Date.now(),r=f();T[n]=Date.now()-s;return r}
t("objects",()=>{function P(x,y){this.x=x;this.y=y}P.prototype.len=function(){return this.x*this.x+this.y*this.y};var s=0;for(var i=0;i<300000;i++){var p=new P(i&255,i&127);s+=p.len()}return s});
t("arrays",()=>{var a=[];for(var i=0;i<60000;i++)a.push((i*7919)%10007);var b=a.map(x=>x*2).filter(x=>x%3==0);b.sort((x,y)=>x-y);return b.reduce((x,y)=>x+y,0)});
t("strings",()=>{var s="";for(var i=0;i<60000;i++)s+=String.fromCharCode(97+i%26);var c=0;for(i=0;i<s.length;i++)c=(c*31+s.charCodeAt(i))|0;return c+s.split("a").join("b").length});
t("hash",()=>{var h=[1779033703,3144134277,1013904242,2773480762],w=new Uint32Array(64);for(var r=0;r<1500;r++){for(var i=0;i<16;i++)w[i]=r*i;for(i=16;i<64;i++){var a=w[i-15],b=w[i-2];w[i]=(w[i-16]+((a>>>7|a<<25)^(a>>>18|a<<14)^a>>>3)+w[i-7]+((b>>>17|b<<15)^(b>>>19|b<<13)^b>>>10))|0}for(i=0;i<64;i++){var e=h[i&3];h[i&3]=(e+((e>>>6|e<<26)^(e>>>11|e<<21))+w[i])|0}}return h[0]});
t("maps",()=>{var m=new Map,o={};for(var i=0;i<40000;i++){m.set("k"+i%5000,i);o["p"+i%500]=i}var s=0;for(var[k,v]of m)s+=v;return s+Object.keys(o).length});
t("closures",()=>{function f(n){return n<2?n:f(n-1)+f(n-2)}return f(22)});
t("json",()=>{var o=[];for(var i=0;i<3000;i++)o.push({id:i,name:"item "+i,tags:["a","b"],n:{v:i/3}});var s=JSON.stringify(o);return JSON.parse(s).length});
t("regex",()=>{var s="the quick brown fox 123 jumps over 456 lazy dogs ".repeat(300),n=0;s.replace(/(\w+)\s(\d+)/g,(m,a,b)=>{n+=+b});return n});
var sum=0;for(var k in T)sum+=T[k];print(Object.entries(T).map(e=>e.join(" ")).join(", ")+" | total "+sum+" ms");
