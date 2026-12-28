import random

from foxpet.core.brain import IDLE, SLEEP, Brain


def run(brain, seconds):
    for _ in range(int(seconds * 10)):
        brain.update(0.1)


def test_tired_fox_naps_and_later_wakes():
    brain = Brain(random.Random(1))
    brain.energy = 5
    run(brain, 3)
    assert brain.state == SLEEP
    for _ in range(610):  # at most 61 seconds
        brain.update(0.1)
        if brain.state != SLEEP:
            break
    assert brain.state == IDLE and brain.energy > 50


def test_manual_sleep_lasts_until_woken():
    brain = Brain(random.Random(1))
    brain.sleep_now()
    run(brain, 300)
    assert brain.state == SLEEP
    brain.wake()
    assert brain.state == IDLE


def test_long_run_stays_in_range_and_uses_every_state():
    brain = Brain(random.Random(2))
    seen = set()
    for _ in range(36000):  # one simulated hour
        brain.update(0.1)
        seen.add(brain.state)
        assert 0 <= brain.energy <= 100
    assert seen == {"idle", "walk", "run", "jump", "sleep"}
