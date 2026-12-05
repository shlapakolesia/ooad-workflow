"""Chain of Responsibility: each tray hands out what it can and passes the rest to the next tray."""

from __future__ import annotations


class AtmError(Exception):
    pass


class InsufficientFundsError(AtmError):
    """The ATM holds less money than requested."""


class CannotDispenseError(AtmError):
    """There is enough money, but the amount cannot be made from the notes left."""


class Tray:
    """One handler of the chain: notes of a single denomination."""

    def __init__(self, denomination: int, count: int):
        if denomination <= 0 or count < 0:
            raise ValueError("denomination must be positive and count non-negative")
        self.denomination = denomination
        self.count = count
        self.next: Tray | None = None

    def set_next(self, tray: Tray) -> Tray:
        """Link the next handler and return it (so that a.set_next(b).set_next(c) works)."""
        self.next = tray
        return tray

    def plan(self, amount: int) -> dict[int, int]:
        """Return {denomination: notes} for ``amount`` without touching the counts.

        Take what you can from this tray and pass the rest to ``self.next``.
        Raise CannotDispenseError if the chain cannot make the amount.
        """
        limit = min(self.count, amount // self.denomination)
        for count in range(limit, -1, -1):
            rest = amount - count * self.denomination
            plan = {self.denomination: count} if count else {}
            if rest == 0:
                return plan
            if self.next is None:
                break
            try:
                return plan | self.next.plan(rest)
            except CannotDispenseError:
                continue
        raise CannotDispenseError(f"Cannot make {amount} with the available notes")


class ATM:
    """Plan a withdrawal with the largest denominations first, then dispense it."""

    def __init__(self, cash: dict[int, int]):
        self._trays: dict[int, Tray] = {}
        self._head: Tray | None = None
        previous = None
        for denomination in sorted(cash, reverse=True):
            tray = Tray(denomination, cash[denomination])
            self._trays[denomination] = tray
            if previous is None:
                self._head = tray
            else:
                previous.set_next(tray)
            previous = tray

    @property
    def balance(self) -> int:
        return sum(tray.denomination * tray.count for tray in self._trays.values())

    def notes(self) -> dict[int, int]:
        return {value: tray.count for value, tray in self._trays.items()}

    def withdraw(self, amount: int) -> dict[int, int]:
        if amount <= 0:
            raise ValueError("The withdrawal amount must be positive")
        if self._head is None or amount > self.balance:
            raise InsufficientFundsError(f"Insufficient funds to withdraw {amount}")
        plan = self._head.plan(amount)
        for value, count in plan.items():
            self._trays[value].count -= count
        return plan
