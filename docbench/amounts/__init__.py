"""Dirham amounts in Arabic and English words.

A copy of the writer from https://github.com/taza-ae/uae-arabic-amounts (MIT, Taza), kept here so that the
generator has no dependency. The rules and their sources are documented there.
"""
from . import arabic, english

__all__ = ["arabic", "english"]
