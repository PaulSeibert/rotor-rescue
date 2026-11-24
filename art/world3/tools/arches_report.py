import w3tiles as T, w3arch as A
n = 0
for i, f in enumerate(T.build_fills()):
    for d in (True, False):
        for a in A.arches(f[2][21:], d):
            print(i, f[0], f[1], "dark" if d else "lit", a)
            n += 1
print("arches", n)
