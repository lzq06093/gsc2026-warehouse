# Coverage of paired mean intervals | Synthetic study

Each row uses 2,000 independent outer seeds. Every sample has 10,000 paired bootstrap replicates. The nominal coverage is 95%. The experiment contains 24,000 synthetic samples. No warehouse order or observed paired difference was resampled for this study.

| Population | Low outcome | High outcome | High probability | True mean |
|---|---:|---:|---:|---:|
| symmetric | -1.00 | 1.00 | 50% | 0 |
| skew85 | -0.52 | 1.83 | 15% | -0.1675 |
| skew97 | -0.52 | 1.83 | 3% | -0.4495 |
| zero | 0 | 0 | 0% | 0 |

The unequal outcomes use the two rounded magnitudes in [limitations](../docs/limitations.md). The probabilities define artificial two-point populations. The zero population is constant. The 500-observation samples are synthetic.

Below and above count the true mean strictly below the lower endpoint and strictly above the upper endpoint. Equality within 1e-12 is covered. Each of those counts plus covered sums to 2,000. A constant sample returns its point for all methods. The points column counts those samples. Omitted pivots counts zero-spread resamples from nonconstant samples for studentization only.

| Population | n | Interval | Covered | Coverage | Below | Above | Points | Omitted pivots |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| symmetric | 50 | Percentile | 1933 | 96.65% | 34 | 33 | 0 | 0 |
| symmetric | 50 | BCa | 1933 | 96.65% | 34 | 33 | 0 | 0 |
| symmetric | 50 | Studentized | 1901 | 95.05% | 49 | 50 | 0 | 0 |
| symmetric | 200 | Percentile | 1921 | 96.05% | 37 | 42 | 0 | 0 |
| symmetric | 200 | BCa | 1924 | 96.20% | 37 | 39 | 0 | 0 |
| symmetric | 200 | Studentized | 1920 | 96.00% | 39 | 41 | 0 | 0 |
| symmetric | 500 | Percentile | 1907 | 95.35% | 55 | 38 | 0 | 0 |
| symmetric | 500 | BCa | 1909 | 95.45% | 52 | 39 | 0 | 0 |
| symmetric | 500 | Studentized | 1909 | 95.45% | 53 | 38 | 0 | 0 |
| skew85 | 50 | Percentile | 1887 | 94.35% | 25 | 88 | 3 | 0 |
| skew85 | 50 | BCa | 1914 | 95.70% | 53 | 33 | 3 | 0 |
| skew85 | 50 | Studentized | 1854 | 92.70% | 58 | 88 | 3 | 101830 |
| skew85 | 200 | Percentile | 1927 | 96.35% | 25 | 48 | 0 | 0 |
| skew85 | 200 | BCa | 1922 | 96.10% | 41 | 37 | 0 | 0 |
| skew85 | 200 | Studentized | 1924 | 96.20% | 47 | 29 | 0 | 0 |
| skew85 | 500 | Percentile | 1905 | 95.25% | 39 | 56 | 0 | 0 |
| skew85 | 500 | BCa | 1908 | 95.40% | 45 | 47 | 0 | 0 |
| skew85 | 500 | Studentized | 1895 | 94.75% | 55 | 50 | 0 | 0 |
| skew97 | 50 | Percentile | 1529 | 76.45% | 11 | 460 | 460 | 0 |
| skew97 | 50 | BCa | 1501 | 75.05% | 39 | 460 | 460 | 0 |
| skew97 | 50 | Studentized | 868 | 43.40% | 31 | 1101 | 460 | 3119980 |
| skew97 | 200 | Percentile | 1863 | 93.15% | 11 | 126 | 1 | 0 |
| skew97 | 200 | BCa | 1962 | 98.10% | 24 | 14 | 1 | 0 |
| skew97 | 200 | Studentized | 1843 | 92.15% | 31 | 126 | 1 | 408733 |
| skew97 | 500 | Percentile | 1896 | 94.80% | 16 | 88 | 0 | 0 |
| skew97 | 500 | BCa | 1924 | 96.20% | 34 | 42 | 0 | 0 |
| skew97 | 500 | Studentized | 1933 | 96.65% | 44 | 23 | 0 | 1461 |
| zero | 50 | Percentile | 2000 | 100.00% | 0 | 0 | 2000 | 0 |
| zero | 50 | BCa | 2000 | 100.00% | 0 | 0 | 2000 | 0 |
| zero | 50 | Studentized | 2000 | 100.00% | 0 | 0 | 2000 | 0 |
| zero | 200 | Percentile | 2000 | 100.00% | 0 | 0 | 2000 | 0 |
| zero | 200 | BCa | 2000 | 100.00% | 0 | 0 | 2000 | 0 |
| zero | 200 | Studentized | 2000 | 100.00% | 0 | 0 | 2000 | 0 |
| zero | 500 | Percentile | 2000 | 100.00% | 0 | 0 | 2000 | 0 |
| zero | 500 | BCa | 2000 | 100.00% | 0 | 0 | 2000 | 0 |
| zero | 500 | Studentized | 2000 | 100.00% | 0 | 0 | 2000 | 0 |

Within each population the same outer samples and bootstrap draws feed all three methods. For one-based population h, size index j and trial i, the outer seed is 2027500000 + 100000 h + 10000 j + i. The bootstrap seed adds 50000000. See the [analysis plan](../docs/analysis_plan.md) for the interval definitions. The recorded interval choice remains undecided.
