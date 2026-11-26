import sys, numpy as np
from PIL import Image
import w4lib as L, w4city as C, w4scene as S, w4maps as MP

def sheet(key, mi, out):
    M = L.MISSIONS[mi]
    city = C.City(MP.MAPS[key](), seed=40 + mi)
    far = S.far_plane(M, ('far_a_0','far_a_1','far_a_0')[mi], 40 * mi)
    W = city.width
    offs = [int(i * (W - 320) / 11) for i in range(12)]
    cell = []
    for o in offs:
        img, pl = S.compose(M, o, city, far, [], (150, 120, False, False), [])
        cell.append(img)
    sh = np.zeros((4 * 256 + 3 * 4, 3 * 320 + 2 * 4, 3), np.uint8)
    for i, im in enumerate(cell):
        r, c = divmod(i, 3)
        sh[r * 260:r * 260 + 256, c * 324:c * 324 + 320] = im
    Image.fromarray(sh).save(out)
    return city, offs

if __name__ == '__main__':
    for key, mi in (('m10', 0), ('m11', 1), ('m12', 2)):
        city, offs = sheet(key, mi, '../out/_scroll_%s.png' % key)
        print(key, city.ncols, offs)
