"""Estimate charge at the cell terminals for a study and later wireless retrieval."""

from argparse import SUPPRESS, ArgumentDefaultsHelpFormatter, ArgumentParser
from dataclasses import dataclass, replace
from math import isfinite


@dataclass(frozen=True)
class Plan:
    days: int = 120
    delay: int = 60  # days before enabling GPS
    slots: int = 4  # daily ceiling, including any dry-transition attempts
    skip: float = 0  # percentage of slots suppressed before starting GPS
    seconds: float = 45  # mean over every actual start, including timeouts
    gps_ma: float = 18
    sleep_ua: float = 8  # includes wet tests, regulator, protection and RTC
    cell: float = 200  # mAh
    usable: float = 80  # percentage of label capacity available
    fast_hours: float = 2  # hours per day, even before GPS starts
    fast_interval: float = 30  # seconds between radio events during field hours
    slow_interval: float = 300  # seconds between radio events otherwise
    tx_ma: float = 40
    tx_ms: float = 30
    rx_ma: float = 8
    rx_ms: float = 60
    visits: int = 6
    visit_mah: float = 1  # additional charge per visit
    check_interval: float = 0  # seconds between asynchronous radio checks, 0 disables
    check_ma: float = 8  # incremental whole-tag load
    check_ms: float = 5  # equivalent duration including wake, check and return to sleep

    @property
    def check_ua(self):
        if self.check_interval == 0:
            return 0
        return self.check_ma * self.check_ms / self.check_interval

    @property
    def event_mah(self):
        return (self.tx_ma * self.tx_ms + self.rx_ma * self.rx_ms) / 3_600_000

    def estimate(self):
        if any(not isfinite(x) or x < 0 for x in vars(self).values()):
            raise ValueError("Inputs must be finite and nonnegative")
        if self.days <= 0 or self.delay > self.days or self.fast_hours > 24:
            raise ValueError("Use a positive duration, delay <= duration, and field hours <= 24")
        if self.skip > 100 or self.usable > 100:
            raise ValueError("Percentages must be between 0 and 100")
        if min(self.slow_interval, self.fast_interval, self.cell) <= 0:
            raise ValueError("Capacity and radio intervals must be positive")
        starts = (self.days - self.delay) * self.slots * (1 - self.skip / 100)
        gps = starts * self.gps_ma * self.seconds / 3600
        idle = self.sleep_ua * self.days * 24 / 1000
        events = self.days * 3600 * (self.fast_hours / self.fast_interval
                                    + (24 - self.fast_hours) / self.slow_interval)
        checks = self.check_ua * self.days * 24 / 1000
        radio = events * self.event_mah + checks
        visits = self.visits * self.visit_mah
        total = gps + idle + radio + visits
        budget = self.cell * self.usable / 100
        available = budget - idle - radio - visits
        limit = max(0, available) * 3600 / (starts * self.gps_ma) if starts * self.gps_ma else None
        return dict(starts=starts, gps=gps, idle=idle, radio=radio, visits=visits,
                    total=total, budget=budget, margin=budget - total, limit=limit, checks=checks)


@dataclass(frozen=True)
class Recovery:
    """Keep the study deadline fixed even if GPS switches off early.

    Times are whole days from deployment. All study visits are charged up front.
    The usual usable-capacity haircut covers the study. Additional calendar
    loss is charged only for days beyond the study deadline.
    """

    end_day: int | None = None
    extra_days: int = 90
    reserve_mah: float = 40
    recovery_interval: float = 300
    recovery_ua: float = 8
    extra_visits: int = 3
    loss_pct: float = 1

    def estimate(self, plan):
        full = plan.estimate()
        end = plan.days if self.end_day is None else self.end_day
        if any(x is not None and (not isfinite(x) or x < 0) for x in vars(self).values()):
            raise ValueError("Retrieval inputs must be finite and nonnegative")
        if end > plan.days or not isinstance(end, int):
            raise ValueError("GPS end day must be a whole day within the study")
        if end < plan.delay:
            raise ValueError("GPS end day must be at or after the start delay")
        if self.recovery_interval == 0 or self.loss_pct > 100:
            raise ValueError("Use positive beacon intervals and 0–100% monthly loss")

        active_base = (full["idle"] + full["radio"]) / plan.days
        gps_day = full["gps"] / max(1, plan.days - plan.delay)
        daily = ((self.recovery_ua + plan.check_ua) * 24 / 1000
                 + plan.event_mah * 86400 / self.recovery_interval)
        later_daily = daily + plan.cell * self.loss_pct / 3000
        if later_daily == 0:
            raise ValueError("At least one retrieval load must be positive")
        sessions = self.extra_visits * plan.visit_mah
        required = self.extra_days * later_daily + sessions
        floor = max(required, self.reserve_mah)

        def left(day):
            # Balance at the original study end if we switch after 'day' days.
            return (full["budget"] - full["visits"] - active_base * day
                    - gps_day * max(0, day - plan.delay) - daily * (plan.days - day))

        def extra(balance):
            return max(0, balance - sessions) / later_daily

        # Admit only complete study days that preserve the full future reserve.
        # For the usual slower retrieval cadence, each active day costs more.
        switch = next((d for d in range(end, -1, -1) if left(d) + 1e-9 >= floor), None)
        scheduled = left(end)
        protected = None if switch is None else left(switch)
        return dict(end=end, scheduled=scheduled, scheduled_days=extra(scheduled),
                    target_use=full["budget"] - scheduled + required,
                    daily=daily, later_daily=later_daily, sessions=sessions,
                    required=required, floor=floor, switch=switch, protected=protected,
                    protected_days=None if protected is None else extra(protected))


# Standalone example for unscheduled searches. The GPS dates are illustrative.
FIELD_PLAN = Plan(delay=30, seconds=50, fast_hours=0, check_interval=15)
FIELD_RECOVERY = Recovery(end_day=72, reserve_mah=52, extra_visits=10)


def main():
    preset = ArgumentParser(add_help=False, allow_abbrev=False)
    preset.add_argument("--field", action="store_true",
                        help="six weeks of GPS and on-demand searches through retrieval")
    field = preset.parse_known_args()[0].field
    default = FIELD_PLAN if field else Plan()
    recovery = FIELD_RECOVERY if field else Recovery()
    parser = ArgumentParser(description=__doc__, parents=[preset], allow_abbrev=False,
                            formatter_class=ArgumentDefaultsHelpFormatter)
    labels = (
        "deployment days", "days before GPS begins", "GPS slots per active day",
        "percent skipped before GPS powers on", "mean seconds per GPS attempt",
        "GPS acquisition system current in mA", "whole-tag background current in microamps",
        "cell rating in mAh", "usable percent of capacity", "daily fast beacon hours",
        "fast beacon interval in seconds", "slow beacon interval in seconds",
        "transmit current in mA", "transmit time in ms", "listen current in mA",
        "listen time in ms", "study session allowances", "extra mAh per session",
        "seconds between independent wake checks throughout deployment and recovery (0 disables)",
        "incremental wake check current in mA", "equivalent check duration in ms including overhead",
    )
    for (name, value), label in zip(vars(default).items(), labels):
        parser.add_argument("--" + name.replace("_", "-"), default=value,
                            type=int if name in ("days", "delay", "slots", "visits") else float,
                            help=label)
    parser.add_argument("--compare", action="store_true", help="compare variants of this plan")
    parser.add_argument("--recovery", action="store_true",
                        help="show GPS cutoff and post-study retrieval estimates")
    options = parser.add_argument_group("Retrieval mode (any option enables this report)")
    descriptions = {
        "end_day": "stop GPS after this many days from deployment",
        "extra_days": "target days of retrieval after the study",
        "reserve_mah": "minimum usable mAh protected at study end, including later visits",
        "recovery_interval": "seconds between retrieval beacons",
        "recovery_ua": "retrieval background current in microamps",
        "extra_visits": "additional retrieval sessions at the same cost per visit",
        "loss_pct": "additional percent of rated capacity per 30 days after study end",
    }
    for name, help_text in descriptions.items():
        value = getattr(recovery, name)
        help_text += f" (default: {value if value is not None else 'study end'})"
        options.add_argument("--" + name.replace("_", "-"), help=help_text,
                             type=int if name in ("end_day", "extra_days", "extra_visits") else float,
                             default=SUPPRESS)
    args = vars(parser.parse_args())
    compare = args.pop("compare")
    show_recovery = args.pop("recovery") or field
    args.pop("field")
    overrides = {key: args.pop(key) for key in descriptions if key in args}
    settings = replace(recovery, **overrides)
    plan = Plan(**args)
    rows = {"Selected plan": plan}
    if compare and field:
        rows.update({
            "Passive only": replace(plan, check_interval=0),
            "10 s checks": replace(plan, check_interval=10),
            "30 s checks": replace(plan, check_interval=30),
            "Double check cost": replace(plan, check_ms=2 * plan.check_ms),
            "250 ms reply": replace(plan, rx_ms=250),
            "75 s GPS": replace(plan, seconds=75),
        })
    elif compare:
        rows.update({
            "GPS from day one": replace(plan, delay=0),
            "Day one, skip half": replace(plan, delay=0, skip=50),
            "Day one, 75 s": replace(plan, delay=0, seconds=75),
            "Selected, 75 s": replace(plan, seconds=75),
            "Fast radio all day": replace(plan, fast_hours=24),
            "No fast window": replace(plan, fast_hours=0),
        })
    if show_recovery or overrides:
        try:
            results = {label: settings.estimate(case) for label, case in rows.items()}
        except ValueError as error:
            parser.error(str(error))
        first = results["Selected plan"]
        print(f"Study {plan.days} days. GPS stop requested after {first['end']} days. "
              f"Target {settings.extra_days} additional days.")
        print(f"Retrieval every {settings.recovery_interval:g} s: {first['daily']:.4f} mAh/day "
              f"({first['later_daily']:.4f} with post-study loss). "
              f"Later sessions: {first['sessions']:.1f} mAh.")
        print(f"Target needs {first['required']:.2f} mAh. "
              f"Protect {first['floor']:.2f} usable mAh at day {plan.days}.")
        if plan.check_interval:
            check_cost = plan.check_ua * 24 * (plan.days + settings.extra_days) / 1000
            print(f"Wake checks every {plan.check_interval:g} s add {plan.check_ua:.2f} µA "
                  f"or {check_cost:.2f} mAh through the target date.")
        print(f"With all GPS attempts through day {first['end']}, "
              f"day {plan.days + settings.extra_days} needs {first['target_use']:.2f} "
              f"of {plan.cell * plan.usable / 100:.2f} usable mAh.")
        print("Extra days start at study end. Balances are usable mAh before later sessions.")
        print(f"{'Scenario':<20}   Date only   Extra days    GPS stop day   Protected   Extra days")
        for label, row in results.items():
            extension = (f"{row['scheduled_days']:.1f}" if row['scheduled'] >= row['sessions']
                         else "shortfall")
            guarded = ("     infeasible" if row["switch"] is None else
                       f"{row['switch']:16d}{row['protected']:12.2f}{row['protected_days']:13.1f}")
            print(f"{label:<20}{row['scheduled']:12.2f}{extension:>13}" + guarded)
        return
    print("Charge in mAh. Limit is the break-even mean GPS duration per start.")
    print(f"{'Scenario':<20} Starts    GPS   Idle  Radio Visits  Total Budget  Margin  Limit")
    for label, case in rows.items():
        try:
            result = case.estimate()
        except ValueError as error:
            parser.error(str(error))
        limit = "  n/a" if result["limit"] is None else f"{result['limit']:5.1f}s"
        print((f"{label:<20}" + "{starts:7.1f}{gps:7.1f}{idle:7.1f}{radio:7.1f}"
               "{visits:7.1f}{total:7.1f}{budget:7.1f}{margin:+8.1f} ").format(**result) + limit)


if __name__ == "__main__":
    main()
