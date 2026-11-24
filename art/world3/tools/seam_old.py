"""calibration: the round-3 fills (two stacked 63-row windows, join at row 63) through the round-4 seam metric"""
import numpy as np
import w3rock as R, w3struct as S

OLD = {
    "L": [(('rk_env_d_0', 56, 0), ('rk_env_a_0', 56, 0)), (('rk_env_d_2', 32, 0), ('rk_env_d_2', 56, 0)), (('rk_env_d_3', 24, 0), ('rk_r3a_0', 104, 0)), (('rk_r3a_0', 48, 0), ('rk_env_d_0', 32, 32))],
    "R": [(('rk_env_d_0', 56, 0), ('rk_env_d_3', 24, 16)), (('rk_r3a_2', 64, 0), ('rk_r3a_1', 40, 0)), (('rk_env_d_1', 80, 0), ('rk_r3a_0', 104, 0)), (('rk_env_d_2', 32, 0), ('rk_env_d_0', 32, 32))],
    "F": [(('rk_env_a_0', 56, 0), ('rk_r3a_0', 32, 32)), (('rk_env_d_0', 56, 0), ('rk_r3a_0', 48, 16)), (('rk_env_d_2', 32, 0), ('rk_env_d_2', 56, 0)), (('rk_env_d_3', 16, 16), ('rk_r3a_0', 104, 0))],
}
if __name__ == "__main__":
    allm = []
    for fam in "LRF":
        for v in range(4):
            p = R.fill(fam, 500 + 13 * v + len(fam) * 31, crop=OLD[fam][v])
            m = S.seam_metrics(p, 63)
            allm.append(m)
            print(fam, v, " ".join("%s=%.2f" % (k, m[k]) for k in ("tone", "tone_ref", "ledge_z", "jump", "dirn", "score")))
    print("mean score %.2f max %.2f" % (np.mean([m["score"] for m in allm]), max(m["score"] for m in allm)))
