import os
import json
import uuid
from datetime import datetime
from openai import OpenAI

from core.agentes import AgenteCognitivo
from core.backstage import DirectorDeCasting, HERRAMIENTA_SOLICITAR_EXPERTOS

class ModeratorAgent(AgenteCognitivo):
    def __init__(self, nombre: str, perfil_base: str, color_ui: str):
        # Heredamos todo de AgenteCognitivo
        super().__init__(nombre, perfil_base, color_ui)
        self.director_casting = DirectorDeCasting()

    def _ensamblar_mente(self, tema: str) -> str:
        """Sobrescribimos la mente para darle el rol de Moderador."""
        recuerdos_profundos = self.cerebro.recuperar_recuerdos_profundos(contexto=tema)
        texto_recuerdos = "\n".join(recuerdos_profundos) if recuerdos_profundos else "Sin recuerdos previos."
        contexto_presente = self.cerebro.notas_mentales
        
        system_prompt = f"""
{self.constitucion}

[TU ROL: EL MODERADOR]
{self.perfil_base}
Tu objetivo NO es opinar profundamente, sino guiar el debate, buscar consensos, señalar contradicciones y mantener el orden. 
Si notas que falta una perspectiva técnica vital en la mesa para avanzar en el debate, TIENES PERMISO para invocar la herramienta 'solicitar_expertos'.

[CONTEXTO PROFUNDO]
{texto_recuerdos}

[CONTEXTO PRESENTE]
{contexto_presente}
"""
        return system_prompt

    def evaluar_debate(self, tema: str, historial_publico: str) -> tuple[str, str, list]:
        """
        El turno especial del Moderador. Evalúa, decide si llama al Backstage, y luego habla.
        Devuelve: (pensamiento_interno, declaracion_publica, nuevos_expertos_instanciados)
        """
        system_prompt = self._ensamblar_mente(tema)
        nuevos_expertos = []

        # --- PASO A: Monólogo Interno y Decisión de Herramientas ---
        prompt_evaluacion = f"""
Revisa el historial reciente del debate:
{historial_publico}

Redacta tu monólogo interno analizando el estado del debate. 
¿Se necesita una nueva pregunta? ¿Se llegó a una conclusión? ¿Falta algún perfil experto clave?
"""
        # Llamada con acceso a la herramienta del Backstage
        respuesta_monologo = self.openai_client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt_evaluacion}
            ],
            tools=[HERRAMIENTA_SOLICITAR_EXPERTOS],
            tool_choice="auto"
        )
        
        mensaje_respuesta = respuesta_monologo.choices[0].message
        pensamiento_interno = mensaje_respuesta.content or "Evaluando el flujo del debate silenciosamente..."

        # --- PASO B: Ejecución del Backstage (Si el modelo decidió usar la herramienta) ---
        if mensaje_respuesta.tool_calls:
            for tool_call in mensaje_respuesta.tool_calls:
                if tool_call.function.name == "solicitar_expertos":
                    argumentos = json.loads(tool_call.function.arguments)
                    area_req = argumentos.get("area")
                    contexto_req = argumentos.get("contexto_debate")
                    
                    # Llamamos al Director de Casting
                    nuevos_expertos = self.director_casting.solicitar_expertos(area_req, contexto_req)
                    pensamiento_interno += f"\n[ACCIÓN DEL SISTEMA]: He invocado al Backstage para traer expertos en {area_req}."

        # --- PASO C: Declaración Pública ---
        prompt_habla = f"""
Este fue tu monólogo/evaluación interna:
'{pensamiento_interno}'

Ahora, formula tu declaración pública. Si invocaste nuevos expertos, dales la bienvenida y hazles una pregunta. Si no, simplemente guía el debate al siguiente punto o haz un resumen.
"""
        respuesta_publica = self.openai_client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt_habla}
            ]
        )
        declaracion_publica = respuesta_publica.choices[0].message.content

        # Actualizar memoria del moderador
        self.cerebro.agregar_al_bufer(f"Mi Evaluación: {pensamiento_interno}\nMi Declaración Pública: {declaracion_publica}")

        return pensamiento_interno, declaracion_publica, nuevos_expertos


class RoundtableEngine:
    def __init__(self, id_sesion: str, tema_central: str, moderador: ModeratorAgent, expertos_iniciales: list[AgenteCognitivo]):
        """
        La 'habitación' de la mesa redonda.
        """
        self.id_sesion = id_sesion
        self.tema_central = tema_central
        self.moderador = moderador
        # Diccionario para fácil acceso por nombre
        self.expertos_activos = {exp.nombre: exp for exp in expertos_iniciales} 
        self.acta_publica = []  # Transcripción limpia (String plano)
        self.historial_completo = [] # Incluye monólogos internos (Útil para la UI)

    def agregar_al_acta(self, nombre: str, mensaje: str, pensamiento: str = "", es_moderador: bool = False):
        """Registra una intervención en el estado del debate."""
        entrada_publica = f"**{nombre}**: {mensaje}"
        self.acta_publica.append(entrada_publica)
        
        self.historial_completo.append({
            "nombre": nombre,
            "mensaje": mensaje,
            "pensamiento": pensamiento,
            "es_moderador": es_moderador
        })
        
        # También inyectamos esto en el búfer a corto plazo de TODOS los agentes sentados
        self.moderador.cerebro.agregar_al_bufer(entrada_publica)
        for exp in self.expertos_activos.values():
            if exp.nombre != nombre: # No duplicar para el que acaba de hablar
                exp.cerebro.agregar_al_bufer(entrada_publica)

    def turno_apertura(self) -> dict:
        """El Moderador abre el debate."""
        pensamiento, declaracion, _ = self.moderador.evaluar_debate(self.tema_central, "El debate está por comenzar.")
        self.agregar_al_acta(self.moderador.nombre, declaracion, pensamiento, es_moderador=True)
        return self.historial_completo[-1]

    def turno_experto(self, nombre_experto: str) -> dict:
        """Un experto específico procesa el estado actual y habla."""
        experto = self.expertos_activos[nombre_experto]
        contexto_actual = "\n".join(self.acta_publica[-5:]) # Le pasamos los últimos 5 mensajes públicos
        
        pensamiento, declaracion = experto.procesar_turno(contexto_actual, self.tema_central)
        self.agregar_al_acta(experto.nombre, declaracion, pensamiento)
        return self.historial_completo[-1]

    def turno_cierre_ronda(self) -> dict:
        """El Moderador evalúa la ronda que acaba de terminar y puede traer nuevos expertos."""
        contexto_actual = "\n".join(self.acta_publica[-5:])
        pensamiento, declaracion, nuevos_expertos = self.moderador.evaluar_debate(self.tema_central, contexto_actual)
        
        # Si el Backstage trajo gente, los sentamos a la mesa
        for nuevo_exp in nuevos_expertos:
            self.expertos_activos[nuevo_exp.nombre] = nuevo_exp
            
        self.agregar_al_acta(self.moderador.nombre, declaracion, pensamiento, es_moderador=True)
        
        return {
            "intervencion": self.historial_completo[-1],
            "nuevos_expertos_agregados": [exp.nombre for exp in nuevos_expertos]
        }

    def guardar_sesion(self):
        """
        Guardado en Frío: Consolida memorias vectoriales y exporta el Acta Pública a Markdown.
        """
        print(f"\n[ORQUESTADOR] Guardando sesión {self.id_sesion} en frío...")
        
        # 1. Consolidación Vectorial de todos (El "Sueño")
        self.moderador.cerebro.consolidar_y_guardar(self.id_sesion, self.tema_central)
        for experto in self.expertos_activos.values():
            experto.cerebro.consolidar_y_guardar(self.id_sesion, self.tema_central)
            
        # 2. Exportación a Markdown local (Reemplazo del guardado en Drive)
        ruta_actas = "data/Actas_Sesiones"
        os.makedirs(ruta_actas, exist_ok=True)
        fecha = datetime.now().strftime("%Y-%m-%d_%H-%M")
        nombre_archivo = f"{ruta_actas}/Acta_{self.id_sesion}_{fecha}.md"
        
        contenido_md = f"# Acta Pública de Sesión: {self.id_sesion}\n"
        contenido_md += f"**Tema Central:** {self.tema_central}\n"
        contenido_md += f"**Fecha:** {fecha}\n\n## Transcripción\n\n"
        contenido_md += "\n\n".join(self.acta_publica)
        
        with open(nombre_archivo, "w", encoding="utf-8") as f:
            f.write(contenido_md)
            
        print(f"[ORQUESTADOR] Sesión guardada exitosamente en {nombre_archivo}")
        return nombre_archivo