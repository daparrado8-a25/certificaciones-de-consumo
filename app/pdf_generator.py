from datetime import date
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import letter
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas

OUTPUT_DIR = Path(__file__).resolve().parent / "data" / "pdfs"


MESES_ES = [
    "Enero",
    "Febrero",
    "Marzo",
    "Abril",
    "Mayo",
    "Junio",
    "Julio",
    "Agosto",
    "Septiembre",
    "Octubre",
    "Noviembre",
    "Diciembre",
]


def ciudad_y_fecha_hoy() -> str:
    hoy = date.today()
    return f"Villavicencio Meta, {hoy.day:02d} de {MESES_ES[hoy.month - 1]} del {hoy.year}"


def generar_pdf(data: dict) -> Path:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    filename = f"certificado_{date.today().isoformat()}_{data['empresa_texto'].replace(' ', '_')}.pdf"
    path = OUTPUT_DIR / filename

    c = canvas.Canvas(str(path), pagesize=letter)
    width, height = letter

    c.setFont("Helvetica", 11)
    c.drawString(60, height - 70, ciudad_y_fecha_hoy())

    logo_path = Path(__file__).resolve().parent / "static" / "logo.png"
    if logo_path.exists():
        logo = ImageReader(str(logo_path))
        c.saveState()
        c.translate(width / 2, height / 2)
        c.setFillAlpha(0.12)
        c.drawImage(logo, -150, -110, width=300, height=220, mask="auto")
        c.restoreState()
    else:
        c.saveState()
        c.setFont("Helvetica-Bold", 46)
        c.setFillColor(HexColor("#9ad9dd"))
        c.translate(width / 2, height / 2)
        c.rotate(25)
        c.drawCentredString(0, 0, "LA MONTAÑITA")
        c.restoreState()

    text = c.beginText(60, height - 130)
    text.setLeading(27)
    text.setFont("Helvetica-Bold", 12)
    text.textLine("Asunto:")
    text.setFont("Helvetica", 12)
    text.textLine("Certificación de consumo")
    text.textLine("")
    text.textLine("Cordial saludo,")
    text.textLine("")

    if data["modalidad"] == "alquiler":
        descripcion = (
            f"Mediante la presente AGUA LA MONTAÑITA, certifica que la empresa "
            f"{data['empresa_texto']} tuvo consumo bajo modalidad de alquiler en la obra "
            f"{data['obra_texto']} durante {data['mes_referencia']}."
        )
    else:
        descripcion = (
            f"Mediante la presente AGUA LA MONTAÑITA, certifica que la empresa "
            f"{data['empresa_texto']} tuvo un consumo de {data['cantidad_botellones']} botellones "
            f"de agua potable tratada en la obra {data['obra_texto']} durante {data['mes_referencia']}."
        )

    for line in _wrap_text(descripcion, 95):
        text.textLine(line)

    text.textLine("")
    text.textLine("A continuación, se anexa remisiones.")
    text.textLine("")
    text.textLine("Se expide en VILLAVICENCIO (META).")
    text.textLine("Con destino: A quien pueda interesar.")
    text.textLine("")
    text.textLine("Atentamente:")
    text.textLine("")
    text.textLine("DUVER ALEXIS PARRADO")
    text.textLine("GERENTE GENERAL")
    text.textLine("AGUA LA MONTAÑITA")

    c.drawText(text)
    c.save()
    return path


def _wrap_text(text: str, width: int):
    words = text.split()
    lines = []
    current = []
    for word in words:
        joined = " ".join(current + [word])
        if len(joined) <= width:
            current.append(word)
        else:
            lines.append(" ".join(current))
            current = [word]
    if current:
        lines.append(" ".join(current))
    return lines
