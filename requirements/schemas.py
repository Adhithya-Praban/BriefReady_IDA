from typing import Literal

from pydantic import BaseModel


class FindingData(BaseModel):

    kind: Literal[
        "explicit",
        "unclear",
        "missing",
        "excluded"
    ]

    text: str

    quote: str

    question: str


class AnalysisData(BaseModel):

    findings: list[FindingData]