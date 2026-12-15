from typing import List, Literal, Optional
from pydantic import BaseModel, Field, model_validator

from core.config import DEFAULT_ZOOM_IN, DEFAULT_ZOOM_OUT, WHITE_BACKGROUND


class StudentInfo(BaseModel):
    hall_ticket: str = Field(..., min_length=1, max_length=10)
    name: str = Field(..., min_length=1)
    father_name: str = Field(..., min_length=1)
    gender: Literal["male", "female", "Male", "Female"]
    type: str = Field(..., min_length=1)  # Regular / Supplementary
    regulation: Optional[Literal["R20", "R23", "R26", "r20", "r23", "r26"]] = None


class AcademicInfo(BaseModel):
    branch: str = Field(..., min_length=1)
    year: str = Field(..., min_length=1)
    semester: str = Field(..., min_length=1)


class ExaminationInfo(BaseModel):
    month_year: str = Field(..., min_length=1)


class SubjectItem(BaseModel):
    number: int = Field(..., ge=1, le=12)
    name: str = Field(..., min_length=1)


class CertificateInfo(BaseModel):
    name: str = Field(..., min_length=1)
    date: str = Field(..., min_length=1)


class PhotoOptions(BaseModel):
    zoom_out: float = Field(default=DEFAULT_ZOOM_OUT, ge=0.0, lt=1.0)
    zoom_in: float = Field(default=DEFAULT_ZOOM_IN, ge=0.0, lt=0.5)
    white_background: bool = Field(default=WHITE_BACKGROUND)

    @model_validator(mode="after")
    def validate_exclusive_zoom(self) -> "PhotoOptions":
        if self.zoom_out > 0 and self.zoom_in > 0:
            raise ValueError("Use either zoom_out or zoom_in, not both at the same time.")
        return self


class HallTicketPayload(BaseModel):
    student: StudentInfo
    academic: AcademicInfo
    examination: ExaminationInfo
    subjects: List[SubjectItem] = Field(..., max_length=12)
    certificate: CertificateInfo
    photo_options: PhotoOptions = Field(default_factory=PhotoOptions)

    @model_validator(mode="after")
    def validate_unique_subject_numbers(self) -> "HallTicketPayload":
        numbers = [subject.number for subject in self.subjects]
        if len(numbers) != len(set(numbers)):
            raise ValueError("Subject numbers must be unique.")
        return self