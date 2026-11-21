"""python make_tables.py : prints the tile list, byte tables and palette tables used in docs/STYLE-world3.md"""
import w3lib as L, w3tiles as T, w3bobs as BO
bank = T.build_bank(); cb = T.build_ceil_bank()
tb = sum(t["arr"].shape[0] * 6 for t in bank)
print("top tiles", len(bank), "bytes", tb)
for t in bank: print("  %-22s var%d %2d rows %4d B" % (t["name"], t["var"], t["arr"].shape[0], t["arr"].shape[0] * 6))
print("fills 8 x 756 =", 8 * 756)
print("ceiling tiles", len(cb), "bytes", len(cb) * 41 * 6)
def mb(w, h, f): return BO.bob_bytes(w, h) * f
items = [("lodge 52x32 x4", mb(52,32,4)), ("nest 30x24 x3", mb(30,24,3)), ("portal 46x40", mb(46,40,1)), ("heli 36x22 x6", mb(36,22,6)),
 ("heli 36x22 x3 (one facing)", mb(36,22,3)), ("cairn 10x18 x2", mb(10,18,2)), ("windsock 10x20 x2", mb(10,20,2)), ("radar 33x39 x4", mb(33,39,4)),
 ("radar x2", mb(33,39,2)), ("truck 40x18 x4", mb(40,18,4)), ("AA gun 24x20 x3", mb(24,20,3)), ("lamps 5x5 x2", mb(5,5,2)), ("flakes 8x8 x3", mb(8,8,3)),
 ("puff 16x12 x4", mb(16,12,4))]
for n, b in items: print("  %-28s %5d" % (n, b))
for w in (48, 56, 64, 80, 96): print("  pad %d: %d" % (w, 46 * (w // 8) * 3))
for M in L.MISSIONS:
    print(M["key"], M["name"], M["mood"])
    for k in ("far", "strip", "ceil"): print("  %-5s %s" % (k, " ".join("%03X" % c for c in M[k])))
    print("  sky_top %03X H %03X V %03X dots %s aga %s" % (M["sky_top"], M["H"], M["V"], " ".join("%03X" % c for c in M["dots"]), M["aga"]))
