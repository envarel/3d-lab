"""Vertical wheel dynamics in SI units, relative to static equilibrium."""
from dataclasses import dataclass
from math import copysign, isfinite
from typing import NamedTuple


@dataclass(frozen=True)
class Tune:
    front_rate: float
    rear_rate: float
    compression: float
    rebound: float
    tire_rate: float
    tire_damping: float
    stops: tuple  # (fraction of half travel, additional spring rate)
    follow_ground: bool = False
    wheel_mass: float = 79
    front_limit: float = .20066
    rear_limit: float = .22098

    def __post_init__(self):
        for value in (self.front_rate, self.rear_rate, self.wheel_mass,
                      self.front_limit, self.rear_limit, self.tire_rate):
            if not isfinite(value) or value <= 0:
                raise ValueError('Expected positive mass, rates and travel limits')
        for value in (self.compression, self.rebound, self.tire_damping):
            if not isfinite(value) or value < 0:
                raise ValueError('Invalid damping')
        for threshold, rate in self.stops:
            if not 0 <= threshold <= 1 or not isfinite(rate) or rate < 0:
                raise ValueError('Invalid bump stop')


SHAKEDOWN = Tune(58700, 53900, 4260, 5730, 387000, 1030, ((.68, 295000),))
RIDGE = Tune(62700, 58600, 4910, 6240, 536000, 1680, ((.71, 260000), (.93, 820000)), True)


class Response(NamedTuple):
    force: float
    travel: float
    load: float


@dataclass
class Corner:
    tune: Tune
    front: bool
    height: float = 0
    velocity: float = 0
    previous_ground: float = 0

    def step(self, dt, ground, chassis, chassis_velocity, static_load):
        """Advance one fixed substep. Travel is clipped for the visible linkage only."""
        if not all(map(isfinite, (dt, ground, chassis, chassis_velocity, static_load))) or dt <= 0 or static_load < 0:
            raise ValueError('Invalid step inputs')
        t = self.tune
        limit = t.front_limit if self.front else t.rear_limit
        spring = t.front_rate if self.front else t.rear_rate
        gap = self.height - chassis
        speed = self.velocity - chassis_velocity
        stops = sum(rate * max(0, abs(gap) - limit * fraction) for fraction, rate in t.stops)
        force = spring * gap + speed * (t.compression if speed > 0 else t.rebound) + copysign(stops, gap)
        road_speed = (ground - self.previous_ground) / dt if t.follow_ground else 0
        self.previous_ground = ground
        tire = max(-static_load, t.tire_rate * (ground - self.height)
                   - t.tire_damping * (self.velocity - road_speed))
        self.velocity += (tire - force) * dt / t.wheel_mass
        self.height += self.velocity * dt
        return Response(force, max(-limit, min(limit, self.height - chassis)), tire + static_load)
