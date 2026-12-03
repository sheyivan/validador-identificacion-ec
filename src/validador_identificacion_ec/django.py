"""Integración con Django: validadores y campo de formulario.

Uso en un modelo::

    from validador_identificacion_ec.django import validar_identificacion

    class Cliente(models.Model):
        identificacion = models.CharField(max_length=13, validators=[validar_identificacion])

Uso en un formulario::

    from validador_identificacion_ec.django import IdentificacionField

    class ClienteForm(forms.Form):
        identificacion = IdentificacionField()
"""

from __future__ import annotations

from django import forms
from django.core.exceptions import ValidationError

from .core import IdentificacionInvalida, TipoIdentificacion, analizar


def validar_identificacion(valor: str) -> None:
    """Acepta cédula o cualquier tipo de RUC."""
    try:
        analizar(valor)
    except IdentificacionInvalida as exc:
        raise ValidationError(str(exc), code="identificacion_invalida") from exc


def validar_solo_cedula(valor: str) -> None:
    try:
        datos = analizar(valor)
    except IdentificacionInvalida as exc:
        raise ValidationError(str(exc), code="cedula_invalida") from exc
    if datos.tipo is not TipoIdentificacion.CEDULA:
        raise ValidationError("Se esperaba una cédula de 10 dígitos.", code="cedula_invalida")


def validar_solo_ruc(valor: str) -> None:
    try:
        datos = analizar(valor)
    except IdentificacionInvalida as exc:
        raise ValidationError(str(exc), code="ruc_invalido") from exc
    if datos.tipo is TipoIdentificacion.CEDULA:
        raise ValidationError("Se esperaba un RUC de 13 dígitos.", code="ruc_invalido")


class IdentificacionField(forms.CharField):
    """Campo de formulario que limpia espacios/guiones y valida cédula o RUC."""

    default_validators = [validar_identificacion]

    def __init__(self, **kwargs):
        kwargs.setdefault("max_length", 15)
        super().__init__(**kwargs)

    def to_python(self, value):
        value = super().to_python(value)
        return value.replace("-", "").replace(" ", "") if value else value
