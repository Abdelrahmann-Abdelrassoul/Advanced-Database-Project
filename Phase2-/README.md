# Concurrency Control and MVCC Simulator

This project contains the two parts of the Advanced Database Systems assignment:

- a LaTeX research report on **Concurrency Control and Recovery in High-Contention Environments**
- a small Python implementation of an **MVCC transaction simulator**

The simulator focuses on the core mechanism: transactions read from a stable snapshot, writes remain private until commit, and concurrent write conflicts are detected at commit time.

## Project Structure

```text
.
+-- main.py
+-- mvcc/
|   +-- __init__.py
|   +-- engine.py
+-- report/
|   +-- report.tex
+-- tests/
    +-- test_mvcc.py
```

## Running the Demo

```bash
python main.py
```

The demo runs three scripted scenarios:

1. **Snapshot read during a concurrent write**: shows that uncommitted writes are invisible to other transactions.
2. **Write-write conflict**: shows that two transactions updating the same key cannot both commit if one wrote after the other's snapshot.
3. **Repeatable read behavior**: shows that a transaction keeps reading the same committed version even after another transaction commits a newer value.

## Running Tests

```bash
python -m unittest discover -s tests
```

The tests check snapshot visibility, hidden uncommitted writes, repeatable reads, write conflict detection, and abort behavior.

## Report

The report source is in:

```text
report/report.tex
```

It is written to fit a 3-5 page assignment report excluding references, with emphasis on critical analysis and explicit links to course concepts such as schedules, isolation, serializability, timestamp ordering, and recovery.
