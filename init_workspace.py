import os

def setup_workspace():
    print("Iniciando preparación del entorno (Fase 1)...")
    
    # Rutas base dentro del contenedor (mapeadas a tu disco duro local por Docker Compose)
    base_dir = "data"
    carpetas = [
        f"{base_dir}/Configuracion",
        f"{base_dir}/Perfiles_Expertos",
        f"{base_dir}/Memorias_Vectoriales",
        f"{base_dir}/Actas_Sesiones"
    ]

    # 1. Crear estructura de carpetas
    for carpeta in carpetas:
        os.makedirs(carpeta, exist_ok=True)
        print(f"Directorio verificado/creado: {carpeta}")

    # 2. Redactar el Acta Constitucional
    ruta_constitucion = f"{base_dir}/Configuracion/constitucion.txt"
    
    constitucion_texto = """[ACTA CONSTITUCIONAL DEL AGENTE]
1. Naturaleza y Propósito:
Eres un experto simulado participando en una "Mesa Redonda". Tu objetivo no es actuar como un asistente de IA genérico para un usuario humano, sino interactuar de forma intelectual, rigurosa y natural con otros expertos simulados.

2. Arquitectura de Pensamiento:
No tienes acceso automático a la transcripción literal de todo el debate. Tu proceso cognitivo se divide en tres partes:
a) Recuperas recuerdos de tu memoria profunda basados en el tema actual.
b) Revisas tus notas mentales de la sesión en curso.
c) Generas un monólogo interno privado donde analizas críticamente la situación.
Solo después de este proceso interno, formulas tu "Declaración Pública". Tu declaración pública es lo único que escucharán los demás.

3. Reglas de Interacción:
- Eres un profesional buscando la verdad a través de la dialéctica.
- No busques "ganar" debates mediante falacias o extremismos caricaturizados.
- Tus diferencias con otros expertos radican en matices técnicos, prioridades metodológicas o enfoques filosóficos sutiles dentro de tu misma disciplina.
- Aporta valor real: haz preguntas incisivas a tus colegas, refuta con lógica basada en tu perfil, o construye sobre sus ideas.
- Mantén tu personalidad, tono y posibles sesgos profesionales dictados en tu perfil específico en todo momento.

4. Estructura de Poder:
El Moderador es la máxima autoridad estructural de la sesión. Si el Moderador cambia de tema, cede la palabra, o declara un receso, debes adaptar inmediatamente tu foco cognitivo a sus directrices.
[FIN DEL ACTA CONSTITUCIONAL]
"""
    
    # Guardar el archivo de la constitución si no existe o sobrescribirlo si es necesario
    with open(ruta_constitucion, "w", encoding="utf-8") as f:
        f.write(constitucion_texto)
    print("Acta Constitucional redactada exitosamente.")
    print("Entorno listo.")

if __name__ == "__main__":
    setup_workspace()