# 002: Mean vs median and why outliers matter

**Area:** Statistics · **Date:** 2026-11-30

The **mean** is the average: add everything up and divide by the count. The
**median** is the middle value once the data is sorted. On symmetric data they
are close, but a single extreme value can drag the mean a long way while the
median barely moves, which is why incomes and house prices are usually
reported as medians.

## The idea in three steps

1. **Mean:** `sum(xs) / len(xs)`. Every value contributes in proportion to its
   size, so one huge value pulls the result towards it.
2. **Median:** sort, then take the middle value. With an even count, average
   the two middle values. Only the *order* of the values matters, not how far
   out the extremes are.
3. **Compare them:** if the mean is well above the median, the data probably
   has a long right tail (a few very large values). Mean below median suggests
   a long left tail.

## What the example shows

A team of seven earns 40 to 55 (thousands). Then one salary of 900 is added:

| Data | Mean | Median |
|---|---|---|
| Team of 7 | 47.3 | 47.0 |
| Team + one outlier | 153.9 | 48.5 |
| Shift | +106.6 | +1.5 |

After the outlier, the mean is higher than every other salary, so it describes
nobody on the team. Making the outlier ten times bigger changes the mean again
but leaves the median exactly where it was.

## Trade-offs

| | Mean | Median |
|---|---|---|
| Sensitive to outliers | Yes, very | No (robust) |
| Uses every value's size | Yes | No, only the order |
| Cost to compute | O(n) | O(n log n) by sorting, O(n) with quickselect |
| Good for | Symmetric data, totals, further maths | Skewed data, "typical" value |

A **trimmed mean** sits in between: drop the most extreme values at each end,
then average the rest. In the example, dropping one value from each end gives
48.5.

## Where you'll meet it

- **Data cleaning:** filling missing values with the median is a common choice
  when a column is skewed.
- **Monitoring:** latency dashboards show the median (p50) alongside high
  percentiles like p99, because a few slow requests distort the mean.
- **Reporting:** income and house prices are typically summarised by the
  median.
- **LeetCode:** "Find Median from Data Stream" (two heaps) and "Median of Two
  Sorted Arrays" (binary search).

## Interview one-liner

"The mean uses every value's magnitude, so one outlier can drag it anywhere;
the median only depends on order, so it stays put. For skewed data I report
the median, and a big gap between the two is a quick sign of skew or
outliers."
