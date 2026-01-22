USE auth_db;

SHOW TABLES;

DESCRIBE users;
SELECT id, email, role FROM users;

DESCRIBE token_blacklist;
SELECT * FROM token_blacklist;

DROP TABLE IF EXISTS token_blacklist_old;

SELECT id, email, role FROM users;

SELECT id, token, created_at FROM token_blacklist;

DESCRIBE users;

SELECT id, email, role FROM users;

SELECT id, email, role, password FROM users WHERE email='user1@test.com';

SELECT id, email, role FROM users WHERE id = 3;

DESCRIBE token_blacklist;

SELECT id, token, created_at FROM token_blacklist;

INSERT INTO token_blacklist (token) VALUES ('testtoken123');
SELECT * FROM token_blacklist;

SELECT id, email, role FROM users;

Select * from users;

Select * from token_blacklist;
