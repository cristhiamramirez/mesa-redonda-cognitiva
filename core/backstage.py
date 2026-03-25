import os
import json
from pydantic import BaseModel
from openai import OpenAI
from core.agentes import AgenteCognitivo

# 1. Definición del Esquema (Pydantic) para obligar a OpenAI a darnos un JSON perfecto
class PerfilExperto(BaseModel):
    nombre_completo: str # (ej. "Dra. Elena Rostova")
    disciplina_principal: str # (ej. "Bioética Clínica")
    background_academico: str # Breve historia de dónde estudió y en qué ha trabajado
    tono_y_estilo: str # (ej. "Pragmática, usa analogías médicas")
    sesgos_y_creencias_base: str # (ej. "Prioriza el alivio del sufrimiento inmediato")
    fobias_teoricas: str # Argumentos que le molestan o que suele atacar de inmediato

class DirectorDeCasting:
    def __init__(self):
        self.openai_client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
        self.ruta_perfiles = "data/Perfiles_Expertos"

    def generar_par_expertos(self, area: str, contexto_debate: str) -> tuple[PerfilExperto, PerfilExperto]:
        """
        Ejecuta el proceso de 'Clonación con Mutación' usando la API de OpenAI.
        """
        # --- 1. Generación del Experto A ---
        prompt_a = f"""
        El debate actual es sobre: '{contexto_debate}'.
        Necesitamos un experto en el área de '{area}'.
        Crea un perfil de experto detallado y realista.
        """
        response_a = self.openai_client.beta.chat.completions.parse(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": "Eres un director de casting experto en crear perfiles académicos."},
                {"role": "user", "content": prompt_a}
            ],
            response_format=PerfilExperto,
        )
        experto_a = response_a.choices[0].message.parsed

        # --- 2. Mutación para el Experto B ---
        prompt_b = f"""
        Aquí tienes el perfil de un experto (Experto A):
        {experto_a.model_dump_json(indent=2)}
        
        Crea un Experto B que sea su colega en la misma disciplina y con el mismo nivel de rigor. Sin embargo, altera sutilmente la ponderación de sus sesgos_y_creencias_base y su tono_y_estilo para que represente una escuela de pensamiento complementaria o ligeramente divergente frente al mismo problema.
        Devuelve el nuevo perfil.
        """
        response_b = self.openai_client.beta.chat.completions.parse(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": "Eres un director de casting experto en crear perfiles académicos con matices sutiles."},
                {"role": "user", "content": prompt_b}
            ],
            response_format=PerfilExperto,
        )
        experto_b = response_b.choices[0].message.parsed

        return experto_a, experto_b

    def instanciar_y_guardar(self, perfil: PerfilExperto, color_hex: str) -> AgenteCognitivo:
        """
        Guarda el JSON del perfil en el disco y crea el objeto AgenteCognitivo.
        """
        # 1. Creación de Archivos (Persistencia en local)
        nombre_archivo = f"{perfil.nombre_completo.replace(' ', '_')}.json"
        ruta_archivo = os.path.join(self.ruta_perfiles, nombre_archivo)
        
        with open(ruta_archivo, "w", encoding="utf-8") as f:
            f.write(perfil.model_dump_json(indent=4))
            
        # 2. Ensamblar el perfil base como string para inyectarlo en la Identidad del Agente
        perfil_base_str = f"""
Disciplina: {perfil.disciplina_principal}
Background Académico: {perfil.background_academico}
Tono y Estilo: {perfil.tono_y_estilo}
Sesgos y Creencias: {perfil.sesgos_y_creencias_base}
Fobias Teóricas: {perfil.fobias_teoricas}
"""
        # 3. Inicialización de Memoria e Instanciación
        # Al crear el AgenteCognitivo, su constructor (__init__) llama a MemoryManager automáticamente
        nuevo_agente = AgenteCognitivo(
            nombre=perfil.nombre_completo,
            perfil_base=perfil_base_str.strip(),
            color_ui=color_hex
        )
        
        return nuevo_agente

    def solicitar_expertos(self, area: str, contexto_debate: str) -> list[AgenteCognitivo]:
        """
        La función principal que ejecutará el Moderador mediante Function Calling.
        """
        print(f"\n[BACKSTAGE] El Moderador ha solicitado expertos en: {area}...")
        
        # 1. Generar los perfiles
        perfil_a, perfil_b = self.generar_par_expertos(area, contexto_debate)
        
        # 2. Instanciar y crear objetos de Agente
        # Usamos colores distintivos para los nuevos invitados
        agente_a = self.instanciar_y_guardar(perfil_a, "#2E86C1") # Azul
        agente_b = self.instanciar_y_guardar(perfil_b, "#D35400") # Naranja
        
        print(f"[BACKSTAGE] Expertos creados exitosamente: {agente_a.nombre} y {agente_b.nombre}.")
        
        return [agente_a, agente_b]

# Herramienta JSON estructurada para entregarle al Moderador en el Orquestador
HERRAMIENTA_SOLICITAR_EXPERTOS = {
    "type": "function",
    "function": {
        "name": "solicitar_expertos",
        "description": "Llama al Backstage para generar e invitar nuevos expertos a la mesa redonda. Úsala solo si detectas un punto ciego disciplinario grave.",
        "parameters": {
            "type": "object",
            "properties": {
                "area": {
                    "type": "string",
                    "description": "El área requerida (ej. 'Derecho de Propiedad Intelectual', 'Bioética Clínica')"
                },
                "contexto_debate": {
                    "type": "string",
                    "description": "Un breve resumen de por qué se necesitan estos expertos y qué se está debatiendo."
                }
            },
            "required": ["area", "contexto_debate"]
        }
    }
}