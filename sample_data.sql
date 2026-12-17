USE expense_tracker;

-- Demo data, dated relative to today so the dashboard always looks current.
-- Inserted oldest first, so the queue front is the oldest expense
-- and the stack top is the newest one.
INSERT INTO expenses (name, amount, category, expense_date, note) VALUES
('Hostel rent',            4500.00, 'Bills',         CURDATE() - INTERVAL 34 DAY, 'Monthly room rent'),
('Electricity bill',        820.00, 'Bills',         CURDATE() - INTERVAL 31 DAY, NULL),
('Python crash course book', 549.00, 'Education',    CURDATE() - INTERVAL 28 DAY, 'For DSA revision'),
('Movie night',             380.00, 'Entertainment', CURDATE() - INTERVAL 25 DAY, NULL),
('Grocery run',            1240.50, 'Food',          CURDATE() - INTERVAL 21 DAY, 'Weekly groceries'),
('Hostel rent',            4500.00, 'Bills',         CURDATE() - INTERVAL 14 DAY, 'Monthly room rent'),
('Bus pass',                600.00, 'Transport',     CURDATE() - INTERVAL 13 DAY, 'Monthly college pass'),
('Mobile recharge',         299.00, 'Bills',         CURDATE() - INTERVAL 11 DAY, NULL),
('Pharmacy',                185.00, 'Health',        CURDATE() - INTERVAL 9 DAY, 'Cold medicine'),
('Canteen lunch',           120.00, 'Food',          CURDATE() - INTERVAL 7 DAY, NULL),
('Auto to station',          90.00, 'Transport',     CURDATE() - INTERVAL 6 DAY, NULL),
('Project printouts',       240.00, 'Education',     CURDATE() - INTERVAL 5 DAY, 'Final year report draft'),
('T-shirt',                 699.00, 'Shopping',      CURDATE() - INTERVAL 4 DAY, NULL),
('Dinner with friends',     560.00, 'Food',          CURDATE() - INTERVAL 3 DAY, NULL),
('Cab to college',          210.00, 'Transport',     CURDATE() - INTERVAL 2 DAY, 'Missed the bus'),
('Coffee and snacks',        95.00, 'Food',          CURDATE() - INTERVAL 1 DAY, NULL),
('Spotify subscription',    119.00, 'Entertainment', CURDATE(),                  NULL),
('Canteen breakfast',        65.00, 'Food',          CURDATE(),                  NULL);
