"""
Pruebas automatizadas para los modelos de datos de EmprendeCopy.
Se enfocan en Pydantic y lógica local, sin realizar llamadas reales a Groq.
"""

import pytest
import sys
import os

# Agregamos la ruta base para poder importar generar.py
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from pydantic import ValidationError
from generar import ContenidoComercial

def crear_datos_validos():
    return {
        "titulo_comercial": "Velas Aromáticas Premium",
        "descripcion": "Descubrí nuestras velas aromáticas hechas con cera de soja, ideales para tu hogar.",
        "publicacion_redes": "¡Dale luz a tu vida con nuestras nuevas velas! Perfectas para regalar o relajarte.",
        "llamada_accion": "Comprá ahora",
        "palabras_clave": ["velas", "aromas", "decoracion"],
        "hashtags": ["#velas", "#decoracion"]
    }

def test_contenido_valido():
    datos = crear_datos_validos()
    modelo = ContenidoComercial.model_validate(datos)
    assert modelo.titulo_comercial == datos["titulo_comercial"]
    assert len(modelo.hashtags) == 2

def test_titulo_demasiado_corto():
    datos = crear_datos_validos()
    datos["titulo_comercial"] = "A" # Muy corto
    with pytest.raises(ValidationError):
        ContenidoComercial.model_validate(datos)

def test_descripcion_vacia():
    datos = crear_datos_validos()
    datos["descripcion"] = "" # Menos de 20 caracteres / vacío
    with pytest.raises(ValidationError):
        ContenidoComercial.model_validate(datos)

def test_hashtags_sin_numeral_se_corrige_automaticamente():
    datos = crear_datos_validos()
    datos["hashtags"] = ["velas", "sinnumeral"]
    modelo = ContenidoComercial.model_validate(datos)
    assert modelo.hashtags[0] == "#velas"
    assert modelo.hashtags[1] == "#sinnumeral"

def test_lista_de_hashtags_vacia():
    datos = crear_datos_validos()
    datos["hashtags"] = []
    with pytest.raises(ValidationError):
        ContenidoComercial.model_validate(datos)
        
def test_lista_de_hashtags_con_espacios_vacios_falla():
    datos = crear_datos_validos()
    datos["hashtags"] = ["   ", ""]
    with pytest.raises(ValidationError):
        ContenidoComercial.model_validate(datos)

def test_lista_de_palabras_clave_vacia():
    datos = crear_datos_validos()
    datos["palabras_clave"] = []
    with pytest.raises(ValidationError):
        ContenidoComercial.model_validate(datos)
