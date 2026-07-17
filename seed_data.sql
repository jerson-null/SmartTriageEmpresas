-- ============================================================
-- DATOS DE PRUEBA - Help Desk Empresarial
-- Escenario: 1 empresa, 2 empleados, 2 técnicos de soporte
--
-- Contraseñas en texto plano (solo referencia):
--   empleado01    → Emp01Pass!
--   empleado02    → Emp02Pass!
--   tecnico_redes → Tec01Pass!
--   tecnico_bd    → Tec02Pass!
-- ============================================================

-- ─────────────────────────────────────────────────────────────
-- 1. EMPRESA
-- ─────────────────────────────────────────────────────────────
INSERT INTO "Empresa" ("nombreEmpresa", "rubro") VALUES
    ('Tech Solutions S.A.', 'Tecnología');
-- idEmpresa = 1


-- ─────────────────────────────────────────────────────────────
-- 2. ÁREAS (una por tipo de usuario dentro de la empresa)
--    Áreas técnicas: Redes y Base de Datos (para los técnicos)
--    Área administrativa: General (para los empleados)
-- ─────────────────────────────────────────────────────────────
INSERT INTO "Area" ("idEmpresa", "nombreArea") VALUES
    (1, 'General'),       -- idArea = 1  → empleados que reportan
    (1, 'Redes'),         -- idArea = 2  → técnico de redes
    (1, 'Base de Datos'); -- idArea = 3  → técnico de BD
-- Nota: el nombre debe coincidir EXACTAMENTE con los nombres que
-- usa Gemini para resolver el área al crear un ticket.


-- ─────────────────────────────────────────────────────────────
-- 3. USUARIOS
--    - 2 empleados en área General
--    - 2 técnicos (uno en Redes, otro en Base de Datos)
-- ─────────────────────────────────────────────────────────────
INSERT INTO "Usuario"
    ("idEmpresa", "idArea", "nombre", "apellido1", "apellido2",
     "nickName", "password", "correo")
VALUES
    -- Empleado 1 (reporta incidencias de red)
    (1, 1, 'Carlos',   'Mendoza',  'Ríos',
     'empleado01',
     '$2b$12$acGy6Do7brTIdpMvAp9hze6Ql.FBbH8gkgU3/zZzcW91m6xUVjz.q',
     'carlos.mendoza@techsolutions.com'),

    -- Empleado 2 (reporta incidencias de base de datos)
    (1, 1, 'Lucía',    'Fernández', 'Torres',
     'empleado02',
     '$2b$12$KnEni0BqpcI2hR6wKdqWrObRhnJ4xrWE9Lo452ti3C4QZFZyuqt6y',
     'lucia.fernandez@techsolutions.com'),

    -- Técnico 1 → especialista en Redes (idArea = 2)
    (1, 2, 'Andrés',   'López',    'Vargas',
     'tecnico_redes',
     '$2b$12$E0BJq5VaDiZ47.6kvgnwZ.8kMVpnM22TKrFoM9VQN0.YDDm5i8Gai',
     'andres.lopez@techsolutions.com'),

    -- Técnico 2 → especialista en Base de Datos (idArea = 3)
    (1, 3, 'Patricia', 'Guerrero', 'Salas',
     'tecnico_bd',
     '$2b$12$OayU.L3h3aO5h0IrSRtp/OKq.vqB.RC4Z0aooaf5P0UkRfp4NCvtO',
     'patricia.guerrero@techsolutions.com');
-- idUsuario: Carlos=1, Lucía=2, Andrés=3, Patricia=4


-- ─────────────────────────────────────────────────────────────
-- 4. SOPORTE (convierte a los técnicos en personal de soporte)
--    responsable=true  → recibirán tickets automáticamente
--    activo=true       → están disponibles
-- ─────────────────────────────────────────────────────────────
INSERT INTO "Soporte" ("idUsuario", "responsable", "activo") VALUES
    (3, TRUE, TRUE),   -- idSoporte=1 → Andrés López  (técnico Redes)
    (4, TRUE, TRUE);   -- idSoporte=2 → Patricia Guerrero (técnico BD)


-- ─────────────────────────────────────────────────────────────
-- RESUMEN FINAL
-- ─────────────────────────────────────────────────────────────
-- Empresa:  Tech Solutions S.A. (id=1)
--
-- Áreas:
--   id=1  General      (empleados que reportan)
--   id=2  Redes        (Andrés López - técnico responsable)
--   id=3  Base de Datos(Patricia Guerrero - técnica responsable)
--
-- Usuarios:
--   id=1  Carlos Mendoza    empleado01     → reporta incidencias
--   id=2  Lucía Fernández   empleado02     → reporta incidencias
--   id=3  Andrés López      tecnico_redes  → resuelve tickets de Redes
--   id=4  Patricia Guerrero tecnico_bd     → resuelve tickets de BD
--
-- Soporte:
--   id=1  → Andrés   (responsable+activo en Redes)
--   id=2  → Patricia (responsable+activo en Base de Datos)
--
-- Flujo de prueba sugerido:
--   1. POST /login          con tecnico_redes / Tec01Pass!
--   2. POST /tickets        con idUsuario=1 + descripción de red caída
--      → Gemini clasifica como Redes → asigna idSoporte=1 (Andrés)
--   3. POST /tickets        con idUsuario=2 + descripción de BD lenta
--      → Gemini clasifica como Base de Datos → asigna idSoporte=2 (Patricia)
--   4. PATCH /tickets/1/estado  estadoNuevo=EN_PROCESO
--   5. PATCH /tickets/1/estado  estadoNuevo=RESUELTO
-- ─────────────────────────────────────────────────────────────
