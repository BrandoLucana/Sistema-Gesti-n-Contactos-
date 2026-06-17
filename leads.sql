-- =====================================================
-- SISTEMA DE GESTIÓN DE CONTACTOS (LEADS TRACKER)
-- BASE DE DATOS: MySQL
-- =====================================================

-- 1. CREAR TABLA
CREATE TABLE IF NOT EXISTS leads (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre_completo VARCHAR(200) NOT NULL,
    correo VARCHAR(100) UNIQUE NOT NULL,
    telefono VARCHAR(20) NOT NULL,
    interes VARCHAR(100) NOT NULL,
    fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 2. INSERTAR REGISTROS DE EJEMPLO
INSERT INTO leads (nombre_completo, correo, telefono, interes)
VALUES 
    ('Juan Pérez', 'juan.perez@example.com', '+5491112345678', 'Consultoría en TI'),
    ('María Gómez', 'maria.gomez@example.com', '+5491187654321', 'Desarrollo de Software'),
    ('Carlos López', 'carlos.lopez@example.com', '+5491123456789', 'Marketing Digital');

-- 3. SELECCIONAR TODOS LOS REGISTROS
SELECT * FROM leads ORDER BY fecha_registro DESC;

-- 4. SELECCIONAR UN LEAD POR ID
SELECT * FROM leads WHERE id = 1;

-- 5. ACTUALIZAR UN LEAD POR ID
UPDATE leads 
SET 
    nombre_completo = 'Juan Pérez García', 
    correo = 'juan.perez.garcia@example.com',
    telefono = '+5491112345670',
    interes = 'Ciberseguridad'
WHERE id = 1;

-- 6. ELIMINAR UN LEAD POR ID
DELETE FROM leads WHERE id = 3;

-- 7. CONTAR TOTAL DE LEADS
SELECT COUNT(*) AS total_leads FROM leads;

-- 8. VER ESTRUCTURA DE LA TABLA
DESCRIBE leads;