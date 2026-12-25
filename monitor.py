"""Timing and measurements. Distances use pixels to preserve aspect ratio."""

from math import dist
from statistics import median


def measurements(p, f, w, h):
    def xy(a, i):
        return a[i].x * w, a[i].y * h

    def visible(i):
        return p and p[i].visibility > 0.6 and 0 < p[i].x < 1 and 0 < p[i].y < 1

    if not all(visible(i) for i in (0, 11, 12)):
        return None
    a, b, n = [xy(p, i) for i in (11, 12, 0)]
    span = dist(a, b)
    if span < w * 0.09:
        return None
    sy = (a[1] + b[1]) / 2
    legs = []
    for i in (23, 24):
        if visible(i) and visible(i + 2):
            legs.append((p[i + 2].y - p[i].y) * h / span)
    eye = mouth = None
    if f and dist(n, xy(f, 1)) < span * 0.36:

        def d(i, j):
            return dist(xy(f, i), xy(f, j))

        eye = (d(159, 145) / max(1, d(33, 133)) + d(386, 374) / max(1, d(362, 263))) / 2
        mouth = d(13, 14) / max(1, d(78, 308))
    return (
        span,
        sy,
        (sy - n[1]) / span,
        (n[0] - (a[0] + b[0]) / 2) / span,
        (a[1] - b[1]) / span,
        eye,
        mouth,
        median(legs) if legs else None,
    )


class Monitor:
    def __init__(self):
        self.base = None
        self.total = self.streak = self.away = self.closed = self.opened = self.lean = 0
        self.breaks = 0
        self.snooze = 0
        self.cooldown = 0

    def rest(self):
        if self.streak:
            self.breaks += 1
        self.streak = self.snooze = self.away = 0
        self.closed = self.opened = self.lean = 0

    def step(self, m, dt, interval, rest):
        dt = dt if 0 <= dt <= 2 else 0
        self.cooldown = max(0, self.cooldown - dt)
        posture = eyes = "—"
        sitting = False
        if m is None:
            position = "Out of view"
        elif self.base is None:
            position = "Set seated position"
        else:
            s, y, height, side, tilt, e, o, k = m
            S, Y, H, X, T, E, *_ = self.base
            if k is not None and k > 0.82 or Y - y > 0.54 * S:
                position = "Likely standing"
            else:
                sitting = True
                position = (
                    "Likely seated" if k is not None and k < 0.62 else "Seated estimate"
                )
                posture = (
                    "Closer than usual"
                    if s > 1.24 * S
                    else "Head lowered"
                    if height < H - 0.105
                    else "Leaning sideways"
                    if abs(side - X) > 0.14
                    else "Shoulder tilt"
                    if abs(tilt - T) > 0.115
                    else "Near baseline"
                )
            if e is not None:
                eyes = "Eyes visible"
                if e < (0.54 * E if E and E > 0.13 else 0.12):
                    eyes = "Eyes closed"
                elif o > 0.56:
                    eyes = "Mouth open"
            else:
                eyes = "Face unclear"
        self.closed = self.closed + dt if eyes == "Eyes closed" and sitting else 0
        self.opened = self.opened + dt if eyes == "Mouth open" and sitting else 0
        self.lean = self.lean + dt if sitting and posture != "Near baseline" else 0
        alert = None
        if sitting:
            self.total += dt
            self.streak += dt
            self.away = 0
            if self.streak >= max(interval, self.snooze):
                alert = "Time to move. Stand up and take a walk."
            elif not self.cooldown:
                if self.closed >= 1.6 or self.opened >= 2.5:
                    alert = "Possible tiredness. Rest your eyes for a moment."
                elif self.lean >= 15:
                    alert = posture + ". Try adjusting your position."
        elif self.base and self.streak:
            self.away += dt
            if self.away >= rest:
                self.rest()
        return position, posture, eyes, alert
