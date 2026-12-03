import pytest

pytest.importorskip("django")

from django import forms  # noqa: E402
from django.core.exceptions import ValidationError  # noqa: E402

from validador_identificacion_ec.django import (  # noqa: E402
    IdentificacionField,
    validar_identificacion,
    validar_solo_cedula,
    validar_solo_ruc,
)


class ClienteForm(forms.Form):
    identificacion = IdentificacionField()


def test_validador_acepta_cedula_y_ruc():
    validar_identificacion("1712345675")
    validar_identificacion("1791234561001")


def test_validador_rechaza_numero_invalido():
    with pytest.raises(ValidationError) as exc:
        validar_identificacion("1712345674")
    assert exc.value.code == "identificacion_invalida"


def test_validar_solo_cedula_rechaza_ruc():
    with pytest.raises(ValidationError, match="cédula"):
        validar_solo_cedula("1712345675001")


def test_validar_solo_ruc_rechaza_cedula():
    with pytest.raises(ValidationError, match="RUC"):
        validar_solo_ruc("1712345675")


def test_formulario_limpia_guiones_y_espacios():
    form = ClienteForm(data={"identificacion": "171234567-5"})
    assert form.is_valid(), form.errors
    assert form.cleaned_data["identificacion"] == "1712345675"


def test_formulario_muestra_error_en_espanol():
    form = ClienteForm(data={"identificacion": "1712345674"})
    assert not form.is_valid()
    assert "verificador" in form.errors["identificacion"][0]


@pytest.mark.parametrize("validador", [validar_solo_cedula, validar_solo_ruc])
def test_validadores_especificos_rechazan_numeros_invalidos(validador):
    with pytest.raises(ValidationError):
        validador("0000000000")
