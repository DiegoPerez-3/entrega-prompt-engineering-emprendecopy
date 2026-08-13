# EmprendeCopy

Textos que ayudan a vender. EmprendeCopy es una aplicación web para generar contenido comercial en español (títulos, descripciones, publicaciones, llamadas a la acción, palabras clave y hashtags) dirigido a emprendedores que venden productos o servicios por internet.

## Funcionalidades
- Generación de contenido con un solo clic.
- Soporte para productos y servicios.
- Adaptación a diferentes plataformas y tonos de comunicación.

## Tecnologías
- Python 3.10+
- Streamlit
- Groq (openai/gpt-oss-20b)
- Pydantic
- python-dotenv

## Requisitos
Ver `requirements.txt`.

## Ejecución local
1. Crear un entorno virtual: `python -m venv .venv`
2. Activar el entorno virtual: `.venv\Scripts\Activate.ps1`
3. Instalar dependencias: `pip install -r requirements.txt`
4. Copiar `.env.example` a `.env` y colocar una API Key válida en `GROQ_API_KEY`
5. Ejecutar la aplicación: `streamlit run app.py`

## Autor
Diego Javier Pérez
