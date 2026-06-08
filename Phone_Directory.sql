-- ==========================================
-- PHONE DIRECTORY MANAGEMENT SYSTEM
-- ==========================================

DROP DATABASE IF EXISTS PhoneDirectoryDB;
CREATE DATABASE PhoneDirectoryDB;
USE PhoneDirectoryDB;

-- ==========================================
-- TABLE: APP USERS
-- ==========================================

CREATE TABLE AppUsers (
    user_id INT AUTO_INCREMENT PRIMARY KEY,

    username VARCHAR(50) NOT NULL UNIQUE,
    email VARCHAR(100) NOT NULL UNIQUE,

    password_hash VARCHAR(255) NOT NULL,

    full_name VARCHAR(100) NOT NULL,

    role ENUM('Admin', 'User') NOT NULL DEFAULT 'User',

    account_status ENUM('Active', 'Blocked', 'Disabled')
        NOT NULL DEFAULT 'Active',

    failed_login_attempts INT NOT NULL DEFAULT 0,

    last_login DATETIME NULL,

    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP
);

-- ==========================================
-- TABLE: CONTACT GROUPS
-- ==========================================

CREATE TABLE ContactGroups (
    group_id INT AUTO_INCREMENT PRIMARY KEY,

    group_name VARCHAR(50) NOT NULL UNIQUE,

    description VARCHAR(150)
);

-- ==========================================
-- TABLE: CONTACTS
-- ==========================================

CREATE TABLE Contacts (
    contact_id INT AUTO_INCREMENT PRIMARY KEY,

    user_id INT NOT NULL,

    group_id INT NULL,

    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50),

    phone_number VARCHAR(20) NOT NULL,

    email VARCHAR(100),

    address VARCHAR(200),

    city VARCHAR(50),

    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,

    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,

    UNIQUE (user_id, phone_number),

    CONSTRAINT fk_contact_user
        FOREIGN KEY (user_id)
        REFERENCES AppUsers(user_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,

    CONSTRAINT fk_contact_group
        FOREIGN KEY (group_id)
        REFERENCES ContactGroups(group_id)
        ON DELETE SET NULL
        ON UPDATE CASCADE
);

-- ==========================================
-- TABLE: CALL LOGS
-- ==========================================

CREATE TABLE CallLogs (
    call_id INT AUTO_INCREMENT PRIMARY KEY,

    contact_id INT NOT NULL,

    call_type ENUM('Incoming', 'Outgoing', 'Missed')
        NOT NULL,

    call_duration INT DEFAULT 0,

    call_date DATETIME NOT NULL
        DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_call_contact
        FOREIGN KEY (contact_id)
        REFERENCES Contacts(contact_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE
);

-- ==========================================
-- TABLE: FAVORITES
-- ==========================================

CREATE TABLE Favorites (
    favorite_id INT AUTO_INCREMENT PRIMARY KEY,

    user_id INT NOT NULL,

    contact_id INT NOT NULL,

    created_at DATETIME NOT NULL
        DEFAULT CURRENT_TIMESTAMP,

    UNIQUE (user_id, contact_id),

    CONSTRAINT fk_favorite_user
        FOREIGN KEY (user_id)
        REFERENCES AppUsers(user_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,

    CONSTRAINT fk_favorite_contact
        FOREIGN KEY (contact_id)
        REFERENCES Contacts(contact_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE
);

-- ==========================================
-- INDEXES
-- ==========================================

CREATE INDEX idx_contacts_user
ON Contacts(user_id);

CREATE INDEX idx_contacts_phone
ON Contacts(phone_number);

CREATE INDEX idx_calllogs_contact
ON CallLogs(contact_id);

-- ==========================================
-- INSERT SAMPLE USERS
-- ==========================================

INSERT IGNORE INTO AppUsers
(username, email, password_hash, full_name, role, account_status)
VALUES
('admin', 'admin@phonedirectory.com',
 'admin1122',
 'System Administrator', 'Admin', 'Active'),

('ali', 'ali@example.com',
 'ali1122',
 'Ali Khan', 'User', 'Active'),

('sara', 'sara@example.com',
 'sara1122',
 'Sara Ahmed', 'User', 'Active'),

('usman', 'usman@example.com',
 'usman1122',
 'Usman Malik', 'User', 'Active'),

('ayesha', 'ayesha@example.com',
 'ayesha1122',
 'Ayesha Noor', 'User', 'Active');

-- ==========================================
-- INSERT CONTACT GROUPS
-- ==========================================

INSERT INTO ContactGroups
(group_name, description)
VALUES
('Family', 'Family Members'),
('Friends', 'Personal Friends'),
('Work', 'Office Contacts'),
('Emergency', 'Emergency Services'),
('Business', 'Business Contacts');

-- ==========================================
-- INSERT CONTACTS
-- ==========================================

INSERT INTO Contacts
(user_id, group_id, first_name, last_name,
 phone_number, email, address, city)
VALUES

(1, 1, 'Ahmed', 'Khan',
 '03001234567',
 'ahmed@example.com',
 'House 12, Street 5',
 'Lahore'),

(2, 2, 'Bilal', 'Hassan',
 '03011234567',
 'bilal@example.com',
 'Block B, Model Town',
 'Karachi'),

(3, 3, 'Zain', 'Ali',
 '03021234567',
 'zain@example.com',
 'Office 22, Gulberg',
 'Lahore'),

(4, 4, 'Rescue', 'Service',
 '1122',
 'rescue@example.com',
 'Emergency Center',
 'Islamabad'),

(5, 5, 'Hina', 'Riaz',
 '03031234567',
 'hina@example.com',
 'Business Plaza',
 'Rawalpindi');

-- ==========================================
-- INSERT CALL LOGS
-- ==========================================

INSERT INTO CallLogs
(contact_id, call_type, call_duration, call_date)
VALUES

(1, 'Incoming', 120, '2026-06-01 10:30:00'),
(2, 'Outgoing', 300, '2026-06-02 14:15:00'),
(3, 'Missed', 0, '2026-06-03 09:00:00'),
(4, 'Outgoing', 60, '2026-06-04 18:45:00'),
(5, 'Incoming', 240, '2026-06-05 20:10:00');

-- ==========================================
-- INSERT FAVORITES
-- ==========================================

INSERT INTO Favorites
(user_id, contact_id)
VALUES
(1,1),
(2,2),
(3,3),
(4,4),
(5,5);

-- ==========================================
-- CRUD OPERATIONS
-- ==========================================

-- CREATE
INSERT INTO Contacts
(user_id, group_id, first_name, last_name,
 phone_number, email, address, city)
VALUES
(1, 2, 'Hamza', 'Saeed',
 '03041234567',
 'hamza@example.com',
 'Street 10',
 'Multan');

-- READ
SELECT * FROM Contacts;

-- UPDATE
UPDATE Contacts
SET phone_number = '03101234567',
    city = 'Faisalabad'
WHERE contact_id = 1;

-- DELETE
DELETE FROM Contacts
WHERE contact_id = 6;

-- ==========================================
-- LOGIN MANAGEMENT QUERIES
-- ==========================================

SELECT
    user_id,
    username,
    email,
    password_hash,
    full_name,
    role,
    account_status
FROM AppUsers
WHERE username = 'admin'
AND account_status = 'Active';

UPDATE AppUsers
SET last_login = CURRENT_TIMESTAMP,
    failed_login_attempts = 0
WHERE user_id = 1;

UPDATE AppUsers
SET failed_login_attempts =
    failed_login_attempts + 1
WHERE username = 'admin';

UPDATE AppUsers
SET account_status = 'Blocked'
WHERE failed_login_attempts >= 5;

-- ==========================================
-- REQUIRED SQL QUERIES
-- ==========================================

-- SELECT

SELECT first_name,
       last_name,
       phone_number
FROM Contacts;

-- WHERE

SELECT *
FROM Contacts
WHERE city = 'Lahore';

-- ORDER BY

SELECT *
FROM Contacts
ORDER BY first_name ASC;

-- GROUP BY

SELECT city,
       COUNT(*) AS total_contacts
FROM Contacts
GROUP BY city;

-- COUNT

SELECT COUNT(*) AS total_contacts
FROM Contacts;

-- AVG

SELECT AVG(call_duration)
AS average_call_duration
FROM CallLogs;

-- MAX

SELECT MAX(call_duration)
AS longest_call
FROM CallLogs;

-- MIN

SELECT MIN(call_duration)
AS shortest_call
FROM CallLogs;

-- INNER JOIN

SELECT
    c.first_name,
    c.last_name,
    c.phone_number,
    g.group_name
FROM Contacts c
INNER JOIN ContactGroups g
ON c.group_id = g.group_id;

-- LEFT JOIN

SELECT
    u.full_name,
    c.first_name,
    c.last_name,
    c.phone_number
FROM AppUsers u
LEFT JOIN Contacts c
ON u.user_id = c.user_id;

-- CONTACTS WITH CALL LOGS

SELECT
    c.first_name,
    c.phone_number,
    cl.call_type,
    cl.call_duration,
    cl.call_date
FROM Contacts c
INNER JOIN CallLogs cl
ON c.contact_id = cl.contact_id;

-- FAVORITE CONTACTS

SELECT
    u.full_name AS user_name,
    c.first_name,
    c.last_name,
    c.phone_number
FROM Favorites f
INNER JOIN AppUsers u
    ON f.user_id = u.user_id
INNER JOIN Contacts c
    ON f.contact_id = c.contact_id;

    CREATE TABLE UserSessions (
    session_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    login_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    device_name VARCHAR(100),
    
    FOREIGN KEY (user_id)
        REFERENCES AppUsers(user_id)
        ON DELETE CASCADE
);