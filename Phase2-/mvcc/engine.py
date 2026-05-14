from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class MVCCError(Exception):
    """Raised when a transaction operation is invalid."""


class TransactionStatus(str, Enum):
    ACTIVE = "ACTIVE"
    COMMITTED = "COMMITTED"
    ABORTED = "ABORTED"


@dataclass(frozen=True)
class Version:
    value: str
    created_at: int
    created_by: str


@dataclass
class Transaction:
    name: str
    start_ts: int
    status: TransactionStatus = TransactionStatus.ACTIVE
    writes: dict[str, str] = field(default_factory=dict)


class MVCCEngine:
    """A small snapshot-isolation style MVCC engine for teaching purposes."""

    def __init__(self, initial_data: dict[str, str] | None = None) -> None:
        self._clock = 0
        self._next_txn_id = 1
        self._transactions: dict[str, Transaction] = {}
        self._versions: dict[str, list[Version]] = {}

        for key, value in (initial_data or {}).items():
            self._versions[key] = [Version(value=str(value), created_at=0, created_by="SYSTEM")]

    def begin(self) -> str:
        name = f"T{self._next_txn_id}"
        self._next_txn_id += 1
        self._transactions[name] = Transaction(name=name, start_ts=self._clock)
        return f"{name} started at timestamp {self._clock}"

    def read(self, transaction_name: str, key: str) -> str:
        transaction = self._require_active(transaction_name)

        if key in transaction.writes:
            return transaction.writes[key]

        version = self._visible_version(key, transaction.start_ts)
        if version is None:
            return "NULL"
        return version.value

    def write(self, transaction_name: str, key: str, value: str) -> str:
        transaction = self._require_active(transaction_name)
        transaction.writes[key] = str(value)
        return f"{transaction.name} staged {key} = {value}"

    def commit(self, transaction_name: str) -> str:
        transaction = self._require_active(transaction_name)
        self._check_write_conflicts(transaction)

        self._clock += 1
        commit_ts = self._clock
        for key, value in transaction.writes.items():
            self._versions.setdefault(key, []).append(
                Version(value=value, created_at=commit_ts, created_by=transaction.name)
            )

        transaction.status = TransactionStatus.COMMITTED
        return f"{transaction.name} committed at timestamp {commit_ts}"

    def abort(self, transaction_name: str) -> str:
        transaction = self._require_active(transaction_name)
        transaction.writes.clear()
        transaction.status = TransactionStatus.ABORTED
        return f"{transaction.name} aborted"

    def format_state(self) -> str:
        lines = ["Version chains:"]
        if not self._versions:
            lines.append("  <empty>")
        for key in sorted(self._versions):
            versions = sorted(self._versions[key], key=lambda version: version.created_at)
            chain = " -> ".join(
                f"{version.value}@{version.created_at}({version.created_by})"
                for version in versions
            )
            lines.append(f"  {key}: {chain}")

        active = [
            f"{txn.name}(start={txn.start_ts}, writes={txn.writes})"
            for txn in self._transactions.values()
            if txn.status == TransactionStatus.ACTIVE
        ]
        lines.append("Active transactions:")
        lines.extend(f"  {entry}" for entry in active)
        if not active:
            lines.append("  <none>")
        return "\n".join(lines)

    def _require_active(self, transaction_name: str) -> Transaction:
        transaction = self._transactions.get(transaction_name)
        if transaction is None:
            raise MVCCError(f"unknown transaction {transaction_name}")
        if transaction.status != TransactionStatus.ACTIVE:
            raise MVCCError(f"{transaction_name} is {transaction.status.value.lower()}")
        return transaction

    def _visible_version(self, key: str, snapshot_ts: int) -> Version | None:
        visible = [
            version
            for version in self._versions.get(key, [])
            if version.created_at <= snapshot_ts
        ]
        if not visible:
            return None
        return max(visible, key=lambda version: version.created_at)

    def _check_write_conflicts(self, transaction: Transaction) -> None:
        for key in transaction.writes:
            latest = self._latest_version(key)
            if latest is not None and latest.created_at > transaction.start_ts:
                transaction.writes.clear()
                transaction.status = TransactionStatus.ABORTED
                raise MVCCError(
                    f"{transaction.name} aborted: {key} was committed after its snapshot"
                )

    def _latest_version(self, key: str) -> Version | None:
        versions = self._versions.get(key, [])
        if not versions:
            return None
        return max(versions, key=lambda version: version.created_at)
