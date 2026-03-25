import os
import uuid
from datetime import datetime
import chromadb
from chromadb.utils import embedding_functions
from openai import OpenAI

class MemoryManager:
    def __init__(self, nombre_agente: str, ruta_base: str = "data/Memorias_Vectoriales"):
        """
        Conecta con la base de datos del agente específico[cite: 34].
        Adaptado para usar almacenamiento local de Docker en lugar de Drive[cite: 4].
        """
        self.nombre_agente = nombre_agente
        # Reemplazamos espacios por guiones bajos para el nombre de la carpeta
        self.db_path = os.path.join(ruta_base, nombre_agente.replace(" ", "_"))
        os.makedirs(self.db_path, exist_ok=True)
        
        # Cliente persistente de ChromaDB
        self.chroma_client = chromadb.PersistentClient(path=self.db_path)
        
        # Usaremos el modelo text-embedding-3-small de OpenAI [cite: 14]
        self.openai_ef = embedding_functions.OpenAIEmbeddingFunction(
            api_key=os.environ.get("OPENAI_API_KEY"),
            model_name="text-embedding-3-small"
        )
        
        # Colección principal
        self.collection = self.chroma_client.get_or_create_collection(
            name="memoria_profunda",
            embedding_function=self.openai_ef
        )
        
        self.openai_client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
        
        # ==========================================
        # Memoria de Trabajo (Corto Plazo / RAM) [cite: 16]
        # ==========================================
        # Lista simple que guarda los últimos N intercambios [cite: 20]
        self.bufer_inmediato = [] 
        self.notas_mentales = "Sin notas mentales aún. La sesión acaba de iniciar."
        
    def agregar_al_bufer(self, mensaje: str):
        """Mete la última intervención en la memoria a corto plazo[cite: 35]."""
        self.bufer_inmediato.append(mensaje)
        
    def actualizar_notas_mentales(self, max_bufer: int = 3):
        """
        Comprime el búfer en el resumen continuo[cite: 36].
        Si la mesa redonda lleva muchos turnos, usa una llamada rápida a la API (con un modelo barato como gpt-4o-mini) para actualizar un párrafo de "notas mentales"[cite: 22, 23].
        """
        if len(self.bufer_inmediato) < max_bufer:
            return # Esperamos a tener suficientes mensajes para resumir
            
        prompt = f"""
        Tus notas mentales actuales sobre el estado del debate son: {self.notas_mentales}
        
        A continuación, los intercambios más recientes:
        {chr(10).join(self.bufer_inmediato)}
        
        Actualiza tus notas mentales en un solo párrafo conciso integrando lo nuevo. 
        Mantén el contexto de qué posturas están tomando los expertos.
        """
        
        response = self.openai_client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}]
        )
        
        self.notas_mentales = response.choices[0].message.content
        # Limpiamos el búfer después de comprimirlo
        self.bufer_inmediato = [] 
        
    def recuperar_recuerdos_profundos(self, contexto: str, n_resultados: int = 3) -> list:
        """
        Busca en ChromaDB usando vectores[cite: 37].
        Cuando el agente necesite recordar, convertirá el tema actual en un vector y ChromaDB le devolverá los 3 o 4 textos_recuerdos más similares matemáticamente[cite: 15].
        """
        if self.collection.count() == 0:
            return []
            
        resultados = self.collection.query(
            query_texts=[contexto],
            n_results=n_resultados
        )
        
        return resultados['documents'][0] if resultados['documents'] else []
        
    def consolidar_y_guardar(self, id_sesion: str, tema: str):
        """
        El proceso de "sueño" (de RAM al almacenamiento persistente local)[cite: 38].
        Tomará las 'Notas Mentales' finales y llamará a OpenAI para extraer viñetas atómicas, 
        las convertirá en embeddings y las inyectará en ChromaDB[cite: 28, 29, 30, 31].
        """
        if not self.notas_mentales or self.notas_mentales.startswith("Sin notas mentales"):
            return
            
        prompt = f"""
        Basado en las siguientes notas mentales de una sesión de debate sobre el tema '{tema}':
        {self.notas_mentales}
        
        Extrae 3 o 4 aprendizajes, conclusiones o posturas definitivas en forma de viñetas atómicas (cada una no mayor a 2 oraciones).
        """
        
        response = self.openai_client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}]
        )
        
        # Procesamiento de la salida para tener una lista de strings
        lineas = response.choices[0].message.content.split('\n')
        vinetas = [linea.strip('-* ') for linea in lineas if linea.strip()]
        
        if not vinetas:
            return

        # Generación de la estructura de metadatos (crucial para filtrar mejor) [cite: 5, 9]
        ids = [str(uuid.uuid4()) for _ in vinetas] # Un identificador único [cite: 7]
        metadatos = [
            {
                "tema": tema, # [cite: 10]
                "id_sesion": id_sesion, # [cite: 11]
                "tipo_recuerdo": "reflexion_interna", # [cite: 11, 12]
                "fecha": datetime.now().isoformat() # [cite: 13]
            } for _ in vinetas
        ]
        
        self.collection.add(
            documents=vinetas, # La idea, conclusión o argumento (texto_recuerdo) [cite: 8]
            metadatas=metadatos,
            ids=ids
        )
        
    def descartar_sesion_actual(self):
        """Borra el búfer y las notas mentales sin tocar Drive/Disco[cite: 39]."""
        self.bufer_inmediato = []
        self.notas_mentales = "Sin notas mentales aún. La sesión acaba de iniciar."
