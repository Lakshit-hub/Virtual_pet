"""Screen-bounds maths. No Qt here, so it is easy to test.

A rectangle is a tuple: (left, top, width, height).
Monitors left of or above the main one have negative coordinates.
"""


def clamp_position(x, y, width, height, area):
    """Return (x, y) moved so that the whole window lies inside area."""
    left, top, area_width, area_height = area
    max_x = left + max(area_width - width, 0)
    max_y = top + max(area_height - height, 0)
    return (min(max(x, left), max_x), min(max(y, top), max_y))


def nearest_area(px, py, areas):
    """Return the area containing the point, or the closest one."""
    def distance_squared(area):
        left, top, width, height = area
        dx = max(left - px, 0, px - (left + width - 1))
        dy = max(top - py, 0, py - (top + height - 1))
        return dx * dx + dy * dy

    return min(areas, key=distance_squared)


def pick_target(x, y, width, height, area, running, rng):
    """Choose a destination: nearby for walking, farther for running."""
    reach_x, reach_y = (600, 80) if running else (250, 60)
    step = rng.uniform(80, reach_x) * rng.choice((-1, 1))
    target = clamp_position(x + step, y, width, height, area)[0]
    if abs(target - x) < 40:  # against an edge, so go the other way
        step = -step
    return clamp_position(x + step, y + rng.uniform(-reach_y, reach_y),
                          width, height, area)
