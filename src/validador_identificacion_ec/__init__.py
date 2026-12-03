"""Validador de cédula y RUC de Ecuador, con integración opcional para Django."""

from .core import (
    PROVINCIAS,
    Identificacion,
    IdentificacionInvalida,
    TipoIdentificacion,
    analizar,
    es_valida,
    validar_cedula,
    validar_ruc,
)

__all__ = [
    "PROVINCIAS",
    "Identificacion",
    "IdentificacionInvalida",
    "TipoIdentificacion",
    "analizar",
    "es_valida",
    "validar_cedula",
    "validar_ruc",
]

__version__ = "0.1.0"
