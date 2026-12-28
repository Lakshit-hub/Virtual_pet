from foxpet.app.geometry import clamp_position, nearest_area

MAIN = (0, 0, 1920, 1040)
LEFT = (-1280, 0, 1280, 984)


def test_inside_is_unchanged():
    assert clamp_position(100, 100, 180, 160, MAIN) == (100, 100)


def test_pushed_back_from_edges():
    assert clamp_position(5000, -50, 180, 160, MAIN) == (1740, 0)


def test_monitor_with_negative_coordinates():
    assert clamp_position(-2000, 900, 180, 160, LEFT) == (-1280, 824)


def test_nearest_monitor():
    assert nearest_area(-10, 500, [MAIN, LEFT]) == LEFT
    assert nearest_area(3000, 500, [MAIN, LEFT]) == MAIN
