CREATE DATABASE IF NOT EXISTS clima CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE clima;

CREATE TABLE IF NOT EXISTS lecturas (
    id INT AUTO_INCREMENT PRIMARY KEY,
    ciudad VARCHAR(100) NOT NULL,
    temperatura DECIMAL(6,2) NOT NULL,
    fecha_hora DATETIME NOT NULL,
    unidad VARCHAR(10) NOT NULL,
    latitud DECIMAL(8,4) NOT NULL,
    longitud DECIMAL(8,4) NOT NULL,
    instancia_api VARCHAR(50) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
