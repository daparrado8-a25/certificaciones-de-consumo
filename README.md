# certificaciones-de-consumo

Aplicación web para generar certificados de consumo en PDF para clientes de **La Montañita**.

## Funcionalidades

- Creación de clientes con:
  - NOMBRE O NIT
  - NUMERO DE ID
- Formulario de certificado con autocompletado en:
  - Cliente
  - Obra
- Modalidades soportadas:
  - `alquiler`: genera certificado mensual sin cantidad de botellones.
  - `consumo`: habilita campo de cantidad de botellones consumidos.
- Generación de PDF automática con fecha actual y mes de referencia editable (por defecto, mes inmediatamente anterior).
- Registro básico histórico en SQLite de los certificados generados.

## Requisitos

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Ejecutar

```bash
python run.py
```

Abrir: http://localhost:5000

## Personalización de logo/marca de agua

Si quieres usar el logo real de la empresa en el PDF, coloca el archivo en:

`app/static/logo.png`

Si no existe, el sistema crea una marca de agua de texto temporal.


## Inicio rápido (1 comando)

### Linux / macOS
```bash
./start.sh
```

### Windows (PowerShell)
```powershell
./start.ps1
```

Estos scripts crean `.venv` si no existe, instalan dependencias y levantan la app.
