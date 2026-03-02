from datetime import date
from pathlib import Path

from flask import Flask, flash, redirect, render_template, request, send_file, url_for

from .database import get_connection, init_db, upsert_cliente, upsert_obra
from .pdf_generator import MESES_ES, generar_pdf

app = Flask(__name__)
app.secret_key = "certificados-secret"
init_db()


def mes_anterior_texto() -> str:
    hoy = date.today()
    if hoy.month == 1:
        return f"Diciembre de {hoy.year - 1}"
    return f"{MESES_ES[hoy.month - 2]} de {hoy.year}"


@app.route("/")
def index():
    with get_connection() as conn:
        clientes = conn.execute(
            "SELECT nombre_o_nit, numero_id FROM clientes ORDER BY nombre_o_nit"
        ).fetchall()
        obras = conn.execute("SELECT nombre FROM obras ORDER BY nombre").fetchall()
    return render_template(
        "index.html",
        clientes=clientes,
        obras=obras,
        mes_referencia=mes_anterior_texto(),
    )


@app.post("/clientes")
def crear_cliente():
    nombre = request.form.get("nombre_o_nit", "").strip()
    numero_id = request.form.get("numero_id", "").strip()

    if not nombre or not numero_id:
        flash("Debes diligenciar NOMBRE O NIT y NUMERO DE ID.", "error")
        return redirect(url_for("index"))

    upsert_cliente(nombre, numero_id)
    flash("Cliente guardado correctamente.", "ok")
    return redirect(url_for("index"))


@app.post("/generar")
def generar_certificado():
    empresa_texto = request.form.get("cliente", "").strip()
    obra_texto = request.form.get("obra", "").strip()
    modalidad = request.form.get("modalidad", "consumo")
    cantidad_raw = request.form.get("cantidad_botellones", "").strip()
    mes_referencia = request.form.get("mes_referencia", "").strip() or mes_anterior_texto()
    numero_id = request.form.get("numero_id", "").strip()

    if not empresa_texto or not obra_texto:
        flash("Debes seleccionar o escribir cliente y obra.", "error")
        return redirect(url_for("index"))

    cantidad = None
    if modalidad == "consumo":
        if not cantidad_raw.isdigit() or int(cantidad_raw) <= 0:
            flash("En modalidad consumo debes indicar una cantidad válida de botellones.", "error")
            return redirect(url_for("index"))
        cantidad = int(cantidad_raw)

    cliente_id = None
    if numero_id:
        cliente_id = upsert_cliente(empresa_texto, numero_id)
    obra_id = upsert_obra(obra_texto)

    payload = {
        "empresa_texto": empresa_texto,
        "obra_texto": obra_texto,
        "modalidad": modalidad,
        "cantidad_botellones": cantidad,
        "mes_referencia": mes_referencia,
    }

    pdf_path = generar_pdf(payload)

    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO certificados(
                fecha_generacion, cliente_id, obra_id, modalidad, cantidad_botellones,
                empresa_texto, obra_texto, mes_referencia
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                date.today().isoformat(),
                cliente_id,
                obra_id,
                modalidad,
                cantidad,
                empresa_texto,
                obra_texto,
                mes_referencia,
            ),
        )

    return send_file(Path(pdf_path), as_attachment=True)


if __name__ == "__main__":
    init_db()
    app.run(debug=True, host="0.0.0.0", port=5000)
