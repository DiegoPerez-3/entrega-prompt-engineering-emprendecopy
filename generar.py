"""
Motor de IA de EmprendeCopy.
Responsable de conectarse a Groq, crear prompts, solicitar Structured Outputs
e imponer validación mediante Pydantic.
"""

import os
import json
from typing import List
from dotenv import load_dotenv
from pydantic import BaseModel, Field, field_validator
from groq import Groq

# Cargar variables de entorno local
load_dotenv()

# Inicializamos una variable para el cliente por defecto
# Nota: La key puede llegar nula si se está inicializando desde Streamlit y aún no leyó Secrets,
# esto se manejará inyectando el cliente desde app.py o leyendo os.environ directamente.
cliente_por_defecto = None
if os.environ.get("GROQ_API_KEY"):
    cliente_por_defecto = Groq(api_key=os.environ.get("GROQ_API_KEY"))

class ContenidoComercial(BaseModel):
    titulo_comercial: str = Field(min_length=3)
    descripcion: str = Field(min_length=20)
    publicacion_redes: str = Field(min_length=20)
    llamada_accion: str = Field(min_length=3)
    palabras_clave: List[str]
    hashtags: List[str]

    @field_validator("palabras_clave")
    @classmethod
    def validar_palabras_clave(cls, value):
        if not value:
            raise ValueError("Debe incluir al menos una palabra clave")
        return value

    @field_validator("hashtags")
    @classmethod
    def validar_hashtags(cls, value):
        if not value:
            raise ValueError("Debe incluir al menos un hashtag")

        normalizados = []
        for hashtag in value:
            hashtag = hashtag.strip()
            if not hashtag:
                continue
            if not hashtag.startswith("#"):
                hashtag = "#" + hashtag
            normalizados.append(hashtag)

        if not normalizados:
            raise ValueError("Debe incluir al menos un hashtag")

        return normalizados

ESQUEMA = {
    "type": "object",
    "properties": {
        "titulo_comercial": {
            "type": "string",
            "description": "Titulo comercial claro y atractivo."
        },
        "descripcion": {
            "type": "string",
            "description": "Descripcion comercial del producto o servicio."
        },
        "publicacion_redes": {
            "type": "string",
            "description": "Texto adaptado a la plataforma seleccionada."
        },
        "llamada_accion": {
            "type": "string",
            "description": "Llamada a la accion breve."
        },
        "palabras_clave": {
            "type": "array",
            "items": {"type": "string"}
        },
        "hashtags": {
            "type": "array",
            "items": {"type": "string"}
        }
    },
    "required": [
        "titulo_comercial",
        "descripcion",
        "publicacion_redes",
        "llamada_accion",
        "palabras_clave",
        "hashtags"
    ],
    "additionalProperties": False
}

def generar_contenido(
    tipo: str,
    nombre: str,
    caracteristicas: str,
    beneficios: str,
    publico: str,
    plataforma: str,
    tono: str,
    cliente=None
):
    """
    Toma los datos del formulario de UI y realiza una sola petición a Groq,
    devolviendo un objeto de tipo ContenidoComercial y el usage de tokens.
    """
    client = cliente or cliente_por_defecto
    
    if not client:
        raise ValueError("No se ha proporcionado un cliente Groq y no hay API Key en el entorno.")
    
    modelo = os.environ.get("MODELO_ESTRUCTURADO", "openai/gpt-oss-20b")
    
    system_prompt = (
        "Sos especialista en copywriting y comunicación comercial para\n"
        "emprendedores que venden productos y servicios por internet.\n\n"
        "Tu tarea es generar contenido comercial en español utilizando\n"
        "exclusivamente la información proporcionada por el usuario.\n\n"
        "Adaptá el contenido al tipo de oferta, público objetivo,\n"
        "plataforma seleccionada y tono de comunicación.\n\n"
        "No inventes características, beneficios, precios, descuentos,\n"
        "promociones, garantías, disponibilidad ni información que el\n"
        "usuario no haya proporcionado.\n\n"
        "El contenido debe ser claro, útil y adecuado para un pequeño\n"
        "emprendimiento.\n\n"
        "Evitá afirmaciones engañosas, promesas absolutas o exageraciones\n"
        "que no estén respaldadas por los datos proporcionados."
    )
    
    user_prompt = (
        f"Generá contenido comercial utilizando estos datos:\n\n"
        f"Tipo: {tipo}\n"
        f"Nombre: {nombre}\n\n"
        f"Características:\n{caracteristicas}\n\n"
        f"Beneficios:\n{beneficios}\n\n"
        f"Público objetivo:\n{publico}\n\n"
        f"Plataforma:\n{plataforma}\n\n"
        f"Tono:\n{tono}\n"
    )

    respuesta = client.chat.completions.create(
        model=modelo,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        temperature=0.5,
        response_format={
            "type": "json_schema",
            "json_schema": {
                "name": "contenido_comercial",
                "strict": True,
                "schema": ESQUEMA,
            },
        }
    )
    
    contenido_json = respuesta.choices[0].message.content
    datos = json.loads(contenido_json)
    
    resultado_validado = ContenidoComercial.model_validate(datos)
    uso_tokens = respuesta.usage
    
    return resultado_validado, uso_tokens
