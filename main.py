from os import listdir

name = listdir("/input")[0]
data = open("/input/" + name, "rb").read()

# One single-byte object per letter, plus a per-letter cache mapping the
# count's digit bytes (b"1" .. b"16") to the ready-made run. Keying the
# cache by the raw digit bytes keeps int() out of the hot path entirely:
# converting 100k digit strings with int() costs more than everything else.
L = [bytes((c,)) for c in range(97, 123)]
keys = [str(n).encode() for n in range(1, 17)]
D = [dict(zip(keys, [b * n for n in range(1, 17)])) for b in L]
G = [d.get for d in D]


def miss(c, s):
    # Rare path (count > 16, first sighting): build the run once, cache it
    # so repeats of the same letter/count are plain dict hits.
    v = L[c] * int(s)
    D[c][s] = v
    return v


alpha = b"".join(L)
# Counts: letters become spaces, split() yields the digit strings.
parts = data.translate(bytes.maketrans(alpha, b" " * 26)).split()
# Letters: digits/LF deleted, a-z mapped to 0-25 for direct cache indexing.
idx = data.translate(bytes.maketrans(alpha, bytes(range(26))), b"0123456789\n")

out = [G[c](s) or miss(c, s) for c, s in zip(idx, parts)]
out.append(b"\n")
with open("/output/" + name[:-2] + "out", "wb") as f:
    f.write(b"".join(out))
