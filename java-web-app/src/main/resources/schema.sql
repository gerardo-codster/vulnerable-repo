CREATE TABLE IF NOT EXISTS users (
    id INT PRIMARY KEY,
    username VARCHAR(50),
    email VARCHAR(100),
    password VARCHAR(100),
    role VARCHAR(20)
);

INSERT INTO users VALUES (1, 'admin', 'admin@example.com', 'admin123', 'admin');
INSERT INTO users VALUES (2, 'user1', 'user1@example.com', 'password', 'user');
