import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "data" / "certificados.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with get_connection() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS clientes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre_o_nit TEXT NOT NULL UNIQUE,
                numero_id TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS obras (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL UNIQUE
            );

            CREATE TABLE IF NOT EXISTS certificados (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                fecha_generacion TEXT NOT NULL,
                cliente_id INTEGER,
                obra_id INTEGER,
                modalidad TEXT NOT NULL CHECK(modalidad IN ('alquiler', 'consumo')),
                cantidad_botellones INTEGER,
                empresa_texto TEXT NOT NULL,
                obra_texto TEXT NOT NULL,
                mes_referencia TEXT NOT NULL,
                FOREIGN KEY(cliente_id) REFERENCES clientes(id),
                FOREIGN KEY(obra_id) REFERENCES obras(id)
            );
            """
        )


def upsert_obra(nombre: str) -> int:
    with get_connection() as conn:
        conn.execute(
            "INSERT OR IGNORE INTO obras(nombre) VALUES (?)",
            (nombre.strip(),),
        )
        row = conn.execute(
            "SELECT id FROM obras WHERE nombre = ?", (nombre.strip(),)
        ).fetchone()
        return row["id"]


def upsert_cliente(nombre_o_nit: str, numero_id: str) -> int:
    nombre_o_nit = nombre_o_nit.strip()
    numero_id = numero_id.strip()
    with get_connection() as conn:
        conn.execute(
            "INSERT OR IGNORE INTO clientes(nombre_o_nit, numero_id) VALUES (?, ?)",
            (nombre_o_nit, numero_id),
        )
        conn.execute(
            "UPDATE clientes SET numero_id = ? WHERE nombre_o_nit = ?",
            (numero_id, nombre_o_nit),
        )
        row = conn.execute(
            "SELECT id FROM clientes WHERE nombre_o_nit = ?", (nombre_o_nit,)
        ).fetchone()
        return row["id"]
