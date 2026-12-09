-- Base de datos del Proyecto 10
CREATE DATABASE IF NOT EXISTS concurso_innovacion CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;
USE concurso_innovacion;
SET NAMES utf8mb4;

DROP TABLE IF EXISTS registro;
DROP TABLE IF EXISTS evaluacion;
DROP TABLE IF EXISTS equipo;
DROP TABLE IF EXISTS concurso;
DROP TABLE IF EXISTS usuario;

CREATE TABLE concurso (
  Id_concurso INT AUTO_INCREMENT PRIMARY KEY,
  nombre VARCHAR(100) NOT NULL,
  edicion INT NOT NULL
) ENGINE=InnoDB;

CREATE TABLE equipo (
  Id_equipo INT AUTO_INCREMENT PRIMARY KEY,
  propuesta VARCHAR(100) NOT NULL,
  integrante_1 VARCHAR(100) NOT NULL,
  integrante_2 VARCHAR(100),
  integrante_3 VARCHAR(100),
  integrante_4 VARCHAR(100)
) ENGINE=InnoDB;

CREATE TABLE evaluacion (
  Id_evaluacion INT AUTO_INCREMENT PRIMARY KEY,
  evaluador VARCHAR(100) NOT NULL,
  nota INT NOT NULL CHECK (nota BETWEEN 0 AND 100)
) ENGINE=InnoDB;

CREATE TABLE registro (
  Id_registro INT AUTO_INCREMENT PRIMARY KEY,
  Id_equipo INT NOT NULL,
  Id_evaluacion INT NULL,
  Id_concurso INT NOT NULL,
  fecha_inscripcion DATE NOT NULL,
  fecha_presentacion DATE NULL,
  FOREIGN KEY (Id_equipo) REFERENCES equipo (Id_equipo) ON DELETE CASCADE,
  FOREIGN KEY (Id_evaluacion) REFERENCES evaluacion (Id_evaluacion) ON DELETE SET NULL,
  FOREIGN KEY (Id_concurso) REFERENCES concurso (Id_concurso) ON DELETE CASCADE
) ENGINE=InnoDB;

-- Usuarios para el login con JWT
CREATE TABLE usuario (
  Id_usuario INT AUTO_INCREMENT PRIMARY KEY,
  username VARCHAR(50) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL
) ENGINE=InnoDB;

INSERT INTO concurso VALUES (1,'Concurso de Innovacion',9);

INSERT INTO equipo VALUES
 (1,'App de reciclaje','Ana Perez','Luis Mamani','Rosa Choque',NULL),
 (2,'App para denuncia de infracciones de transito','Luis Petro','Hector Colque','John Lopez','Gustavo Flores'),
 (3,'App de intercambio de servicios','Fernando Quispe','Nilda Vazques',NULL,NULL);

INSERT INTO evaluacion VALUES (1,'Dr. Gomez',85),(2,'Lic. Felix',65),(3,'Ing. Karen',55);

INSERT INTO registro VALUES
 (1,1,1,1,'2026-11-01','2026-12-05'),
 (2,2,2,1,'2026-10-28','2026-12-05'),
 (3,3,3,1,'2026-11-01','2026-12-05');
