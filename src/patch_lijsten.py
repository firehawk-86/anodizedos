# patch_lijsten.py SRCDIR: Google's lists of dangerous sites (Safe Browsing) on big-endian. They arrive as numbers and must be put in the order of their bytes. Firefox does that with
# "swap to big-endian, then compare", which changes nothing on a big-endian processor: wrong order, the checksum fails, and all four lists are thrown away after every calculation, at each start and every half hour.
# So the warnings for phishing and malware never worked there, and it cost a lot of processor time.
import sys
f = sys.argv[1] + '/toolkit/components/url-classifier/ProtocolParser.cpp'; s = open(f).read()
old = '''      return NativeEndian::swapToBigEndian(aA) <
             NativeEndian::swapToBigEndian(aB);'''
new = '''      // The bytes as they are written below (little-endian), read as big-endian:
      // right on both kinds of processors.
      return NativeEndian::swapToBigEndian(NativeEndian::swapToLittleEndian(aA)) <
             NativeEndian::swapToBigEndian(NativeEndian::swapToLittleEndian(aB));'''
if new in s: print('already', f)
else: assert s.count(old) == 1; open(f, 'w').write(s.replace(old, new)); print('patched', f)
# Second error, on any processor: the size of a list file is reserved too large when the list is big (it counts the index three times, but two parts are written). The rest stays zero, the checksum
# at the end of the file is then wrong, and at the next start Firefox throws away exactly the two big lists (phishing, malware) and fetches and builds them again.
f = sys.argv[1] + '/toolkit/components/url-classifier/nsUrlClassifierPrefixSet.cpp'; s = open(f).read()
old = '    fileSize += mIndexDeltas.Length() * sizeof(uint32_t);\n'
if old not in s: print('already', f)
else: assert s.count(old) == 1; open(f, 'w').write(s.replace(old, '')); print('patched', f)

# Third: speed. At every update (each half hour, also when three entries change) Firefox walks over all 4 million entries one by one, with a text object and a separate checksum call for each of them:
# 8 s of processor time in the emulator. All entries in these lists have 4 bytes, so for that case: compare numbers, write to one block, checksum over the whole block. Same rules, same errors, same checksum.
f = sys.argv[1] + '/toolkit/components/url-classifier/LookupCacheV4.cpp'; s = open(f).read()
if 'MergeFourBytePrefixes' in s: print('already', f); sys.exit()
def rep(a, b):
    global s
    assert s.count(a) == 1, a; s = s.replace(a, b)
rep("""// Please see https://bug1287058.bmoattachments.org/attachment.cgi?id=8795366
""", """// Fast version of the merge in ApplyUpdate for lists with only 4-byte prefixes.
static bool HasOnlyFourBytePrefixes(const PrefixStringMap& aMap) {
  for (const auto& entry : aMap) {
    if (entry.GetKey() != PREFIX_SIZE ||
        entry.GetData()->Length() % PREFIX_SIZE != 0) {
      return false;
    }
  }
  return true;
}

static nsresult MergeFourBytePrefixes(
    const PrefixStringMap& aOld, const PrefixStringMap& aAdd,
    const TableUpdateV4::RemovalIndiceArray& aRemovals, PrefixStringMap& aOut,
    nsICryptoHash* aCrypto) {
  const nsCString* oldStr = aOld.Get(PREFIX_SIZE);
  const nsCString* addStr = aAdd.Get(PREFIX_SIZE);
  const char* o = oldStr ? oldStr->BeginReading() : nullptr;
  const char* a = addStr ? addStr->BeginReading() : nullptr;
  const size_t numOld = oldStr ? oldStr->Length() / PREFIX_SIZE : 0;
  const size_t numAdd = addStr ? addStr->Length() / PREFIX_SIZE : 0;

  auto out = MakeUnique<nsCString>();
  if (!out->SetLength((numOld + numAdd) * PREFIX_SIZE, fallible)) {
    return NS_ERROR_OUT_OF_MEMORY;
  }
  char* w = out->BeginWriting();
  char* const begin = w;

  size_t i = 0, j = 0, removal = 0;
  while (i < numOld || j < numAdd) {
    bool pickOld = i < numOld;
    if (pickOld && j < numAdd) {
      // Read as big-endian the numbers have the order of the bytes.
      uint32_t vo = BigEndian::readUint32(o + i * PREFIX_SIZE);
      uint32_t va = BigEndian::readUint32(a + j * PREFIX_SIZE);
      if (vo == va) {
        LOG(("Add prefix should not exist in the original prefix set."));
        return NS_ERROR_UC_UPDATE_DUPLICATE_PREFIX;
      }
      pickOld = vo < va;
    }
    if (pickOld) {
      if (removal < aRemovals.Length() && i == aRemovals[removal]) {
        removal++;
      } else {
        memcpy(w, o + i * PREFIX_SIZE, PREFIX_SIZE);
        w += PREFIX_SIZE;
      }
      i++;
    } else {
      memcpy(w, a + j * PREFIX_SIZE, PREFIX_SIZE);
      w += PREFIX_SIZE;
      j++;
    }
  }

  if (removal < aRemovals.Length()) {
    LOG(
        ("There are still prefixes to remove after exhausting the old "
         "PrefixSet."));
    return NS_ERROR_UC_UPDATE_WRONG_REMOVAL_INDICES;
  }

  const uint32_t length = w - begin;
  if (length) {
    nsresult rv =
        aCrypto->Update(reinterpret_cast<const uint8_t*>(begin), length);
    NS_ENSURE_SUCCESS(rv, rv);
    out->SetLength(length);
    aOut.InsertOrUpdate(PREFIX_SIZE, std::move(out));
  }
  return NS_OK;
}

// Please see https://bug1287058.bmoattachments.org/attachment.cgi?id=8795366
""")
rep("""  // oldPSet contains prefixes we already have or we just merged last round.
""", """  if (HasOnlyFourBytePrefixes(aInputMap) &&
      HasOnlyFourBytePrefixes(aTableUpdate->Prefixes())) {
    rv = MergeFourBytePrefixes(aInputMap, aTableUpdate->Prefixes(),
                               aTableUpdate->RemovalIndices(), aOutputMap,
                               crypto);
    if (NS_FAILED(rv)) {
      return rv;
    }
  } else {
  // oldPSet contains prefixes we already have or we just merged last round.
""")
rep("""  // Prefixes and removal indice from update is no longer required
""", """  }

  // Prefixes and removal indice from update is no longer required
""")
if '#include "mozilla/EndianUtils.h"' not in s: s = s.replace('#include "LookupCacheV4.h"\n', '#include "LookupCacheV4.h"\n#include "mozilla/EndianUtils.h"\n', 1)
open(f, 'w').write(s); print('patched', f)
