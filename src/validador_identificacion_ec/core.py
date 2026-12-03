"""Validación de cédulas y RUC de Ecuador.

Reglas implementadas:

* **Cédula** (10 dígitos): provincia válida (01-24 o 30), tercer dígito entre 0 y 5
  y dígito verificador calculado con módulo 10.
* **RUC de persona natural** (13 dígitos): una cédula válida seguida de un código
  de establecimiento distinto de ``000``.
* **RUC de sociedad privada o extranjera** (13 dígitos): tercer dígito ``9``,
  dígito verificador (posición 10) con módulo 11 y establecimiento distinto de ``000``.
* **RUC de entidad pública** (13 dígitos): tercer dígito ``6``, dígito verificador
  (posición 9) con módulo 11 y establecimiento (últimos 4 dígitos) distinto de ``0000``.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

PROVINCIAS: dict[int, str] = {
    1: "Azuay",
    2: "Bolívar",
    3: "Cañar",
    4: "Carchi",
    5: "Cotopaxi",
    6: "Chimborazo",
    7: "El Oro",
    8: "Esmeraldas",
    9: "Guayas",
    10: "Imbabura",
    11: "Loja",
    12: "Los Ríos",
    13: "Manabí",
    14: "Morona Santiago",
    15: "Napo",
    16: "Pastaza",
    17: "Pichincha",
    18: "Tungurahua",
    19: "Zamora Chinchipe",
    20: "Galápagos",
    21: "Sucumbíos",
    22: "Orellana",
    23: "Santo Domingo de los Tsáchilas",
    24: "Santa Elena",
    30: "Ecuatorianos registrados en el exterior",
}

_COEF_SOCIEDAD_PRIVADA = (4, 3, 2, 7, 6, 5, 4, 3, 2)
_COEF_SOCIEDAD_PUBLICA = (3, 2, 7, 6, 5, 4, 3, 2)


class TipoIdentificacion(str, Enum):
    CEDULA = "cedula"
    RUC_PERSONA_NATURAL = "ruc_persona_natural"
    RUC_SOCIEDAD_PRIVADA = "ruc_sociedad_privada"
    RUC_SOCIEDAD_PUBLICA = "ruc_sociedad_publica"


class IdentificacionInvalida(ValueError):
    """Se lanza cuando un número no es una cédula o RUC válido."""


@dataclass(frozen=True)
class Identificacion:
    numero: str
    tipo: TipoIdentificacion
    provincia: str
    establecimiento: str | None = None


def _limpiar(numero: str) -> str:
    if not isinstance(numero, str):
        raise IdentificacionInvalida("El número debe ser un texto (str).")
    limpio = numero.strip().replace("-", "").replace(" ", "")
    if not limpio.isdigit():
        raise IdentificacionInvalida("El número solo puede contener dígitos.")
    return limpio


def _provincia(numero: str) -> str:
    codigo = int(numero[:2])
    if codigo not in PROVINCIAS:
        raise IdentificacionInvalida(f"Código de provincia inválido: {numero[:2]}.")
    return PROVINCIAS[codigo]


def _digito_modulo10(digitos: str) -> int:
    total = 0
    for i, d in enumerate(digitos):
        valor = int(d) * (2 if i % 2 == 0 else 1)
        total += valor - 9 if valor > 9 else valor
    return (10 - total % 10) % 10


def _digito_modulo11(digitos: str, coeficientes: tuple[int, ...]) -> int:
    total = sum(int(d) * c for d, c in zip(digitos, coeficientes, strict=True))
    residuo = total % 11
    digito = 0 if residuo == 0 else 11 - residuo
    if digito == 10:
        raise IdentificacionInvalida("El dígito verificador calculado no es válido.")
    return digito


def _validar_cedula(numero: str) -> str:
    if len(numero) != 10:
        raise IdentificacionInvalida("La cédula debe tener 10 dígitos.")
    provincia = _provincia(numero)
    if int(numero[2]) > 5:
        raise IdentificacionInvalida("El tercer dígito de una cédula debe estar entre 0 y 5.")
    if _digito_modulo10(numero[:9]) != int(numero[9]):
        raise IdentificacionInvalida("El dígito verificador de la cédula no coincide.")
    return provincia


def analizar(numero: str) -> Identificacion:
    """Valida una cédula o RUC y devuelve sus datos.

    Lanza :class:`IdentificacionInvalida` con un mensaje en español si no es válido.
    """
    numero = _limpiar(numero)

    if len(numero) == 10:
        provincia = _validar_cedula(numero)
        return Identificacion(numero, TipoIdentificacion.CEDULA, provincia)

    if len(numero) != 13:
        raise IdentificacionInvalida("Debe tener 10 dígitos (cédula) o 13 dígitos (RUC).")

    provincia = _provincia(numero)
    tercer = int(numero[2])

    if tercer <= 5:
        _validar_cedula(numero[:10])
        establecimiento = numero[10:]
        if establecimiento == "000":
            raise IdentificacionInvalida("El código de establecimiento no puede ser 000.")
        return Identificacion(
            numero, TipoIdentificacion.RUC_PERSONA_NATURAL, provincia, establecimiento
        )

    if tercer == 6:
        if _digito_modulo11(numero[:8], _COEF_SOCIEDAD_PUBLICA) != int(numero[8]):
            raise IdentificacionInvalida("El dígito verificador del RUC público no coincide.")
        establecimiento = numero[9:]
        if establecimiento == "0000":
            raise IdentificacionInvalida("El código de establecimiento no puede ser 0000.")
        return Identificacion(
            numero, TipoIdentificacion.RUC_SOCIEDAD_PUBLICA, provincia, establecimiento
        )

    if tercer == 9:
        if _digito_modulo11(numero[:9], _COEF_SOCIEDAD_PRIVADA) != int(numero[9]):
            raise IdentificacionInvalida("El dígito verificador del RUC de sociedad no coincide.")
        establecimiento = numero[10:]
        if establecimiento == "000":
            raise IdentificacionInvalida("El código de establecimiento no puede ser 000.")
        return Identificacion(
            numero, TipoIdentificacion.RUC_SOCIEDAD_PRIVADA, provincia, establecimiento
        )

    raise IdentificacionInvalida("El tercer dígito del RUC debe ser 0-5, 6 o 9.")


def es_valida(numero: str) -> bool:
    """Devuelve ``True`` si el número es una cédula o RUC válido."""
    try:
        analizar(numero)
    except IdentificacionInvalida:
        return False
    return True


def validar_cedula(numero: str) -> bool:
    """Devuelve ``True`` solo si el número es una cédula válida (10 dígitos)."""
    try:
        return analizar(numero).tipo is TipoIdentificacion.CEDULA
    except IdentificacionInvalida:
        return False


def validar_ruc(numero: str) -> bool:
    """Devuelve ``True`` solo si el número es un RUC válido de cualquier tipo."""
    try:
        return analizar(numero).tipo is not TipoIdentificacion.CEDULA
    except IdentificacionInvalida:
        return False
