"""Pruebas de la validación de cédula y RUC.

Todos los números son sintéticos: se construyeron con el algoritmo
para que tengan un dígito verificador correcto, no corresponden a personas.
"""

import pytest

from validador_identificacion_ec import (
    IdentificacionInvalida,
    TipoIdentificacion,
    analizar,
    es_valida,
    validar_cedula,
    validar_ruc,
)

CEDULAS_VALIDAS = [
    ("1712345675", "Pichincha"),
    ("0912345675", "Guayas"),
    ("1310000003", "Manabí"),
    ("0102030400", "Azuay"),
    ("2412345676", "Santa Elena"),
    ("3000000004", "Ecuatorianos registrados en el exterior"),
]


# --- Cédula ---------------------------------------------------------------


@pytest.mark.parametrize(("numero", "provincia"), CEDULAS_VALIDAS)
def test_cedulas_validas(numero, provincia):
    datos = analizar(numero)
    assert datos.tipo is TipoIdentificacion.CEDULA
    assert datos.provincia == provincia
    assert datos.establecimiento is None
    assert validar_cedula(numero)
    assert not validar_ruc(numero)


@pytest.mark.parametrize(
    "numero",
    [
        "1712345674",  # dígito verificador incorrecto
        "1312345675",  # cambia un dígito y el verificador ya no coincide
        "0012345675",  # provincia 00
        "2512345675",  # provincia 25 no existe
        "1762345675",  # tercer dígito 6 en una cédula
        "171234567",  # 9 dígitos
        "17123456750",  # 11 dígitos
    ],
)
def test_cedulas_invalidas(numero):
    assert not validar_cedula(numero)
    with pytest.raises(IdentificacionInvalida):
        analizar(numero)


def test_acepta_espacios_y_guiones():
    assert analizar(" 171234567-5 ").numero == "1712345675"


@pytest.mark.parametrize("valor", ["17123456A5", "", "   ", "abc"])
def test_rechaza_caracteres_no_numericos(valor):
    with pytest.raises(IdentificacionInvalida, match="dígitos"):
        analizar(valor)


def test_rechaza_tipos_que_no_son_texto():
    with pytest.raises(IdentificacionInvalida, match="texto"):
        analizar(1712345675)  # type: ignore[arg-type]


# --- RUC de persona natural -------------------------------------------------


def test_ruc_persona_natural_valido():
    datos = analizar("1712345675001")
    assert datos.tipo is TipoIdentificacion.RUC_PERSONA_NATURAL
    assert datos.provincia == "Pichincha"
    assert datos.establecimiento == "001"
    assert validar_ruc("1712345675001")


def test_ruc_persona_natural_con_cedula_invalida():
    assert not validar_ruc("1712345674001")


def test_ruc_persona_natural_establecimiento_000():
    with pytest.raises(IdentificacionInvalida, match="000"):
        analizar("1712345675000")


# --- RUC de sociedad privada (tercer dígito 9) --------------------------------


@pytest.mark.parametrize("numero", ["1791234561001", "0992345675001", "1398765431001"])
def test_ruc_sociedad_privada_valido(numero):
    datos = analizar(numero)
    assert datos.tipo is TipoIdentificacion.RUC_SOCIEDAD_PRIVADA
    assert datos.establecimiento == "001"


def test_ruc_sociedad_privada_verificador_incorrecto():
    with pytest.raises(IdentificacionInvalida, match="sociedad"):
        analizar("1791234562001")


def test_ruc_sociedad_privada_establecimiento_000():
    with pytest.raises(IdentificacionInvalida, match="000"):
        analizar("1791234561000")


# --- RUC de entidad pública (tercer dígito 6) ---------------------------------


@pytest.mark.parametrize("numero", ["1760001550001", "1360000120001"])
def test_ruc_publico_valido(numero):
    datos = analizar(numero)
    assert datos.tipo is TipoIdentificacion.RUC_SOCIEDAD_PUBLICA
    assert datos.establecimiento == "0001"


def test_ruc_publico_verificador_incorrecto():
    with pytest.raises(IdentificacionInvalida, match="público"):
        analizar("1760001560001")


def test_ruc_publico_establecimiento_0000():
    with pytest.raises(IdentificacionInvalida, match="0000"):
        analizar("1760001550000")


def test_ruc_publico_con_verificador_10_es_invalido():
    # Con 09600012 el módulo 11 da 10, que no es un dígito válido.
    assert not es_valida("0960001200001")


# --- Otros casos -------------------------------------------------------------


@pytest.mark.parametrize("numero", ["1771234567001", "1781234567001"])
def test_ruc_tercer_digito_7_u_8_no_existe(numero):
    with pytest.raises(IdentificacionInvalida, match="tercer dígito"):
        analizar(numero)


@pytest.mark.parametrize("numero", ["17123456", "171234567500", "17123456750011"])
def test_longitudes_invalidas(numero):
    assert not es_valida(numero)


def test_es_valida_acepta_cedula_y_ruc():
    assert es_valida("1712345675")
    assert es_valida("1712345675001")
    assert es_valida("1791234561001")
    assert not es_valida("1712345674")
