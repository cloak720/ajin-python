CREATE DATABASE IF NOT EXISTS expense_tracker;

USE expense_tracker;

CREATE TABLE IF NOT EXISTS expenses (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    name          VARCHAR(100)   NOT NULL,
    amount        DECIMAL(10, 2) NOT NULL CHECK (amount > 0),
    category      VARCHAR(30)    NOT NULL DEFAULT 'Other',
    expense_date  DATE           NOT NULL,
    note          VARCHAR(255)   NULL,
    created_at    TIMESTAMP      NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS settings (
    setting_key    VARCHAR(50)  PRIMARY KEY,
    setting_value  VARCHAR(255) NOT NULL
);

INSERT IGNORE INTO settings (setting_key, setting_value)
VALUES ('monthly_budget', '15000');
