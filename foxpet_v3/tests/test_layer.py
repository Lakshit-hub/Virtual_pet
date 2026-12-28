"""Uses a fake user32, so it checks our calls, not real Windows behaviour."""
from foxpet.app import win32_layer as w


class FakeUser32:
    def __init__(self):
        self.calls = []

    def FindWindowW(self, *_):
        return 100

    def FindWindowExW(self, *_):
        return 200

    def SetWindowLongPtrW(self, hwnd, index, owner):
        self.calls.append(("owner", owner))

    def SetWindowPos(self, hwnd, after, *_):
        self.calls.append(("z", after))


def test_desktop_mode_is_owned_by_desktop_and_at_bottom():
    fake = FakeUser32()
    w.apply_layer(fake, 1, False)
    assert fake.calls == [("owner", 100), ("z", w.HWND_BOTTOM)]


def test_float_mode_has_no_owner_and_is_topmost():
    fake = FakeUser32()
    w.apply_layer(fake, 1, True)
    assert fake.calls == [("owner", 0), ("z", w.HWND_TOPMOST)]
