CREATE TABLE IF NOT EXISTS customers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    phone TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS recipients (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER NOT NULL,
    full_name TEXT NOT NULL,
    country TEXT NOT NULL,
    payout_method TEXT NOT NULL,
    account_reference TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (customer_id) REFERENCES customers (id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS transfers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER NOT NULL,
    recipient_id INTEGER NOT NULL,
    amount REAL NOT NULL CHECK (amount >= 10.0 AND amount <= 1000.0),
    fee REAL NOT NULL CHECK (fee >= 2.0),
    total REAL NOT NULL CHECK (total > 0),
    status TEXT NOT NULL DEFAULT 'PENDING' CHECK (status IN ('PENDING', 'PAID', 'FAILED', 'CANCELLED')),
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (customer_id) REFERENCES customers (id),
    FOREIGN KEY (recipient_id) REFERENCES recipients (id)
);

INSERT OR IGNORE INTO customers (id, full_name, email, phone, created_at) VALUES
    (1, 'Rudo Moyo', 'rudo.moyo@example.com', '+263771000101', datetime('now', '-45 days')),
    (2, 'Tatenda Ncube', 'tatenda.ncube@example.com', '+263771000102', datetime('now', '-30 days')),
    (3, 'Chipo Dube', 'chipo.dube@example.com', '+263771000103', datetime('now', '-10 days')),
    (4, 'Farai Chirwa', 'farai.chirwa@example.com', '+263771000104', datetime('now', '-5 days'));

INSERT OR IGNORE INTO recipients (id, customer_id, full_name, country, payout_method, account_reference, created_at) VALUES
    (1, 1, 'Tinashe Moyo', 'South Africa', 'BANK', 'ZA-CAPITEC-8841', datetime('now', '-40 days')),
    (2, 1, 'Nyasha Moyo', 'United Kingdom', 'MOBILE_MONEY', 'UK-MM-3329', datetime('now', '-20 days')),
    (3, 2, 'Bongani Ncube', 'South Africa', 'BANK', 'ZA-FNB-5510', datetime('now', '-25 days')),
    (4, 3, 'Kudzai Dube', 'Botswana', 'BANK', 'BW-ABSA-9012', datetime('now', '-8 days'));

INSERT OR IGNORE INTO transfers (id, customer_id, recipient_id, amount, fee, total, status, created_at) VALUES
    (1, 1, 1, 200.00, 6.00, 206.00, 'PAID', datetime('now', '-2 days')),
    (2, 1, 2, 50.00, 2.00, 52.00, 'PENDING', datetime('now', '-3 hours')),
    (3, 1, 1, 500.00, 15.00, 515.00, 'PAID', datetime('now', '-1 day')),
    (4, 1, 2, 100.00, 3.00, 103.00, 'CANCELLED', datetime('now', '-20 minutes')),
    (5, 2, 3, 300.00, 9.00, 309.00, 'PAID', datetime('now', '-4 days')),
    (6, 2, 3, 25.00, 2.00, 27.00, 'PENDING', datetime('now', '-5 hours')),
    (7, 2, 3, 150.00, 4.50, 154.50, 'FAILED', datetime('now', '-3 days')),
    (8, 3, 4, 400.00, 12.00, 412.00, 'PAID', datetime('now', '-2 days')),
    (9, 3, 4, 80.00, 2.40, 82.40, 'PENDING', datetime('now', '-15 minutes')),
    (10, 3, 4, 1000.00, 30.00, 1030.00, 'PAID', datetime('now', '-40 days')),
    (11, 1, 1, 60.00, 2.00, 62.00, 'PENDING', datetime('now', '-90 minutes'));
