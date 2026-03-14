"""Schémas communs (pagination)."""
from pydantic import BaseModel


class PaginationMeta(BaseModel):
    page: int
    size: int
    total: int
    pages: int
