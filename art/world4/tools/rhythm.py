"""Rhythm metrics of a city (shared by check_world4.py): periodic body runs, neighbouring roof heights, setbacks."""
import numpy as np


def body_periodic_streak(city, maxlag=12):
    """the longest streak, over lags 2..maxlag, of body ids equal to the id `lag` places on: a streak of 2 means a repeated bigram (a periodic run)"""
    ids = [int(n[1:]) for n in city.body_log]
    worst = 0
    for lag in range(2, maxlag + 1):
        run = 0
        for i in range(len(ids) - lag):
            run = run + 1 if ids[i] == ids[i + lag] else 0
            worst = max(worst, run)
    return worst


def neighbour_roof_delta(city):
    """the smallest roof-row difference between neighbouring towers (separated by at most two alley columns); equal-height neighbours make a ruler roofline"""
    bl = [b for b in city.buildings if city.topname[b[0]] not in ("pad_bed", "roof_rail") and b[2] < 80]
    worst = 99
    for a, b in zip(bl, bl[1:]):
        if b[0] - a[1] <= 3:
            worst = min(worst, abs(a[2] - b[2]))
    return worst


def setbacks(city):
    """-> (setback buildings, buildings 5 columns or wider that could take one: roof row >= 30)"""
    cand = [b for b in city.buildings if b[1] - b[0] + 1 >= 5 and b[2] >= 30]
    return sum(1 for b in cand if b[3]), len(cand)
