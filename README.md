# Finance Setup Manager V0.1

**Estado:** primer entregable de diagnóstico, sin instalación ni cambios. Independiente de Email Service y de VCB List Report.

## Objetivo

Leer el manifiesto de una automatización, validar su estructura y mostrar qué requisitos están presentes o pendientes **sin modificar archivos**. Cada proyecto tendrá su propio manifiesto y lanzador; el motor será reutilizable.

## Requisitos

- Python 3.11 (la versión objetivo se define por proyecto).
- No requiere paquetes externos para V0.1.

## Ejecución

Desde la raíz de este repositorio:

`py -3.11 -m unittest discover -s tests -v`

Para probar el manifiesto de ejemplo (sin instalar nada):

`py -3.11 -m setup_manager --manifest examples/project_manifest.example.json`

Para usarlo con la carpeta real de una automatización:

`py -3.11 -m setup_manager --manifest "C:\ruta\proyecto\project_manifest.json" --project-root "C:\ruta\proyecto"`

Salida estructurada para futuras interfaces:

`py -3.11 -m setup_manager --manifest examples/project_manifest.example.json --json`

## Qué verifica

- `project_id`, nombre, versión de Python y módulos declarados.
- Versión del intérprete que ejecuta el diagnóstico.
- Existencia de `.venv` y de `pyvenv.cfg` (sin validar aún paquetes).
- Existencia de `requirements.txt` (sin instalar paquetes).
- Presencia básica de archivos de perfil de Email Service en `%LOCALAPPDATA%` (sin abrirlos ni validar su contenido).
- Oracle Connector y File Manager aparecen como `NOT_CHECKED` hasta tener sus adaptadores.

Los estados `PRESENT` y `NOT_CHECKED` **no significan READY**. V0.1 no certifica una instalación funcional.

## Límites y seguridad

- No crea, elimina, copia ni modifica archivos.
- No instala dependencias, solicita contraseñas ni ejecuta comandos del manifiesto.
- No abre interfaces gráficas ni Outlook.
- Solo acepta identificadores de módulos conocidos y un nombre de archivo simple para `requirements_file`.
- El manifiesto de ejemplo es ilustrativo; los requisitos definitivos de VCB List Report se confirmarán durante la integración.

## Próximos entregables

1. V0.2: preparación controlada de `.venv` y dependencias, con diagnóstico previo.
2. V0.3: integración con Email Service y opciones de modificación de configuración.
3. V0.4: asistente visual y lanzador por proyecto.

**Principio:** entregar un resultado verificable por versión, sin convertir Setup Manager en un instalador empresarial completo antes de terminar VCB List Report.
