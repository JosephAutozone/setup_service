# Finance Setup Manager V0.3

Módulo independiente y reutilizable. Cada automatización aporta su propio manifiesto, carpeta y dependencias. **El ejemplo no es VCB List Report.**

## Novedad

Adaptador opcional para Email Service que utiliza **solo su API pública**:

- `--check-email`: llama `check_configuration(project_id)` sin abrir ventanas.
- `--configure-email`: llama `configure(project_id, project_name, variable_registry=...)` para abrir la interfaz gráfica.
- Ninguna de las dos opciones envía correos.
- Si Email Service no está disponible en el intérprete actual, devuelve un error claro. Setup Manager no copia ni modifica los archivos internos de Email Service.

## Pruebas

Desde la raíz de este repositorio:

`py -3.11 -m unittest discover -s tests -v`

Diagnóstico general:

`py -3.11 -m setup_manager --manifest examples/project_manifest.example.json`

Plan de dependencias sin cambios:

`py -3.11 -m setup_manager --manifest examples/project_manifest.example.json --dependencies`

### Prueba real con Email Service

1. Asegúrate de que `finance_email_service` V1.7.1 sea importable **desde el mismo Python que ejecuta Setup Manager**. En la distribución final lo preparará el entorno virtual del proyecto. No es necesario copiar el código dentro de Setup Manager.
2. Ejecuta:

`py -3.11 -m setup_manager --manifest examples/project_manifest.example.json --check-email`

3. Si devuelve `SETUP_REQUIRED`, abre la interfaz con:

`py -3.11 -m setup_manager --manifest examples/project_manifest.example.json --configure-email`

4. Configura únicamente datos de prueba autorizados y guarda. Luego repite `--check-email` y espera `READY`.

El perfil de demostración es `setup_email_demo`; no afecta `vcb_report` ni `prueba_rich`.

## Contrato del manifiesto

- `project_id`: identificador estable de la automatización.
- `project_name`: nombre visible.
- `python_version`: versión requerida.
- `requirements_file`: nombre de archivo simple en la raíz del proyecto.
- `modules`: lista de adaptadores requeridos, por ejemplo `email_service`.
- `email.variables_registry`: nombre opcional de un JSON de variables en la raíz del proyecto.

## Límites de V0.3

- No instala Email Service automáticamente durante `--check-email` o `--configure-email`.
- No envía correos ni modifica perfiles de otros proyectos.
- Conserva la gestión conservadora de `.venv` de V0.2: `--dependencies` muestra un plan y `--dependencies --apply` prepara el entorno solo si no existe.
- El manifiesto es declarativo y no puede ejecutar comandos arbitrarios.
- Oracle Connector, File Manager, Credential Service y el asistente visual quedan para integración posterior.
- Una instalación existente no se considera sana solo porque existe `.venv`; V0.3 aún no comprueba todas las versiones instaladas.

## Siguiente entrega

V0.4: lanzador sencillo y asistente gráfico para que el usuario final no necesite abrir PowerShell. Después, integración con una automatización real.
