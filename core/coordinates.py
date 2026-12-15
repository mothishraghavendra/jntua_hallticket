from dataclasses import dataclass
from typing import Dict, Optional, Tuple

PointTuple = Tuple[Optional[float], Optional[float]]


@dataclass(frozen=True)
class Page1Coordinates:
    BRANCH: PointTuple = (260, 135)
    SEMESTER: PointTuple = (501.2, 165.0)
    MONTH_YEAR: PointTuple = (242, 306)
    STUDENT_NAME: PointTuple = (242, 340)
    FATHER_NAME: PointTuple = (242, 387)

    HALL_TICKET: Tuple[PointTuple, ...] = (
        (233, 275),
        (260, 275),
        (290, 275),
        (320, 275),
        (350, 275),
        (380, 275),
        (410, 275),
        (440, 275),
        (470, 275),
        (500, 275),
    )

    SUBJECTS: Tuple[PointTuple, ...] = (
        (95, 480.1),
        (95, 510.0),
        (95, 535.5),
        (95, 565.5),
        (95, 593.4),
        (95, 623.2),
        (350.0, 480.7),
    )

    GENDER_CHECKBOXES: Dict[str, Tuple[float, float]] = None
    REGULATION_TICKS: Dict[str, Tuple[float, float]] = None

    def __post_init__(self):
        object.__setattr__(
            self,
            "GENDER_CHECKBOXES",
            {
                "male": (275.0, 417.8),
                "female": (450.0, 416.8),
            },
        )
        object.__setattr__(
            self,
            "REGULATION_TICKS",
            {
                "R20": (325.5, 210.8),
                "R23": (418.2, 210.8),
                "R26": (465.8, 210.8),
            },
        )


@dataclass(frozen=True)
class Page2Coordinates:
    CERTIFICATE_NAME: PointTuple = (260.6, 102.3)
    CERTIFICATE_DATE: PointTuple = (215.7, 123.9)


@dataclass(frozen=True)
class HallTicketBlockCoordinates:
    HALL_TICKET: Tuple[PointTuple, ...]
    STUDENT_NAME: PointTuple
    FATHER_NAME: PointTuple
    MONTH_YEAR: PointTuple
    EXAM_TYPE: PointTuple
    YEAR: PointTuple
    SEMESTER: PointTuple
    SUBJECTS: Tuple[PointTuple, ...]
    PHOTO_TOP_LEFT: PointTuple
    PHOTO_BOTTOM_RIGHT: PointTuple


PAGE_1_COORDS = Page1Coordinates()
PAGE_2_COORDS = Page2Coordinates()

PAGE_3_DUPLICATE_COORDS = HallTicketBlockCoordinates(
    HALL_TICKET=(
        (365, 95),
        (385, 95),
        (405, 95),
        (425, 95),
        (443, 95),
        (461, 95),
        (483, 95),
        (500, 95),
        (520, 95),
        (540, 95),
    ),
    STUDENT_NAME=(250.0, 120.4),
    FATHER_NAME=(250.0, 140.0),
    MONTH_YEAR=(250.0, 155.9),
    EXAM_TYPE=(250.0, 172.6),
    YEAR=(522.3, 74),
    SEMESTER=(558.4, 74),
    SUBJECTS=(
        (90, 225),
        (90, 243),
        (90, 263),
        (90, 283),
        (90, 300),
        (90, 320),
        (325, 225),
    ),
    PHOTO_TOP_LEFT=(487.55, 106.90),
    PHOTO_BOTTOM_RIGHT=(577.70, 201.35),
)

PAGE_3_ORIGINAL_COORDS = HallTicketBlockCoordinates(
    HALL_TICKET=(
        (365, 486),
        (385, 486),
        (405, 486),
        (425, 486),
        (443, 486),
        (461, 486),
        (483, 486),
        (500, 486),
        (520, 486),
        (540, 486),
    ),
    STUDENT_NAME=(250.0, 510),
    FATHER_NAME=(250.0, 530),
    MONTH_YEAR=(250.0, 547),
    EXAM_TYPE=(250.0, 563),
    YEAR=(522.3, 465),
    SEMESTER=(558.4, 465),
    SUBJECTS=(
        (90, 620),
        (90, 640),
        (90, 660),
        (90, 677),
        (90, 697),
        (90, 717),
        (330, 620),
    ),
    PHOTO_TOP_LEFT=(497.35, 503.05),
    PHOTO_BOTTOM_RIGHT=(587.50, 597.50),
)