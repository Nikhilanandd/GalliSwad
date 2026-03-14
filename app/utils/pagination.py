from dataclasses import dataclass

from sqlalchemy import Select, func, select
from sqlalchemy.orm import Session


@dataclass(slots=True)
class Page:
    items: list
    total: int
    page: int
    page_size: int


def paginate(db: Session, query: Select, page: int = 1, page_size: int = 20) -> Page:
    page = max(page, 1)
    page_size = min(max(page_size, 1), 100)
    total = db.scalar(select(func.count()).select_from(query.subquery())) or 0
    items = db.execute(query.offset((page - 1) * page_size).limit(page_size)).scalars().all()
    return Page(items=items, total=total, page=page, page_size=page_size)
