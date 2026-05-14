from __future__ import annotations
from typing import Callable

from mvcc import MVCCEngine, MVCCError


def print_step(description: str, action: Callable[[], object]) -> None:
    print(f"> {description}")
    try:
        result = action()
        if result is not None:
            print(result)
    except MVCCError as exc:
        print(f"ERROR: {exc}")
    print()


def run_demo() -> None:
    print("MVCC Transaction Simulator")
    print("==========================\n")

    print("Scenario 1: snapshot read during a concurrent write")
    engine = MVCCEngine({"x": "10"})
    print_step("begin T1", lambda: engine.begin())
    print_step("begin T2", lambda: engine.begin())
    print_step("T2 writes x = 20 but does not commit", lambda: engine.write("T2", "x", "20"))
    print_step("T1 reads x from its snapshot", lambda: engine.read("T1", "x"))
    print(engine.format_state())
    print()

    print("Scenario 2: write-write conflict")
    engine = MVCCEngine({"x": "10"})
    print_step("begin T1", lambda: engine.begin())
    print_step("begin T2", lambda: engine.begin())
    print_step("T1 writes x = 20", lambda: engine.write("T1", "x", "20"))
    print_step("T2 writes x = 30", lambda: engine.write("T2", "x", "30"))
    print_step("commit T1", lambda: engine.commit("T1"))
    print_step("commit T2", lambda: engine.commit("T2"))
    print(engine.format_state())
    print()

    print("Scenario 3: repeatable read from a stable snapshot")
    engine = MVCCEngine({"balance": "100"})
    print_step("begin T1", lambda: engine.begin())
    print_step("T1 reads balance", lambda: engine.read("T1", "balance"))
    print_step("begin T2", lambda: engine.begin())
    print_step("T2 writes balance = 150", lambda: engine.write("T2", "balance", "150"))
    print_step("commit T2", lambda: engine.commit("T2"))
    print_step("T1 reads balance again", lambda: engine.read("T1", "balance"))
    print(engine.format_state())


def main() -> None:
    run_demo()


if __name__ == "__main__":
    main()
