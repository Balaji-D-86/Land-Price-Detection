-- ════════════════════════════════════════════════════════════
-- mysql_setup.sql  –  Land Price Detection System
-- ════════════════════════════════════════════════════════════
-- Run:  mysql -u root -p < mysql_setup.sql
--  OR:  SOURCE mysql_setup.sql;  (inside MySQL prompt)
-- ════════════════════════════════════════════════════════════

CREATE DATABASE IF NOT EXISTS land_price_db
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

CREATE USER IF NOT EXISTS 'land_price_user'@'localhost'
    IDENTIFIED BY 'LandPrice@2024';

GRANT ALL PRIVILEGES ON land_price_db.* TO 'land_price_user'@'localhost';
FLUSH PRIVILEGES;

USE land_price_db;

SELECT 'Database land_price_db created successfully!' AS Status;
SELECT 'User land_price_user granted full privileges.'  AS Status;
SELECT 'Update settings.py then run: python manage.py migrate' AS NextStep;
