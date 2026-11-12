"""Common OCR types. Every engine returns OcrLine objects in image pixel coordinates."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field


@dataclass
class OcrLine:
    x0: float
    y0: float
    x1: float
    y1: float
    text: str
    conf: float
    vertical: bool = False
    engine: str = ""
    kind: str = "body"          # set by layout: body | heading | note | header | page_no | noise
    flags: list[str] = field(default_factory=list)
    para: bool = False          # the column starts a paragraph (it is indented)

    @property
    def w(self) -> float:
        return self.x1 - self.x0

    @property
    def h(self) -> float:
        return self.y1 - self.y0

    def to_dict(self) -> dict:
        return asdict(self)

    @staticmethod
    def from_dict(d: dict) -> "OcrLine":
        return OcrLine(**d)
