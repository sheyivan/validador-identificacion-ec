# validador-identificacion-ec

[![Pruebas](https://github.com/sheyivan/validador-identificacion-ec/actions/workflows/tests.yml/badge.svg)](https://github.com/sheyivan/validador-identificacion-ec/actions/workflows/tests.yml)
![Python](https://img.shields.io/badge/Python-3.10%20%7C%203.11%20%7C%203.12%20%7C%203.13-3776AB?logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-4.2%2B-092E20?logo=django&logoColor=white)
![Licencia MIT](https://img.shields.io/badge/licencia-MIT-green)

Librería de Python para **validar cédulas y RUC de Ecuador**, con mensajes de error en español e **integración opcional con Django** (validador de modelo y campo de formulario).

Sin dependencias obligatorias: el núcleo es Python puro.

## Qué valida

| Tipo | Longitud | Regla principal |
|---|---|---|
| Cédula | 10 | Provincia 01–24 o 30, tercer dígito 0–5, verificador **módulo 10** |
| RUC persona natural | 13 | Cédula válida + establecimiento ≠ `000` |
| RUC sociedad privada / extranjera | 13 | Tercer dígito `9`, verificador **módulo 11** (posición 10), establecimiento ≠ `000` |
| RUC entidad pública | 13 | Tercer dígito `6`, verificador **módulo 11** (posición 9), establecimiento ≠ `0000` |

Además devuelve la **provincia** y el **código de establecimiento**.

## Instalación

```bash
# Solo el validador
pip install "git+https://github.com/sheyivan/validador-identificacion-ec.git"

# Con la integración para Django
pip install "validador-identificacion-ec[django] @ git+https://github.com/sheyivan/validador-identificacion-ec.git"
```

## Uso

```python
from validador_identificacion_ec import analizar, es_valida, IdentificacionInvalida

es_valida("1712345675")        # True
es_valida("171234567-5")       # True (ignora guiones y espacios)

datos = analizar("1791234561001")
datos.tipo             # TipoIdentificacion.RUC_SOCIEDAD_PRIVADA
datos.provincia        # 'Pichincha'
datos.establecimiento  # '001'

try:
    analizar("1712345674")
except IdentificacionInvalida as e:
    print(e)  # El dígito verificador de la cédula no coincide.
```

También están `validar_cedula()` y `validar_ruc()` si solo aceptas un tipo.

### Con Django

```python
from django import forms
from django.db import models
from validador_identificacion_ec.django import IdentificacionField, validar_identificacion


class Cliente(models.Model):
    identificacion = models.CharField(max_length=13, validators=[validar_identificacion])


class ClienteForm(forms.Form):
    identificacion = IdentificacionField()  # limpia guiones/espacios y valida
```

Hay también `validar_solo_cedula` y `validar_solo_ruc`.

## Desarrollo

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
pytest                           # pruebas + cobertura
ruff check .                     # estilo
```

Las pruebas corren en **GitHub Actions** con Python 3.10 a 3.13 en cada push.

## Limitaciones

- La validación es **matemática y de formato**: confirma que el número está bien construido, no que exista o esté activo en el SRI. Para eso hay que consultar al SRI.
- Algunos RUC de sociedades emitidos en los últimos años no cumplen el módulo 11. Si tu sistema debe aceptarlos, combina esta validación con una consulta al SRI.
- Los números de las pruebas son sintéticos (generados con el algoritmo), no de personas reales.

## Licencia

[MIT](LICENSE) © Ivan Cedeño
