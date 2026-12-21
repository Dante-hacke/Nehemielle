CREATE DATABASE IF NOT EXISTS dm_boutique CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE dm_boutique;

CREATE TABLE IF NOT EXISTS admins (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL
);

CREATE TABLE IF NOT EXISTS categories (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nom VARCHAR(80) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS produits (
    id INT AUTO_INCREMENT PRIMARY KEY,
    categorie_id INT NOT NULL,
    nom VARCHAR(120) NOT NULL,
    description TEXT,
    prix DECIMAL(10, 2) NOT NULL,
    devise VARCHAR(10) DEFAULT 'FC',
    statut ENUM('disponible', 'sur_commande') DEFAULT 'disponible',
    image_url VARCHAR(255),
    cree_le TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (categorie_id) REFERENCES categories(id) ON DELETE CASCADE
);

INSERT IGNORE INTO categories (nom) VALUES ('Parfums'), ('Brumes'), ('Accessoires');