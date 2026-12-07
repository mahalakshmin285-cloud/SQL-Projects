SHOW DATABASES;
CREATE DATABASE IF NOT EXISTS movie_reservation;
USE movie_reservation;
SHOW TABLES;
CREATE TABLE IF NOT EXISTS movies (
    movie_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(120) NOT NULL,
    price DECIMAL(10,2) NOT NULL,
    seats INT NOT NULL
);
CREATE TABLE IF NOT EXISTS bookings (
    booking_id INT AUTO_INCREMENT PRIMARY KEY,
    customer_name VARCHAR(255) NOT NULL,
    movie_id INT,
    booking_date DATETIME NOT NULL,
    FOREIGN KEY (movie_id) REFERENCES movies(movie_id)
);
INSERT INTO movies (name, price, seats) VALUES
('Avengers: Endgame', 150, 50),
('Spider-Man: No Way Home', 120, 40),
('Joker', 100, 30),
('Inception', 130, 25),
('The Batman', 140, 35),
('Thor: Love and Thunder', 160, 45);
SHOW TABLES;
SELECT * FROM movies;
SELECT * FROM bookings;
USE movie_reservation;
SHOW OPEN TABLES FROM movie_reservation;
SHOW VARIABLES LIKE 'version';
SHOW CREATE TABLE movie_reservation.bookings;
SHOW TABLE STATUS FROM movie_reservation LIKE 'bookings';
SHOW CREATE TABLE movie_reservation.bookings;
SELECT * FROM movie_reservation.bookings LIMIT 5;
DESCRIBE movie_reservation.bookings;
SELECT * FROM movie_reservation.movies;
SELECT * FROM movie_reservation.bookings;

DELETE FROM movie_reservation.bookings WHERE booking_id = 1;