-- schema do banco de dados financeiro
-- representa o ciclo básico: cliente -> nota fiscal -> lançamento

CREATE TABLE IF NOT EXISTS clients(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    segment TEXT NOT NULL CHECK(segment IN ('Varejo', 'Serviços', 'Indústria', 'Tech')),
    city TEXT NOT NULL,
    state TEXT NOT NULL,
    created_at DATE NOT NULL DEFAULT (DATE('now'))
);

CREATE TABLE IF NOT EXISTS invoices(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    client_id INTEGER NOT NULL REFERENCES clients(id),
    code TEXT NOT NULL UNIQUE,                          -- ex: NF-2024-00042
    issued_at DATE NOT NULL,
    due_at DATE NOT NULL,
    amount REAL NOT NULL CHECK(amount > 0),
    status TEXT NOT NULL CHECK(status IN ('paid', 'pending', 'overdue'))
);

CREATE TABLE IF NOT EXISTS payments(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    invoice_id INTEGER NOT NULL REFERENCES invoices(id),
    paid_at DATE NOT NULL,
    amount REAL NOT NULL CHECK(amount > 0),
    method TEXT NOT NULL CHECK(method IN('pix', 'boleto', 'cartão', 'transferência'))
);

-- indices para queries analíticas
CREATE INDEX IF NOT EXISTS idx_invoices_issued_at ON invoices(issued_at);
CREATE INDEX IF NOT EXISTS idx_invoices_client_id ON invoices(client_id);
CREATE INDEX IF NOT EXISTS idx_invoices_status ON invoices(status);
CREATE INDEX IF NOT EXISTS idx_payments_invoice_id ON payments(invoice_id);