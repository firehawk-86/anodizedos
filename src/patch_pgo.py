# patch_pgo.py SRCDIR: with profile guided optimisation gcc calls MarkingTracerT<2>::onEdge directly from other files, but Firefox never says that this variant must be made ("undefined reference" when linking)
import sys
p = sys.argv[1] + '/js/src/gc/Marking.cpp'; s = open(p).read()
a = '''  template void                                                       \\
  MarkingTracerT<MarkingOptions::MarkRootCompartments>::onEdge<type>( \\
      type * *thingp, const char* name);
'''
if 'MarkingTracerT<2>::onEdge<type>' in s: print('already')
else:
    assert s.count(a) == 1
    open(p, 'w').write(s.replace(a, a.rstrip('\n') + '''                              \\
  template void MarkingTracerT<2>::onEdge<type>(type * *thingp, const char* name);
''')); print('patched Marking.cpp')
# the full browser (objdir "obj") compiles js/src with the recorded profile (build/ffsrc/pgo-js, from src/pgo-naam.sh); about 20% faster JavaScript in the emulator
p = sys.argv[1] + '/js/src/js-cxxflags.mozbuild'; s = open(p).read()
if 'pgo-js' in s: print('already')
else:
    open(p, 'w').write(s + '''
if TOPOBJDIR.endswith("/ffsrc/obj"):
    CXXFLAGS += ["-fprofile-use=/work/build/ffsrc/pgo-js", "-fprofile-partial-training", "-fprofile-correction", "-Wno-missing-profile", "-Wno-coverage-mismatch"]
'''); print('patched js-cxxflags.mozbuild')
