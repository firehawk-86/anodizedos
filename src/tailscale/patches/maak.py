#!/usr/bin/env python3
"""maak.py GOROOT: teaches Go 1.27 the PowerPC 970 (GOPPC64=power4). Every replacement has to fit exactly once, or it stops."""
import sys,re,os
R=sys.argv[1]+'/src/'
def sub(f,*prs):
    s=open(R+f).read()
    for a,b in prs:
        assert s.count(a)==1,(f,s.count(a),a[:90]); s=s.replace(a,b)
    open(R+f,'w').write(s)
# --- the setting itself
sub('internal/buildcfg/cfg.go',('	case "power8":\n		return 8\n','	case "power4":\n		// PowerPC 970 (G5): ISA 2.01 with AltiVec. No VSX, isel, popcnt, lbarx, ldbrx, fri*.\n		return 4\n	case "power8":\n		return 8\n'),('must be power8, power9, power10','must be power4, power8, power9, power10'))
sub('cmd/go/internal/work/gc.go',('		default: // This should always be power8.\n','		case "power4":\n			args = append(args, "-D", "GOPPC64_power4")\n		default: // This should always be power8.\n'))
sub('cmd/dist/build.go',('		default: // This should always be power8.\n','		case "power4":\n			asmArgs = append(asmArgs, "-D", "GOPPC64_power4")\n		default: // This should always be power8.\n'))
# --- assembler: isel becomes a branch, float zero comes from memory
sub('cmd/internal/obj/ppc64/obj9.go',
 ('			if f64 != 0 && !convertFMOVtoXXSPLTIDP(p) {','			// (made with xxlxor, which needs VSX)\n			if (f64 != 0 || buildcfg.GOPPC64 < 8) && !convertFMOVtoXXSPLTIDP(p) {'),
 ('func preprocess(ctxt *obj.Link, cursym *obj.LSym, newprog obj.ProgAlloc) {','''// expandISEL replaces "ISEL bc,RA,RB,RT" by moves and a branch, for processors without isel.
// The first instruction reuses p, so that branches to p stay valid.
func expandISEL(c *ctxt9, p *obj.Prog) {
	bit := p.From.Reg
	if p.From.Type == obj.TYPE_CONST {
		bit = REG_CR0LT + int16(p.From.Offset)
	}
	ra, rb, rt := p.Reg, p.GetFrom3().Reg, p.To.Reg
	next := p.Link
	if next == nil {
		c.ctxt.Diag("ISEL at the end of a function: %v", p)
		return
	}
	p.From, p.To, p.Reg, p.RestArgs = obj.Addr{}, obj.Addr{}, 0, nil
	move := func(p *obj.Prog, r int16, first bool) {
		p.As = AMOVD
		p.From = obj.Addr{Type: obj.TYPE_REG, Reg: r}
		if first && r == REG_R0 {
			p.From = obj.Addr{Type: obj.TYPE_CONST} // RA=0 means the value 0
		}
		p.To = obj.Addr{Type: obj.TYPE_REG, Reg: rt}
	}
	skip := func(p *obj.Prog, bo int64) {
		p.As = ABC
		p.From = obj.Addr{Type: obj.TYPE_CONST, Offset: bo}
		p.Reg = bit
		p.To = obj.Addr{Type: obj.TYPE_BRANCH}
		p.To.SetTarget(next)
	}
	switch {
	case ra == rb && ra != REG_R0:
		move(p, ra, true)
	case rt == rb:
		skip(p, BO_NOTBCR)
		move(obj.Appendp(p, c.newprog), ra, true)
	case rt == ra:
		skip(p, BO_BCR)
		move(obj.Appendp(p, c.newprog), rb, false)
	default:
		move(p, rb, false)
		q := obj.Appendp(p, c.newprog)
		skip(q, BO_NOTBCR)
		move(obj.Appendp(q, c.newprog), ra, true)
	}
}

func preprocess(ctxt *obj.Link, cursym *obj.LSym, newprog obj.ProgAlloc) {'''),
 ('	p := c.cursym.Func().Text\n	textstksiz := p.To.Offset\n','	if buildcfg.GOPPC64 < 8 {\n		for p := c.cursym.Func().Text; p != nil; p = p.Link {\n			if p.As == AISEL {\n				expandISEL(&c, p)\n			}\n		}\n	}\n\n	p := c.cursym.Func().Text\n	textstksiz := p.To.Offset\n'))
# --- compiler: built-in functions that need newer instructions fall back to the Go or assembly version
s=open(R+'cmd/compile/internal/ssagen/intrinsics.go').read(); i=s.index('\nfunc initIntrinsics('); j=s.index('\n}\n',i)
s=s[:j]+'''

	if cfg.goppc64 < 8 {
		// No fri*, fcpsgn, popcnt*, lbarx and stbcx. on these processors.
		missing := map[string]bool{
			"Trunc": true, "Ceil": true, "Floor": true, "Round": true, "Copysign": true,
			"OnesCount": true, "OnesCount64": true, "OnesCount32": true, "OnesCount16": true, "OnesCount8": true,
			"Xchg8": true, "And8": true, "Or8": true,
		}
		for key := range intrinsics {
			if key.arch.Family == sys.PPC64 && missing[key.fn] {
				delete(intrinsics, key)
			}
		}
	}'''+s[j:]; open(R+'cmd/compile/internal/ssagen/intrinsics.go','w').write(s)
s=open(R+'cmd/compile/internal/ssa/config.go').read(); i=s.index('But it has bswap+load and bswap+store ops for all ppc64 variants.'); k=s.index('c.haveBswap64 = true',i)
s=s[:k]+'c.haveBswap64 = buildcfg.GOPPC64 >= 8 // ldbrx and stdbrx'+s[k+len('c.haveBswap64 = true'):]; open(R+'cmd/compile/internal/ssa/config.go','w').write(s)
s=open(R+'cmd/compile/internal/ssa/config.go').read()
if '"internal/buildcfg"' not in s: sub('cmd/compile/internal/ssa/config.go',('import (\n','import (\n\t"internal/buildcfg"\n'))
# --- compiler rules
P='cmd/compile/internal/ssa/_gen/'
sub(P+'PPC64.rules',
 ('(Cvt64to32F x) => (FCFIDS (MTVSRD x))' if False else '(Cvt64to(32|64)F x) => ((FCFIDS|FCFID) (MTVSRD x))',
  '''(Cvt64to64F x) => (FCFID (MTVSRD x))
(Cvt64to32F x) && buildcfg.GOPPC64 >= 8 => (FCFIDS (MTVSRD x))
// Without fcfids the value is rounded twice. Above 2^53 the bits that get lost first are gathered in one sticky bit.
(Cvt64to32F x) && buildcfg.GOPPC64 < 8 => (FRSP (FCFID (MTVSRD (ISEL [0] x
	(AND <typ.Int64> (MOVDconst <typ.Int64> [-2048]) (OR <typ.Int64> x (ADDconst <typ.Int64> [2047] (ANDconst <typ.Int64> [2047] x))))
	(CMPU (ADD <typ.Int64> x (MOVDconst <typ.Int64> [1<<53])) (MOVDconst <typ.Int64> [1<<54]))))))'''),
 ('(Cvt32to(32|64)F x) => ((FCFIDS|FCFID) (MTVSRD (SignExt32to64 x)))','(Cvt32to64F x) => (FCFID (MTVSRD (SignExt32to64 x)))\n(Cvt32to32F x) && buildcfg.GOPPC64 >= 8 => (FCFIDS (MTVSRD (SignExt32to64 x)))\n(Cvt32to32F x) && buildcfg.GOPPC64 < 8 => (FRSP (FCFID (MTVSRD (SignExt32to64 x))))'))
s=open(R+P+'PPC64.rules').read()
for n,z in ((64,'x'),(32,'MOVWZreg'),(16,'MOVHZreg'),(8,'MOVBZreg')):
    m=re.search(rf'^\(Ctz{n} +x\) && buildcfg.GOPPC64 <= 8 => \(POPCNT[DWB] (.*)\)$',s,re.M); assert m,n
    s=s.replace(m[0],m[0].replace('GOPPC64 <= 8','GOPPC64 == 8')+f'\n(Ctz{n} x) && buildcfg.GOPPC64 < 8 => (SUBFCconst [64] (CNTLZD <typ.Int> {m[1]}))')
open(R+P+'PPC64.rules','w').write(s)
# the way between float and integer registers goes through the stack, so no preemption in between
s=open(R+P+'PPC64Ops.go').read()
for n in ('MFVSRD','MTVSRD'): s,k=re.subn(rf'(\{{name: "{n}", .*?earlyOk: true)\}}',r'\1, unsafePoint: true}',s); assert k==1
open(R+P+'PPC64Ops.go','w').write(s)
# --- compiler: code for these
f='cmd/compile/internal/ppc64/ssa.go'
sub(f,('ssa.OpPPC64POPCNTB, ssa.OpPPC64MFVSRD, ssa.OpPPC64MTVSRD, ','ssa.OpPPC64POPCNTB, '),
('	case ssa.OpPPC64LoweredZero, ssa.OpPPC64LoweredZeroShort:\n','''	case ssa.OpPPC64MFVSRD, ssa.OpPPC64MTVSRD:
		if buildcfg.GOPPC64 >= 8 {
			p := s.Prog(v.Op.Asm())
			p.To.Type = obj.TYPE_REG
			p.To.Reg = v.Reg()
			p.From.Type = obj.TYPE_REG
			p.From.Reg = v.Args[0].Reg()
			break
		}
		// Store and load just below the stack pointer. These ops are unsafe points, so an
		// asynchronous preemption cannot push its frame over the value.
		store, load := ppc64.AFMOVD, ppc64.AMOVD
		if v.Op == ssa.OpPPC64MTVSRD {
			store, load = load, store
		}
		p := s.Prog(store)
		p.From = obj.Addr{Type: obj.TYPE_REG, Reg: v.Args[0].Reg()}
		p.To = obj.Addr{Type: obj.TYPE_MEM, Reg: ppc64.REGSP, Offset: -8}
		p = s.Prog(load)
		p.From = obj.Addr{Type: obj.TYPE_MEM, Reg: ppc64.REGSP, Offset: -8}
		p.To = obj.Addr{Type: obj.TYPE_REG, Reg: v.Reg()}

	case ssa.OpPPC64LoweredZero, ssa.OpPPC64LoweredZeroShort:
		if buildcfg.GOPPC64 < 8 {
			zeroOrMoveNoVSX(s, v.Args[0].Reg(), 0, v.AuxInt)
			break
		}
'''),
('	case ssa.OpPPC64LoweredMove, ssa.OpPPC64LoweredMoveShort:\n','''	case ssa.OpPPC64LoweredMove, ssa.OpPPC64LoweredMoveShort:
		if buildcfg.GOPPC64 < 8 {
			zeroOrMoveNoVSX(s, v.Args[0].Reg(), v.Args[1].Reg(), v.AuxInt)
			break
		}
'''))
s=open(R+f).read(); s=s.rstrip('\n')+'''

// zeroOrMoveNoVSX clears size bytes at dst, or copies them from src when src is not 0,
// with loads and stores of at most 8 bytes. Same register use as LoweredZero and LoweredMove.
func zeroOrMoveNoVSX(s *ssagen.State, dst, src int16, size int64) {
	unit := func(off, n int64) {
		load, store := ppc64.AMOVD, ppc64.AMOVD
		switch n {
		case 4:
			load, store = ppc64.AMOVWZ, ppc64.AMOVW
		case 2:
			load, store = ppc64.AMOVHZ, ppc64.AMOVH
		case 1:
			load, store = ppc64.AMOVBZ, ppc64.AMOVB
		}
		reg := int16(ppc64.REG_R0)
		if src != 0 {
			p := s.Prog(load)
			p.From = obj.Addr{Type: obj.TYPE_MEM, Reg: src, Offset: off}
			p.To = obj.Addr{Type: obj.TYPE_REG, Reg: ppc64.REGTMP}
			reg = ppc64.REGTMP
		}
		p := s.Prog(store)
		p.From = obj.Addr{Type: obj.TYPE_REG, Reg: reg}
		p.To = obj.Addr{Type: obj.TYPE_MEM, Reg: dst, Offset: off}
	}
	if ctr := size / 32; ctr > 1 {
		p := s.Prog(ppc64.AMOVD)
		p.From = obj.Addr{Type: obj.TYPE_CONST, Offset: ctr}
		p.To = obj.Addr{Type: obj.TYPE_REG, Reg: ppc64.REGTMP}
		p = s.Prog(ppc64.AMOVD)
		p.From = obj.Addr{Type: obj.TYPE_REG, Reg: ppc64.REGTMP}
		p.To = obj.Addr{Type: obj.TYPE_REG, Reg: ppc64.REG_CTR}
		before := s.Pc()
		for off := int64(0); off < 32; off += 8 {
			unit(off, 8)
		}
		for _, r := range []int16{dst, src} {
			if r != 0 {
				p = s.Prog(ppc64.AADD)
				p.Reg = r
				p.From = obj.Addr{Type: obj.TYPE_CONST, Offset: 32}
				p.To = obj.Addr{Type: obj.TYPE_REG, Reg: r}
			}
		}
		p = s.Prog(ppc64.ABC)
		p.From = obj.Addr{Type: obj.TYPE_CONST, Offset: ppc64.BO_BCTR}
		p.Reg = ppc64.REG_CR0LT
		p.To = obj.Addr{Type: obj.TYPE_BRANCH}
		p.To.SetTarget(before)
		size %= 32
	}
	for off := int64(0); size > 0; {
		n := int64(8)
		for n > size {
			n /= 2
		}
		unit(off, n)
		off += n
		size -= n
	}
}
'''; open(R+f,'w').write(s)
# --- library: pure Go versions instead of assembly that needs VSX and more
B='internal/bytealg/'
for n in ('compare','count','indexbyte','index'):
    s=open(R+B+n+'_generic.go').read(); m=re.search('//go:build.*',s)[0]; assert m.count('!ppc64 ')+m.endswith('!ppc64')==1,m
    s=s.replace(m,re.sub(r'!ppc64(?!le)','!(ppc64 && ppc64.power8)',m)); open(R+B+n+'_generic.go','w').write(s)
    for f in (n+'_native.go',n+'_ppc64x.s')+(('index_ppc64x.go',) if n=='index' else ()):
        s=open(R+B+f).read(); m=re.search('//go:build.*',s)[0]; s=s.replace(m,re.sub(r'\bppc64\b(?!le)','(ppc64 && ppc64.power8)',m)); open(R+B+f,'w').write(s)
for f,neg in (('math/floor_asm.go',0),('math/floor_noasm.go',1),('math/floor_ppc64x.s',0)):
    s=open(R+f).read(); m=re.search('//go:build.*',s)[0]; s=s.replace(m,re.sub(r'!ppc64\b(?!le)' if neg else r'\bppc64\b(?!le)',('!' if neg else '')+'(ppc64 && ppc64.power8)',m)); open(R+f,'w').write(s)
# --- assembly
sub(B+'equal_ppc64x.s',('TEXT memeqbody<>(SB),NOSPLIT|NOFRAME,$0-0\n','''#ifdef GOPPC64_power4
// 8 bytes at a time, without VSX
TEXT memeqbody<>(SB),NOSPLIT|NOFRAME,$0-0
	CMP	R5, $8
	BLT	small
	SRD	$3, R5, R6
	MOVD	R6, CTR
loop8:
	MOVD	0(R3), R7
	MOVD	0(R4), R8
	ADD	$8, R3
	ADD	$8, R4
	CMP	R7, R8
	BNE	noteq
	BDNZ	loop8
	ANDCC	$7, R5, R5
	BEQ	equal
	// the last 8 bytes, partly seen before
	ADD	R5, R3
	ADD	R5, R4
	MOVD	-8(R3), R7
	MOVD	-8(R4), R8
	CMP	R7, R8
	BNE	noteq
equal:
	MOVD	$1, R3
	RET
small:
	CMP	R5, $0
	BEQ	equal
	MOVD	R5, CTR
loop1:
	MOVBZ	0(R3), R7
	MOVBZ	0(R4), R8
	ADD	$1, R3
	ADD	$1, R4
	CMP	R7, R8
	BNE	noteq
	BDNZ	loop1
	BR	equal
noteq:
	MOVD	$0, R3
	RET
#else
TEXT memeqbody<>(SB),NOSPLIT|NOFRAME,$0-0
'''))
s=open(R+B+'equal_ppc64x.s').read(); open(R+B+'equal_ppc64x.s','w').write(s.rstrip('\n')+'\n#endif\n')
s=open(R+'runtime/memclr_ppc64x.s').read(); i=s.index('check:'); s=s[:i]+'''#ifdef GOPPC64_power4
	// R3 = ptr, R4 = n; stores of 8 bytes, without VSX
	SRDCC	$6, R4, R6
	BEQ	p4lt64
	MOVD	R6, CTR
p4loop64:
	MOVD	R0, 0(R3)
	MOVD	R0, 8(R3)
	MOVD	R0, 16(R3)
	MOVD	R0, 24(R3)
	MOVD	R0, 32(R3)
	MOVD	R0, 40(R3)
	MOVD	R0, 48(R3)
	MOVD	R0, 56(R3)
	ADD	$64, R3
	BDNZ	p4loop64
	ANDCC	$63, R4, R4
p4lt64:
	SRDCC	$3, R4, R6
	BEQ	p4lt8
	MOVD	R6, CTR
p4loop8:
	MOVD	R0, 0(R3)
	ADD	$8, R3
	BDNZ	p4loop8
p4lt8:
	ANDCC	$4, R4, R6
	BEQ	p4lt4
	MOVW	R0, 0(R3)
	ADD	$4, R3
p4lt4:
	ANDCC	$2, R4, R6
	BEQ	p4lt2
	MOVH	R0, 0(R3)
	ADD	$2, R3
p4lt2:
	ANDCC	$1, R4, R6
	BEQ	p4done
	MOVB	R0, 0(R3)
p4done:
	RET
#else
'''+s[i:].rstrip('\n')+'\n#endif\n'; open(R+'runtime/memclr_ppc64x.s','w').write(s)
# memmove: only the blocks with VSX change
s=open(R+'runtime/memmove_ppc64x.s').read()
def copy(n): return ''.join(f'	MOVD	{o+8*k}(SRC), {r}\n' if w==0 else f'	MOVD	{r}, {o+8*k}(TGT)\n' for o in range(0,n,32) for w in (0,1) for k,r in enumerate(('IDX16','TMP','IDX32','IDX48')[:min(4,(n-o)//8)]))
def blok(eerste,laatste,new,na=0):
    global s
    i=s.index(eerste,na); j=s.index(laatste,i); j=s.index('\n',j)+1; assert 0<j-i<900,(eerste,j-i); old=s[i:j]
    s=s[:i]+'#ifdef GOPPC64_power4\n'+new+'#else\n'+old+'#endif\n'+s[j:]
a='ADD	$64, SRC\n'; blok('	LXVD2X	(R0)(SRC), VS32		// load 64 bytes','STXVD2X VS35, (IDX48)(TGT)',copy(64)+'	ADD	$64, SRC\n')
n=s.index('\nlt64gt8:'); blok('	LXVD2X	(R0)(SRC), VS32','STXVD2X	VS33, (IDX16)(TGT)',copy(32)+'	ADD	$-4, DWORDS\n',n)
n=s.index('\nlt32gt8:'); blok('	LXVD2X	(R0)(SRC), VS32','STXVD2X	VS32, (R0)(TGT)',copy(16)+'	ADD	$-2, DWORDS\n',n)
n=s.index('\nbackward32loop:'); blok('	LXVD2X	(R0)(SRC), VS32','STXVD2X	VS33, (IDX16)(TGT)',copy(32),n)
open(R+'runtime/memmove_ppc64x.s','w').write(s)
# atomics on one byte: through the word it is in
f='internal/runtime/atomic/atomic_ppc64x.s'; s=open(R+f).read()
SH='''	// R7 = the word that holds the byte, R8 = how far to shift, R9 = mask
	ANDCC	$3, R3, R8
	SUB	R8, R3, R7
#ifdef GOARCH_ppc64
	XOR	$3, R8
#endif
	SLD	$3, R8
	SLD	R8, R4, R4
	MOVD	$0xFF, R9
	SLD	R8, R9, R9
'''
for naam,arg,body in (('Xchg8','MOVB	new+8(FP), R5','	MOVD	ptr+0(FP), R3\n	MOVBZ	new+8(FP), R4\n'+SH+'''	NOR	R9, R9, R9
	LWSYNC
p4again:
	LWAR	(R7), R6
	AND	R9, R6, R5
	OR	R4, R5
	STWCCC	R5, (R7)
	BNE	p4again
	ISYNC
	SRD	R8, R6, R6
	MOVB	R6, ret+16(FP)
	RET
'''),('Or8','','	MOVD	ptr+0(FP), R3\n	MOVBZ	val+8(FP), R4\n'+SH+'''	LWSYNC
p4again:
	LWAR	(R7), R6
	OR	R4, R6
	STWCCC	R6, (R7)
	BNE	p4again
	LWSYNC
	RET
'''),('And8','','	MOVD	ptr+0(FP), R3\n	MOVBZ	val+8(FP), R4\n'+SH+'''	NOR	R9, R9, R9
	OR	R9, R4		// ones around the byte
	LWSYNC
p4again:
	LWAR	(R7), R6
	AND	R4, R6
	STWCCC	R6, (R7)
	BNE	p4again
	LWSYNC
	RET
''')):
    m=re.search(rf'^TEXT ·{naam}\(SB\).*\n',s,re.M); i=m.end(); j=s.index('\n	RET\n',i)+6
    s=s[:i]+'#ifdef GOPPC64_power4\n'+body+'#else\n'+s[i:j]+'#endif\n'+s[j:]
open(R+f,'w').write(s)
print('patched')
