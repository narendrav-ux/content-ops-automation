"""Demo budget store. Replace it with a class that talks to your own system."""


class DemoBackend:
    def __init__(self, budgets: dict[int, int]):
        self.budgets = dict(budgets)

    def refill(self, module: int, add: int, dry_run: bool) -> tuple[int, int]:
        """Return (old budget, new budget). Raise an error if it cannot be done."""
        if module not in self.budgets:
            raise KeyError(f"module {module} not found")
        old = self.budgets[module]
        if not dry_run:
            self.budgets[module] = old + add
        return old, old + add
