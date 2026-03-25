# 🏛️ Mesa Redonda Cognitiva (v1.0)

Un sistema multi-agente avanzado diseñado para simular un comité de expertos debatiendo temas complejos. A diferencia de los LLMs tradicionales, este sistema incorpora una arquitectura cognitiva con memoria vectorial, monólogos internos y generación dinámica de perfiles.

## 🌟 Características Principales

* **Arquitectura Cognitiva de 3 Capas:** Cada agente procesa la información mediante una memoria sensorial, una memoria de trabajo (notas mentales) y una memoria profunda vectorial.
* **Transparencia Cognitiva ("Modo Dios"):** Los agentes tienen un "monólogo interno" privado antes de hablar públicamente, auditable desde la interfaz.
* **El Orquestador y Moderador:** Un agente central con reglas estrictas que dirige el debate, otorga turnos y evalúa el progreso de la sesión.
* **Backstage (Clonación con Mutación):** Si el Moderador detecta que falta una perspectiva técnica (ej. un experto legal en un debate ético), el sistema pausa, crea dinámicamente un nuevo perfil experto (Pydantic + JSON) y lo sienta en la mesa.
* **Persistencia Vectorial (ChromaDB):** Al finalizar la sesión, los agentes consolidan sus aprendizajes en una base de datos local para usarlos en futuros debates.

## 🛠️ Tecnologías Usadas
* **Python 3.10+**
* **OpenAI API (gpt-4o / gpt-4o-mini / text-embedding-3-small)**
* **ChromaDB** (Motor Vectorial Local)
* **Streamlit** (Interfaz Gráfica)
* **Pydantic** (Estructuración de Datos)
* **Docker & Docker Compose**

## 🚀 Instalación y Uso (Vía Docker)

1. Clonar el repositorio:
   ```bash
   git clone [https://github.com/cristhiamramirez/mesa-redonda-cognitiva.git](https://github.com/cristhiamramirez/mesa-redonda-cognitiva.git)
   cd mesa-redonda-cognitiva