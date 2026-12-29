"""texturen-zip.py OUT.zip: 120 compressed textures from the free Doom 3 demo (build/doom3/demo00.pk4), for tests/texturen-g5.py. Do not publish OUT.zip."""
import zipfile, random, sys, os
z = zipfile.ZipFile(os.path.dirname(os.path.abspath(__file__)) + "/../build/doom3/demo00.pk4"); L = [n for n in z.namelist() if n.lower().endswith(".dds")]; random.seed(2)
with zipfile.ZipFile(sys.argv[1], "w") as o:
    for n in dict.fromkeys([n for n in L if "male_npc" in n or "characters/player" in n][:30] + random.sample(L, 90)): o.writestr(n, z.read(n))
