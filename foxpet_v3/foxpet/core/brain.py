"""Decides what the fox does. Pure Python (no Qt), so it is easy to test."""
import random

IDLE, WALK, RUN, JUMP, SLEEP = "idle", "walk", "run", "jump", "sleep"

# Tuning: change these to change the fox's personality.
DRAIN = {IDLE: 0.3, WALK: 0.6, RUN: 2.0, JUMP: 1.5}  # energy lost per second
RECOVER = 2.0              # energy gained per second of sleep
TIRED = 20.0               # below this the fox naps by itself
NAP_SECONDS = (30, 60)
JUMP_SECONDS = 0.7


class Brain:
    def __init__(self, rng=None):
        self.rng = rng or random.Random()
        self.energy = 100.0
        self.manual_sleep = False
        self.set_state(IDLE, 2.0)

    def set_state(self, state, seconds):
        self.state = state
        self.time_left = seconds
        self.elapsed = 0.0

    def update(self, dt):
        """Advance time by dt seconds."""
        self.elapsed += dt
        self.time_left -= dt
        if self.state == SLEEP:
            self.energy = min(100.0, self.energy + RECOVER * dt)
            if not self.manual_sleep and self.time_left <= 0:
                self.set_state(IDLE, 3.0)
            return
        self.energy = max(0.0, self.energy - DRAIN[self.state] * dt)
        if self.time_left <= 0:
            self.choose()

    def choose(self):
        """Weighted random choice. A tired fox moves less."""
        if self.energy < TIRED:
            self.nap()
            return
        lively = self.energy / 100.0
        weights = {
            IDLE: 40,
            WALK: 35,
            RUN: 10 * lively,
            JUMP: 10 * lively,
            SLEEP: 15 * (1 - lively),
        }
        state = self.rng.choices(list(weights), weights=list(weights.values()))[0]
        if state == SLEEP:
            self.nap()
        elif state == IDLE:
            self.set_state(IDLE, self.rng.uniform(2, 6))
        elif state == JUMP:
            self.set_state(JUMP, JUMP_SECONDS)
        else:  # walk or run: ends on arrival; this is only a time limit
            self.set_state(state, 10.0)

    def nap(self):
        self.set_state(SLEEP, self.rng.uniform(*NAP_SECONDS))

    def arrived(self):
        if self.state in (WALK, RUN):
            self.set_state(IDLE, self.rng.uniform(1.5, 4))

    def sleep_now(self):
        """From the menu: sleeps until woken."""
        self.manual_sleep = True
        self.set_state(SLEEP, 0)

    def wake(self):
        self.manual_sleep = False
        self.energy = max(self.energy, 50.0)  # so it does not doze off again
        self.set_state(IDLE, 3.0)

    def interrupt(self):
        """After being dragged: stop moving, but stay asleep if sleeping."""
        if self.state != SLEEP:
            self.set_state(IDLE, 2.0)
