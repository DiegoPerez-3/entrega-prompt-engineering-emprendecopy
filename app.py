"""
Interfaz de Streamlit de EmprendeCopy.
Responsable exclusivamente de la UI: pedir datos al usuario, validarlos de manera
básica e invocar a generar_contenido() del motor de IA.
"""

import os
import streamlit as st
from pydantic import ValidationError
from groq import Groq

# Importar el motor de IA
from generar import generar_contenido

st.set_page_config(
    page_title="EmprendeCopy",
    page_icon="✍️",
    layout="centered",
)

# Inicializar cliente de Groq con soporte para Streamlit Secrets (deploy) o .env (local)
cliente_groq = None
api_key = None

try:
    if "GROQ_API_KEY" in st.secrets:
        api_key = st.secrets["GROQ_API_KEY"]
except Exception:
    pass

if not api_key:
    api_key = os.environ.get("GROQ_API_KEY")

if api_key:
    cliente_groq = Groq(api_key=api_key)

st.title("EmprendeCopy")
st.subheader("Textos que ayudan a vender.")
st.write("Generá contenido comercial para tu producto o servicio a partir de unos pocos datos.")

with st.expander("¿Cómo funciona?"):
    st.markdown("""
    1. Indicá si ofrecés un producto o un servicio.
    2. Completá su nombre, características y beneficios.
    3. Definí el público al que querés dirigirte.
    4. Elegí la plataforma y el tono de comunicación.
    5. Presioná **Generar contenido**.
    6. EmprendeCopy generará en una sola solicitud un título,
       descripción, publicación para redes sociales, llamada a la
       acción, palabras clave y hashtags.

    Revisá siempre el contenido antes de publicarlo.
    La aplicación genera propuestas a partir de los datos ingresados
    y no reemplaza una revisión humana.
    """)

with st.form("form_emprendecopy"):
    tipo = st.radio("¿Qué ofreces?", ["Producto", "Servicio"])
    nombre = st.text_input("Nombre (obligatorio)")
    caracteristicas = st.text_area("Características (obligatorio)")
    beneficios = st.text_area("Beneficios (obligatorio)")
    publico = st.text_input("Público objetivo (obligatorio)")
    
    plataforma = st.selectbox("Plataforma", [
        "Instagram",
        "Facebook",
        "Mercado Libre",
        "Tienda online",
        "WhatsApp",
        "Publicación general"
    ])
    
    tono = st.selectbox("Tono de comunicación", [
        "Profesional",
        "Cercano",
        "Persuasivo",
        "Creativo",
        "Informal"
    ])
    
    enviar = st.form_submit_button("Generar contenido", type="primary")

if enviar:
    # Validación básica del formulario antes de consultar al LLM
    if not nombre.strip() or not caracteristicas.strip() or not beneficios.strip() or not publico.strip():
        st.warning("Completá los campos obligatorios antes de generar el contenido.")
    else:
        with st.spinner("Generando contenido..."):
            try:
                # Invocar al motor
                resultado, uso = generar_contenido(
                    tipo=tipo,
                    nombre=nombre,
                    caracteristicas=caracteristicas,
                    beneficios=beneficios,
                    publico=publico,
                    plataforma=plataforma,
                    tono=tono,
                    cliente=cliente_groq
                )
                
                st.success("¡Contenido generado exitosamente!")
                
                st.subheader("Resultado generado")
                
                st.markdown("### Título comercial")
                st.write(resultado.titulo_comercial)
                
                st.markdown("### Descripción")
                st.write(resultado.descripcion)
                
                st.markdown("### Publicación para redes sociales")
                st.write(resultado.publicacion_redes)
                
                st.markdown("### Llamada a la acción")
                st.write(resultado.llamada_accion)
                
                st.markdown("### Palabras clave y hashtags")
                st.markdown("**Palabras clave:**")
                st.write(", ".join(resultado.palabras_clave))
                
                st.markdown("**Hashtags:**")
                st.write(" ".join(resultado.hashtags))
                
                with st.expander("Información de la consulta"):
                    st.write(f"Tokens de entrada: {uso.prompt_tokens}")
                    st.write(f"Tokens de salida: {uso.completion_tokens}")
                    st.write(f"Tokens totales: {uso.total_tokens}")

            except ValidationError:
                st.error("La respuesta generada no pudo validarse correctamente. Intentá nuevamente.")
            except Exception as e:
                # El mensaje real del error queda para el entorno de desarrollo, el usuario ve un mensaje amigable
                print(f"Error técnico durante la llamada a API: {e}")
                st.error("No fue posible generar el contenido en este momento. Intentá nuevamente.")
