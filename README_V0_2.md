# Setup Manager V0.2: Dependencias por proyecto

El motor sigue siendo independiente de VCB List Report. Cada automatización aporta su manifiesto, `requirements.txt` y carpeta raíz.

## Límites intencionales
- `--dependencies` genera un plan sin cambios.
- `--dependencies --apply` crea `.venv` y ejecuta pip **solamente** dentro de ese entorno.
- V0.2 admite únicamente requisitos con versiones exactas `package==version` (sin URLs, índices personalizados, `-r`, extras ni marcadores de plataforma). El formato se ampliará tras pruebas de seguridad e integración.
- No modifica entornos existentes ni repara instalaciones incompletas automáticamente.
- Si falla una instalación, conserva el entorno y coloca `.setup_incomplete`; nunca borra carpetas para intentar reparar.
- El manifiesto y las dependencias deben ser proporcionados por un desarrollador de confianza. No ejecutar manifiestos de fuentes desconocidas.

## Prueba segura sin instalación
Desde la raíz del repositorio:

`py -3.11 -m unittest discover -s tests -v`

Para probar con un proyecto temporal que contenga `project_manifest.json` y `requirements.txt`:

`py -3.11 -m setup_manager --manifest "C:\ruta\proyecto\project_manifest.json" --project-root "C:\ruta\proyecto" --dependencies`

**Solo después de revisar el plan**:

`py -3.11 -m setup_manager --manifest "C:\ruta\proyecto\project_manifest.json" --project-root "C:\ruta\proyecto" --dependencies --apply`

No ejecutes `--apply` sobre VCB List Report todavía. Para una prueba aislada, crea una carpeta temporal con un manifiesto propio y un `requirements.txt` vacío; no se descargarán paquetes.

## Próximo paso
Integración de la configuración con Email Service mediante su API pública. El futuro lanzador evitará que el usuario final necesite escribir estos comandos.
