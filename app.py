import streamlit as st
import uuid
import os

from core.agentes import AgenteCognitivo
from core.orquestador import ModeratorAgent, RoundtableEngine

# --- CONFIGURACIÓN DE PÁGINA ---
st.set_page_config(page_title="Mesa Redonda Cognitiva", page_icon="🧠", layout="wide")

# --- FUNCIONES AUXILIARES DE UI ---
def mostrar_mensaje(nombre: str, mensaje: str, pensamiento: str, color: str, es_moderador: bool):
    """Renderiza una intervención en la pantalla con el estilo de la Fase 6"""
    icono = "⚖️" if es_moderador else "🗣️"
    
    # Contenedor con borde del color del agente
    st.markdown(f"""
    <div style="border-left: 5px solid {color}; padding-left: 15px; margin-bottom: 10px; background-color: #1E1E1E; padding-top: 10px; padding-right: 10px; padding-bottom: 5px; border-radius: 0px 5px 5px 0px;">
        <h4 style="color: {color}; margin-top: 0;">{icono} {nombre}</h4>
        <p style="font-size: 1.1em; line-height: 1.5;">{mensaje}</p>
    </div>
    """, unsafe_allow_html=True)
    
    # El "Modo Dios" (Transparencia Cognitiva)
    if pensamiento:
        with st.expander(f"👁️ Modo Dios: Pensamiento Interno de {nombre}"):
            st.markdown(f"*{pensamiento}*")
    st.write("---")

# --- INICIALIZACIÓN DEL ESTADO DE LA SESIÓN ---
if "orquestador" not in st.session_state:
    st.session_state.orquestador = None
if "indice_experto_actual" not in st.session_state:
    st.session_state.indice_experto_actual = 0
if "esperando_moderador" not in st.session_state:
    st.session_state.esperando_moderador = False

# --- BARRA LATERAL: CONFIGURACIÓN ---
with st.sidebar:
    st.title("⚙️ Configuración")
    
    tema_input = st.text_area("Tema a debatir:", value="El impacto de la Inteligencia Artificial General (AGI) en el sistema económico mundial a corto plazo.")
    
    if st.session_state.orquestador is None:
        if st.button("🚀 Iniciar Nueva Sesión", use_container_width=True):
            # Creación de perfiles semilla para arrancar
            perfil_mod = "Eres el moderador de la mesa. Tu tono es diplomático, objetivo y ordenado. Cortas las divagaciones."
            moderador = ModeratorAgent(nombre="Moderador Turing", perfil_base=perfil_mod, color_ui="#9B59B6") # Morado
            
            perfil_exp1 = "Disciplina: Economía. Tono: Pragmático y basado en datos. Sesgo: Cree que la AGI creará abundancia y defiende el libre mercado."
            exp1 = AgenteCognitivo(nombre="Dr. Adam Smith", perfil_base=perfil_exp1, color_ui="#2ECC71") # Verde
            
            perfil_exp2 = "Disciplina: Sociología. Tono: Cauteloso y humanista. Sesgo: Teme la desigualdad extrema y aboga por regulaciones estatales fuertes."
            exp2 = AgenteCognitivo(nombre="Dra. Marx", perfil_base=perfil_exp2, color_ui="#E74C3C") # Rojo
            
            id_sesion = f"sesion_{str(uuid.uuid4())[:8]}"
            
            # Instanciar el motor
            st.session_state.orquestador = RoundtableEngine(
                id_sesion=id_sesion,
                tema_central=tema_input,
                moderador=moderador,
                expertos_iniciales=[exp1, exp2]
            )
            
            # Forzamos el turno de apertura
            with st.spinner("El Moderador está abriendo el debate..."):
                st.session_state.orquestador.turno_apertura()
            st.rerun()
            
    else:
        st.success(f"Sesión Activa: {st.session_state.orquestador.id_sesion}")
        if st.button("💾 Guardar y Finalizar Sesión", type="primary", use_container_width=True):
            with st.spinner("Consolidando memorias vectoriales y exportando acta..."):
                ruta_acta = st.session_state.orquestador.guardar_sesion()
            st.success(f"¡Sesión guardada en {ruta_acta}!")
            st.session_state.orquestador = None
            st.rerun()

# --- ÁREA PRINCIPAL: EL DEBATE ---
st.title("🏛️ Mesa Redonda Cognitiva")

if st.session_state.orquestador is None:
    st.info("👈 Configura el tema en el menú lateral e inicia la sesión para comenzar.")
else:
    motor = st.session_state.orquestador
    
    # Renderizar todo el historial guardado
    for turno in motor.historial_completo:
        # Buscar el color del agente
        color = motor.moderador.color_ui if turno["es_moderador"] else motor.expertos_activos[turno["nombre"]].color_ui
        mostrar_mensaje(
            nombre=turno["nombre"], 
            mensaje=turno["mensaje"], 
            pensamiento=turno["pensamiento"], 
            color=color, 
            es_moderador=turno["es_moderador"]
        )

    # Controles de Turno (La interacción del usuario)
    st.write("### Controles de la Mesa")
    col1, col2 = st.columns(2)
    
    nombres_expertos = list(motor.expertos_activos.keys())
    
    with col1:
        if not st.session_state.esperando_moderador:
            experto_toca = nombres_expertos[st.session_state.indice_experto_actual]
            if st.button(f"Siguiente Turno: {experto_toca}", use_container_width=True):
                with st.spinner(f"{experto_toca} está pensando..."):
                    motor.turno_experto(experto_toca)
                
                # Avanzar el índice
                st.session_state.indice_experto_actual += 1
                if st.session_state.indice_experto_actual >= len(nombres_expertos):
                    st.session_state.indice_experto_actual = 0
                    st.session_state.esperando_moderador = True # Toda la mesa habló, le toca al moderador
                st.rerun()
        else:
            st.button("Esperando al Moderador...", disabled=True, use_container_width=True)
            
    with col2:
        if st.session_state.esperando_moderador:
            if st.button("Cierre de Ronda (Moderador)", type="primary", use_container_width=True):
                with st.spinner("El Moderador está evaluando el debate (y consultando al Backstage si es necesario)..."):
                    resultado = motor.turno_cierre_ronda()
                    if resultado["nuevos_expertos_agregados"]:
                        st.toast(f"¡Nuevos expertos llegaron a la mesa! {', '.join(resultado['nuevos_expertos_agregados'])}", icon="🚨")
                
                st.session_state.esperando_moderador = False
                st.rerun()
        else:
            st.button("Cierre de Ronda", disabled=True, use_container_width=True)