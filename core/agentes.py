import os
from openai import OpenAI
from core.memoria import MemoryManager

class AgenteCognitivo:
    def __init__(self, nombre: str, perfil_base: str, color_ui: str):
        """
        Inicializa un agente experto con sus propiedades fundamentales.
        """
        self.nombre = nombre # El nombre público del experto [cite: 43]
        self.perfil_base = perfil_base # Especialidad, sesgos y tono [cite: 44]
        self.color_ui = color_ui # Código de color hexadecimal para la UI [cite: 46]
        
        # Instancia de Memory Manager exclusiva para este agente [cite: 45]
        self.cerebro = MemoryManager(nombre_agente=nombre)
        
        self.openai_client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
        
        # Cargar la constitución (invariable) creada en la Fase 1 [cite: 50]
        ruta_constitucion = "data/Configuracion/constitucion.txt"
        if os.path.exists(ruta_constitucion):
            with open(ruta_constitucion, "r", encoding="utf-8") as f:
                self.constitucion = f.read()
        else:
            self.constitucion = "No se encontró el acta constitucional."

    def _ensamblar_mente(self, tema: str) -> str:
        """
        Reconstruye en cada turno el System Prompt combinando 4 bloques clave.
        """
        # 3. Contexto Profundo: Buscar en ChromaDB experiencias pasadas [cite: 52]
        recuerdos_profundos = self.cerebro.recuperar_recuerdos_profundos(contexto=tema)
        texto_recuerdos = "\n".join(recuerdos_profundos) if recuerdos_profundos else "Ningún recuerdo relevante previo sobre este tema."
        
        # 4. Contexto Presente: Notas mentales de la memoria de trabajo [cite: 53]
        contexto_presente = self.cerebro.notas_mentales
        
        # Conceptualmente el modelo lee esto para su estado mental [cite: 54]
        system_prompt = f"""
{self.constitucion}

[TU IDENTIDAD Y PERFIL]
{self.perfil_base}

[CONTEXTO PROFUNDO (Recuerdos de sesiones pasadas sobre el tema)]
{texto_recuerdos}

[CONTEXTO PRESENTE (Tus notas mentales actuales del debate)]
{contexto_presente}
"""
        return system_prompt

    def procesar_turno(self, mensaje_entrante: str, tema: str) -> tuple[str, str]:
        """
        El método principal que simula el pensamiento humano en tres pasos[cite: 55, 56, 57].
        Devuelve una tupla: (pensamiento_interno, declaracion_publica).
        """
        # --- PASO A: Recepción y Recuperación ---
        # El agente ensambla su "Mente" con base en el tema [cite: 58, 61]
        system_prompt = self._ensamblar_mente(tema)

        # --- PASO B: El Monólogo Interno (El Pensamiento) ---
        # Primera llamada a la API (gpt-4o-mini) para analizar silenciosamente el mensaje [cite: 62, 63, 64]
        prompt_pensamiento = f"""
Basado en tu identidad y memoria, analiza silenciosamente la siguiente declaración pública: 
'{mensaje_entrante}'

Redacta tu monólogo interno. ¿Estás de acuerdo? ¿Qué sesgos notas? ¿Qué deberías responder? (Esto no será público). [cite: 64, 65]
"""
        respuesta_monologo = self.openai_client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt_pensamiento}
            ]
        )
        pensamiento_interno = respuesta_monologo.choices[0].message.content # [cite: 66]

        # --- PASO C: La Declaración Pública (El Habla) ---
        # Segunda llamada a la API para la elocuencia final [cite: 67, 68]
        prompt_habla = f"""
Este fue tu proceso de pensamiento tras escuchar el mensaje anterior:
'{pensamiento_interno}'

Ahora, redacta tu declaración pública para la mesa redonda. Mantén tu tono profesional y dirígete a tus colegas. [cite: 69, 70]
"""
        respuesta_publica = self.openai_client.chat.completions.create(
            model="gpt-4o", # Puedes usar gpt-4o para mayor elocuencia o dejar gpt-4o-mini si quieres ahorrar costos
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt_habla}
            ]
        )
        declaracion_publica = respuesta_publica.choices[0].message.content # [cite: 71]

        # --- Actualización Post-Intervención ---
        # El agente guarda su declaración y monólogo en su búfer a corto plazo para no contradecirse [cite: 72, 73, 76]
        registro_memoria = f"Mi Monólogo: {pensamiento_interno}\nMi Declaración Pública: {declaracion_publica}"
        self.cerebro.agregar_al_bufer(registro_memoria)

        return pensamiento_interno, declaracion_publica