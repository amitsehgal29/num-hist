# num-hist

Build an equal-width histogram of numeric values.

Standard library only. Python 3.9+.

## How it works

Each non-empty line is one number. Blank lines and lines starting with `#` are ignored. A line that is not a number is skipped and counted in `skipped`. `nan` and infinity are rejected.

Values are split into equal-width bins between the minimum and the maximum. Bins are half-open, `[start, end)`, except the last bin, which includes the maximum and is written with `]`.

If every value is the same, the result is a single bin.

## Usage

```bash
python3 num_hist.py --bins 4 samples/latencies.txt
```

Values can also come from stdin (`-` or no path).

| Option | Meaning |
| --- | --- |
| `--bins N` | Number of equal-width bins. Default 5. |

## Output

Stdout is a tab-separated table: bin number, start, end, count, and share of numeric values as a percentage.

Stderr is one JSON summary: `values`, `skipped`, `bins`, `min`, `max`, `mean`, and `status`.

Exit codes: `0` ok, `2` usage or input error.

## Sample

`samples/latencies.txt` holds fictional pipeline step durations in seconds, plus one non-numeric line.

```text
$ python3 num_hist.py --bins 4 samples/latencies.txt
bin	start	end	count	share_pct
1	[12	31)	7	36.84
2	[31	50)	6	31.58
3	[50	69)	3	15.79
4	[69	88]	3	15.79
```

Stderr:

```json
{"bins": 4, "max": 88.0, "mean": 40.8421052631579, "min": 12.0, "skipped": 1, "status": "ok", "values": 19}
```

## Tests

```bash
python3 -m unittest discover -s tests -v
```

## Limits

Bins are equal width, not equal count. The input is one number per line, not a CSV column. Skipped lines are counted but not listed.
