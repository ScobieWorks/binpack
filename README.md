# binpack

`binpack` is a lightweight command‑line tool that estimates how many standard containers are needed to hold a list of items. It implements a deterministic **First‑Fit Decreasing (FFD)** heuristic: items are sorted by decreasing volume and then placed into the first container that can accommodate them. The algorithm is fast, requires no external dependencies, and produces a human‑readable table that can be inspected or used by a planner.

## Installation

The project contains only a single Python module (`binpack.py`) and requires **Python 3.11+**. No external dependencies are needed.

```bash
# copy the file to a directory in your PATH
cp binpack.py /usr/local/bin/binpack
chmod +x /usr/local/bin/binpack
```

## Input files

* **items.csv** – CSV file with the following columns:

```
item_id,weight_kg,volume_l,length_cm,width_cm,height_cm
```

* **container.json** – JSON file describing the container limits:

```json
{
  "max_weight_kg": 10,
  "max_volume_l": 20,
  "max_length_cm": 30,
  "max_width_cm": 30,
  "max_height_cm": 30
}
```

All numeric values are interpreted as floating‑point numbers.

## Usage

```bash
binpack items.csv container.json
```

Optional JSON report:

```bash
binpack items.csv container.json --report report.json
```

### Output

The tool prints a plain‑text table to **stdout**:

```
Container ID | Items | Total Weight (kg) | Total Volume (l) | Tightest Dimension (cm)
1 | id1,id2 | 3.00 | 3.00 | 10.00
```

If `--report` is supplied, a JSON file is written containing the same information plus a summary:

```json
{
  "containers": [
    {
      "id": 1,
      "items": ["id1", "id2"],
      "total_weight_kg": 3.0,
      "total_volume_l": 3.0,
      "tightest_dimension_cm": 10.0
    }
  ],
  "summary": {
    "total_containers": 1,
    "weight_utilization_percent": 30.0,
    "volume_utilization_percent": 30.0
  }
}
```

### Exit codes

* `0` – All items were assigned successfully.
* `1` – At least one item cannot fit into a container even alone; an error message is written to **stderr**.

## Example

```bash
$ cat items.csv
item_id,weight_kg,volume_l,length_cm,width_cm,height_cm
a,1,1,10,10,10
b,1,1,10,10,10
c,1,1,10,10,10

$ cat container.json
{
  "max_weight_kg": 5,
  "max_volume_l": 5,
  "max_length_cm": 20,
  "max_width_cm": 20,
  "max_height_cm": 20
}

$ binpack items.csv container.json
Container ID | Items | Total Weight (kg) | Total Volume (l) | Tightest Dimension (cm)
1 | a,b,c | 3.00 | 3.00 | 10.00
```

## License

This project is released under the MIT license.  (License file omitted in this submission per instructions.)

## Installation

```bash
pip install git+https://github.com/ScobieWorks/binpack.git
```

## Limitations
<!-- generated-limitations:76c7389e2e4d99e46979e3fbb942873e37fcb9815d5669703287abba79449e5c -->
- The text reader in `binpack.py` uses UTF-8; supply UTF-8 text for that reading path.
<!-- /generated-limitations -->
