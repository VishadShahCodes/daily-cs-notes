"""Mean vs median: how a single outlier moves one and barely touches the other.

Run: python notes/002-mean-vs-median/example.py
"""

import statistics


def mean(xs: list[float]) -> float:
    return sum(xs) / len(xs)


def median(xs: list[float]) -> float:
    s = sorted(xs)
    n = len(s)
    mid = n // 2
    if n % 2 == 1:
        return s[mid]
    return (s[mid - 1] + s[mid]) / 2  # even count: average the two middle values


def trimmed_mean(xs: list[float], k: int) -> float:
    """Drop the k smallest and k largest values, then take the mean."""
    s = sorted(xs)
    return mean(s[k:len(s) - k])


if __name__ == "__main__":
    # Monthly salaries (in thousands) for a small team.
    team = [40, 42, 45, 47, 50, 52, 55]
    assert mean(team) == statistics.mean(team)
    assert median(team) == statistics.median(team) == 47
    print(f"team:          mean={mean(team):.1f}  median={median(team):.1f}")

    # The CEO joins the table. One huge value.
    with_ceo = team + [900]
    print(f"team + CEO:    mean={mean(with_ceo):.1f}  median={median(with_ceo):.1f}")
    assert median(with_ceo) == statistics.median(with_ceo) == 48.5

    # The mean jumps far more than the median does.
    mean_shift = mean(with_ceo) - mean(team)
    median_shift = median(with_ceo) - median(team)
    print(f"shift:         mean +{mean_shift:.1f}  median +{median_shift:.1f}")
    assert mean_shift > 100 and median_shift < 2

    # The mean now sits above every non-CEO salary: it describes nobody.
    assert all(x < mean(with_ceo) for x in team)

    # Make the outlier even bigger: the median does not move at all.
    assert median(team + [9000]) == median(with_ceo)
    assert mean(team + [9000]) > mean(with_ceo)

    # A trimmed mean is a middle ground: drop the extremes, then average.
    tm = trimmed_mean(with_ceo, 1)
    print(f"trimmed mean (drop 1 each end): {tm:.1f}")
    assert abs(tm - median(with_ceo)) < 2

    # Skew check: mean > median suggests a long right tail.
    assert mean(with_ceo) > median(with_ceo)

    print("all checks passed")
