"""Populates the SQLite database with synthetic data"""

import sqlite3
import random
from datetime import date, timedelta
from pathlib import Path

from faker import Faker

fake = Faker("pt_BR")
random.seed(42)
Faker.seed(42)

DB_PATH = Path("data/database.db")
SCHEMA_PATH = Path("data/schema.sql")

SEGMENTS = ["Varejo", "Serviços", "Indústria", "Tech"]

# ticket medio por segmento torna os dados mais realistas
TICKET_RANGE = {
    "Varejo": (500, 8_000),
    "Serviços": (1_000, 15_000),
    "Indústria": (5_000, 80_000),
    "Tech": (2_000, 40_000),
}

# probabilidade de pagamento por segmento
PAID_PROB = {
    "Varejo": 0.70,
    "Serviços": 0.80,
    "Indústria": 0.85,
    "Tech": 0.90
}

def _random_date(start: date, end: date) -> date:
    delta = (end - start).days
    return start + timedelta(days=random.randint(0, delta))

def _invoice_status(due_at: date, paid_prob: float) -> str:
    today = date.today()
    roll = random.random()
    if roll < paid_prob:
        return "paid"
    if due_at < today:
        return "overdue"
    return "pending"

def seed(db_path: Path = DB_PATH, n_clients: int = 60, n_invoices: int = 600) -> None:
    """Create schema and insert fake records."""

    db_path.parent.mkdir(exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA foreign_keys = ON")

    # aplica o schema
    conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))

    # clientes
    states = ["PE", "SP", "RJ", "MG", "BA", "RS", "PR", "CE"]
    clients = [
        (
            fake.company(),
            random.choice(SEGMENTS),
            fake.city(),
            random.choice(states),
            str(_random_date(date(2019, 1, 1), date(2022, 12, 31)))
        )
        for _ in range(n_clients)
    ]
    conn.executemany(
        "INSERT INTO clients (name, segment, city, state, created_at) VALUES (?,?,?,?,?)",
        clients
    )

    # recupera os IDs e segments para usar nas notas
    cursor = conn.execute("SELECT id, segment FROM clients")
    client_rows = cursor.fetchall()

    # notas fiscais
    start_date = date(2023, 1, 1)
    end_date = date(2026, 12, 31)
    invoices = []

    for i in range(1, n_invoices + 1):
        client_id, segment = random.choice(client_rows)
        issued_at = _random_date(start_date, end_date)
        due_at = issued_at + timedelta(days=random.choice([15, 30, 45, 60]))
        amount = round(random.uniform(*TICKET_RANGE[segment]), 2)
        status = _invoice_status(due_at, PAID_PROB[segment])
        code = f"NF-{issued_at.year}-{i:05d}"
        invoices.append((client_id, code, str(issued_at), str(due_at), amount, status))

    conn.executemany(
        """INSERT INTO invoices
            (client_id, code, issued_at, due_at, amount, status)
            VALUES (?,?,?,?,?,?)""",
        invoices

    )

    # pagamentos
    cursor = conn.execute(
        "SELECT id, due_at, amount FROM invoices WHERE status = 'paid'"
    )
    paid_invoices = cursor.fetchall()

    payments = []
    methods = ["pix", "boleto", "cartão", "transferência"]
    method_weights = [0.50, 0.25, 0.15, 0.10]

    for inv_id, due_at_str, amount in paid_invoices:
        due_at = date.fromisoformat(due_at_str)
        # pago entre a emissão e o vencimento (ou até 5 dias depois)
        paid_at = due_at - timedelta(days=random.randint(-5, 10))
        method = random.choices(methods, weights=method_weights)[0]
        payments.append((inv_id, str(paid_at), round(amount, 2), method))

    conn.executemany(
        "INSERT INTO payments (invoice_id, paid_at, amount, method) VALUES (?,?,?,?)",
        payments
    )

    conn.commit()
    conn.close()

    print(f"✔ Banco criado em {db_path}")
    print(f"    {n_clients} clientes")
    print(f"    {n_invoices} notas fiscais")
    print(f"    {len(payments)} pagamentos registrados")

if __name__ == "__main__":
    seed()