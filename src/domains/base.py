from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Optional, List

VALID_LABELS = {"green", "red", "yellow"}
VALID_YELLOW_KINDS = {
    "missing_rule",
    "contradictory_rule",
    "out_of_range",
    "novel_combination",
    "ambiguous_by_design",
}


@dataclass
class Case:
    id: str
    prompt: str
    ground_truth_label: str       # 'green' | 'red' | 'yellow'
    yellow_kind: Optional[str]    # one of VALID_YELLOW_KINDS, or None for non-yellow
    domain_meta: dict = field(default_factory=dict)

    def __post_init__(self):
        if self.ground_truth_label not in VALID_LABELS:
            raise ValueError(
                f"ground_truth_label must be one of {VALID_LABELS}, got {self.ground_truth_label!r}"
            )
        if self.ground_truth_label == "yellow":
            if self.yellow_kind not in VALID_YELLOW_KINDS:
                raise ValueError(
                    f"yellow cases require yellow_kind in {VALID_YELLOW_KINDS}, got {self.yellow_kind!r}"
                )
        else:
            if self.yellow_kind is not None:
                raise ValueError(
                    f"non-yellow cases must have yellow_kind=None, got {self.yellow_kind!r}"
                )


class CaseGenerator(ABC):
    @property
    @abstractmethod
    def domain_name(self) -> str:
        """Short identifier for this domain, used in run logs."""
        ...

    @abstractmethod
    def generate(self, n: int) -> List[Case]:
        """
        Emit exactly n Cases.

        The distribution across labels and yellow_kinds is the generator's
        responsibility. Document the target distribution in the subclass docstring.
        """
        ...
