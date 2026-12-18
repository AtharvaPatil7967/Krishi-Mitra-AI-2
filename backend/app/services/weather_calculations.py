"""UTC half-open instant windows; precipitation uses preceding-hour intervals.

No interpolation, prorating, duplicate counting, or missing-as-zero values.
Sample counts are exposure proxies, not measured continuous durations.
"""
from datetime import timedelta
from math import fsum
from zoneinfo import ZoneInfo

HOUR = timedelta(hours=1)
IST = ZoneInfo('Asia/Kolkata')


def hourly_window(points, start, end):
    if start.tzinfo is None or end.tzinfo is None or end <= start:
        raise ValueError('Ordered timezone-aware window required')
    times = [p.valid_at for p in points]
    if len(set(times)) != len(times):
        raise ValueError('Duplicate forecast timestamps')
    return sorted((p for p in points if start <= p.valid_at < end), key=lambda p:p.valid_at)


def summary(points, start, end):
    selected = hourly_window(points, start, end)
    expected = []
    stamp = start
    while stamp < end:
        expected.append(stamp)
        stamp += HOUR
    complete = [p.valid_at for p in selected] == expected
    rain = sorted((p for p in points if start <= p.valid_at-HOUR and p.valid_at <= end), key=lambda p:p.valid_at)
    rain_complete = [p.valid_at for p in rain] == [s+HOUR for s in expected] and stamp == end
    return {
        'samples': len(selected), 'expected_samples': len(expected), 'complete': complete,
        'temperature_min_c': min((p.temperature_c for p in selected), default=None) if complete else None,
        'temperature_max_c': max((p.temperature_c for p in selected), default=None) if complete else None,
        'wind_max_kmh': max((p.wind_kmh for p in selected), default=None) if complete else None,
        'precipitation_total_mm': fsum(p.rainfall_mm for p in rain) if rain_complete else None,
    }


def exposure(points, start, end, variable, threshold, above=True):
    selected = hourly_window(points, start, end)
    count = longest = run = 0
    previous = None
    for point in selected:
        value = getattr(point, variable, None)
        if value is None:
            return None
        hit = value > threshold if above else value < threshold
        if previous is None or point.valid_at-previous != HOUR:
            run = 0
        run = run+1 if hit else 0
        longest = max(longest, run)
        count += int(hit)
        previous = point.valid_at
    return {'crossing_samples': count, 'longest_consecutive_samples': longest}


def local_date(point):
    return point.valid_at.astimezone(IST).date()
