"""库（Store）抽象基类。"""
from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Iterable, Iterator
from typing import Generic, TypeVar

T = TypeVar("T")


class BaseStore(ABC, Generic[T]):
    """领域知识库抽象基类。

    统一提供基于 id 的增/查/删与遍历能力；
    具体检索（精确 / 语义）由子类实现 search。
    """

    def __init__(self, records: Iterable[T] | None = None) -> None:
        self._records: dict[str, T] = {}
        if records:
            self.bulk_add(records)

    @abstractmethod
    def _key(self, record: T) -> str:
        """返回某条记录的唯一键。"""
        raise NotImplementedError

    def add(self, record: T) -> None:
        key = self._key(record)
        if key in self._records:
            raise ValueError(f"记录已存在: {key}")
        self._records[key] = record

    def upsert(self, record: T) -> None:
        """新增或覆盖。"""
        self._records[self._key(record)] = record

    def bulk_add(self, records: Iterable[T]) -> None:
        for record in records:
            self.add(record)

    def get(self, key: str) -> T | None:
        return self._records.get(key)

    def remove(self, key: str) -> None:
        self._records.pop(key, None)

    def all(self) -> list[T]:
        return list(self._records.values())

    def __len__(self) -> int:
        return len(self._records)

    def __iter__(self) -> Iterator[T]:
        return iter(self._records.values())

    @abstractmethod
    def search(self, query: str, *, limit: int = 10) -> list[T]:
        """检索接口（精确/语义），由子类实现。"""
        raise NotImplementedError
