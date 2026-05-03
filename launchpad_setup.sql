-- ============================================================
-- LaunchPad Database Setup
-- Course: CS-GY 6083 | Spring 2026
-- Drop and recreate fresh
-- ============================================================

DROP DATABASE IF EXISTS launchpad_db;
CREATE DATABASE launchpad_db;
USE launchpad_db;

-- ============================================================
-- TABLE 1: USER
-- ============================================================
CREATE TABLE user (
    user_id     INT AUTO_INCREMENT PRIMARY KEY,
    name        VARCHAR(100) NOT NULL,
    email       VARCHAR(150) UNIQUE NOT NULL,
    grad_year   YEAR,
    university  VARCHAR(150),
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================
-- TABLE 2: COMPANY
-- ============================================================
CREATE TABLE company (
    company_id  INT AUTO_INCREMENT PRIMARY KEY,
    name        VARCHAR(150) NOT NULL,
    industry    VARCHAR(100),
    website     VARCHAR(200),
    location    VARCHAR(150)
);

-- ============================================================
-- TABLE 3: JOB_POSTING
-- ============================================================
CREATE TABLE job_posting (
    posting_id  INT AUTO_INCREMENT PRIMARY KEY,
    company_id  INT NOT NULL,
    title       VARCHAR(150) NOT NULL,
    type        ENUM('Full-Time','Internship','Part-Time','Contract') DEFAULT 'Full-Time',
    location    VARCHAR(150),
    deadline    DATE,
    FOREIGN KEY (company_id) REFERENCES company(company_id) ON DELETE CASCADE
);

-- ============================================================
-- TABLE 4: APPLICATION (central table)
-- ============================================================
CREATE TABLE application (
    app_id       INT AUTO_INCREMENT PRIMARY KEY,
    user_id      INT NOT NULL,
    posting_id   INT NOT NULL,
    status       ENUM('Applied','Interview','Offer','Rejected') DEFAULT 'Applied',
    applied_date DATE NOT NULL,
    notes        TEXT,
    FOREIGN KEY (user_id)    REFERENCES user(user_id)        ON DELETE CASCADE,
    FOREIGN KEY (posting_id) REFERENCES job_posting(posting_id) ON DELETE CASCADE
);

-- ============================================================
-- TABLE 5: INTERVIEW
-- ============================================================
CREATE TABLE interview (
    interview_id  INT AUTO_INCREMENT PRIMARY KEY,
    app_id        INT NOT NULL,
    round         INT DEFAULT 1,
    format        ENUM('Phone','Video','On-site','Technical','Behavioral') DEFAULT 'Video',
    scheduled_at  DATETIME,
    feedback      TEXT,
    FOREIGN KEY (app_id) REFERENCES application(app_id) ON DELETE CASCADE
);

-- ============================================================
-- TABLE 6: CONTACT (recruiters / hiring managers)
-- ============================================================
CREATE TABLE contact (
    contact_id  INT AUTO_INCREMENT PRIMARY KEY,
    company_id  INT NOT NULL,
    app_id      INT,
    name        VARCHAR(100) NOT NULL,
    role        VARCHAR(100),
    email       VARCHAR(150),
    linkedin    VARCHAR(200),
    FOREIGN KEY (company_id) REFERENCES company(company_id) ON DELETE CASCADE,
    FOREIGN KEY (app_id)     REFERENCES application(app_id) ON DELETE SET NULL
);

-- ============================================================
-- TABLE 7: STATUS_LOG (trigger table — auto-populated)
-- ============================================================
CREATE TABLE status_log (
    log_id      INT AUTO_INCREMENT PRIMARY KEY,
    app_id      INT NOT NULL,
    old_status  VARCHAR(50),
    new_status  VARCHAR(50),
    changed_at  DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (app_id) REFERENCES application(app_id) ON DELETE CASCADE
);

-- ============================================================
-- TABLE 8: SKILL
-- ============================================================
CREATE TABLE skill (
    skill_id    INT AUTO_INCREMENT PRIMARY KEY,
    posting_id  INT NOT NULL,
    skill_name  VARCHAR(100) NOT NULL,
    level       ENUM('Beginner','Intermediate','Advanced') DEFAULT 'Intermediate',
    FOREIGN KEY (posting_id) REFERENCES job_posting(posting_id) ON DELETE CASCADE
);

-- ============================================================
-- TRIGGER: Auto-log every status change on APPLICATION
-- ============================================================
DELIMITER $$
CREATE TRIGGER trg_status_change
AFTER UPDATE ON application
FOR EACH ROW
BEGIN
    IF OLD.status != NEW.status THEN
        INSERT INTO status_log (app_id, old_status, new_status, changed_at)
        VALUES (NEW.app_id, OLD.status, NEW.status, NOW());
    END IF;
END$$
DELIMITER ;

-- ============================================================
-- VIEW: application_summary
-- Joins application with user, job_posting, company
-- ============================================================
CREATE VIEW application_summary AS
SELECT
    a.app_id,
    u.name          AS candidate,
    c.name          AS company,
    jp.title        AS job_title,
    jp.type         AS job_type,
    a.status,
    a.applied_date,
    a.notes
FROM application a
JOIN user        u  ON a.user_id    = u.user_id
JOIN job_posting jp ON a.posting_id = jp.posting_id
JOIN company     c  ON jp.company_id = c.company_id;

-- ============================================================
-- STORED PROCEDURE: get_applications_by_status
-- Returns all applications matching a given status
-- ============================================================
DELIMITER $$
CREATE PROCEDURE get_applications_by_status(IN p_status VARCHAR(50))
BEGIN
    SELECT
        a.app_id,
        u.name      AS candidate,
        c.name      AS company,
        jp.title    AS job_title,
        a.status,
        a.applied_date
    FROM application a
    JOIN user        u  ON a.user_id    = u.user_id
    JOIN job_posting jp ON a.posting_id = jp.posting_id
    JOIN company     c  ON jp.company_id = c.company_id
    WHERE a.status = p_status;
END$$
DELIMITER ;

-- ============================================================
-- FUNCTION: count_interviews
-- Returns number of interview rounds for a given app_id
-- ============================================================
DELIMITER $$
CREATE FUNCTION count_interviews(p_app_id INT)
RETURNS INT
DETERMINISTIC
BEGIN
    DECLARE total INT;
    SELECT COUNT(*) INTO total
    FROM interview
    WHERE app_id = p_app_id;
    RETURN total;
END$$
DELIMITER ;

-- ============================================================
-- SAMPLE DATA
-- ============================================================

INSERT INTO user (name, email, grad_year, university) VALUES
('Candidate A', 'candidate.a@nyu.edu', 2026, 'NYU Tandon'),
('Candidate B', 'candidate.b@nyu.edu', 2027, 'NYU Tandon'),
('Candidate C', 'candidate.c@columbia.edu', 2026, 'Columbia University');

INSERT INTO company (name, industry, website, location) VALUES
('TechCorp', 'Software', 'https://techcorp.com', 'New York, NY'),
('DataWorks', 'Data Analytics', 'https://dataworks.com', 'San Francisco, CA'),
('CloudBase', 'Cloud Computing', 'https://cloudbase.io', 'Remote'),
('FinTech Inc', 'Financial Technology', 'https://fintechinc.com', 'New York, NY');

INSERT INTO job_posting (company_id, title, type, location, deadline) VALUES
(1, 'Software Engineer Intern', 'Internship', 'New York, NY', '2026-05-15'),
(1, 'Product Manager', 'Full-Time', 'New York, NY', '2026-06-01'),
(2, 'Data Analyst Intern', 'Internship', 'San Francisco, CA', '2026-05-20'),
(3, 'Backend Engineer', 'Full-Time', 'Remote', '2026-05-30'),
(4, 'APM Intern', 'Internship', 'New York, NY', '2026-05-10');

INSERT INTO application (user_id, posting_id, status, applied_date, notes) VALUES
(1, 1, 'Interview',  '2026-04-01', 'Referred by alumni contact'),
(1, 2, 'Applied',    '2026-04-05', 'Cold application via LinkedIn'),
(2, 3, 'Offer',      '2026-03-20', 'Got offer, deciding by May 1'),
(2, 5, 'Rejected',   '2026-04-10', 'Received rejection email'),
(3, 4, 'Applied',    '2026-04-15', 'Applied through job board'),
(1, 5, 'Interview',  '2026-04-12', 'Second round scheduled');

INSERT INTO interview (app_id, round, format, scheduled_at, feedback) VALUES
(1, 1, 'Phone',      '2026-04-08 10:00:00', 'Good initial screen'),
(1, 2, 'Technical',  '2026-04-15 14:00:00', 'Strong problem solving shown'),
(3, 1, 'Video',      '2026-03-25 11:00:00', 'Excellent culture fit'),
(3, 2, 'On-site',    '2026-04-01 09:00:00', 'Team loved the candidate'),
(6, 1, 'Behavioral', '2026-04-18 15:00:00', 'Solid answers, moving forward');

INSERT INTO contact (company_id, app_id, name, role, email, linkedin) VALUES
(1, 1, 'Alex Rivera',   'Technical Recruiter', 'arivera@techcorp.com',  'linkedin.com/in/alexrivera'),
(2, 3, 'Jordan Lee',    'Hiring Manager',       'jlee@dataworks.com',    'linkedin.com/in/jordanlee'),
(4, NULL, 'Sam Patel',  'HR Coordinator',       'spatel@fintechinc.com', 'linkedin.com/in/sampatel');

INSERT INTO skill (posting_id, skill_name, level) VALUES
(1, 'Python',       'Intermediate'),
(1, 'SQL',          'Intermediate'),
(2, 'Product Strategy', 'Advanced'),
(2, 'Data Analysis','Intermediate'),
(3, 'Excel',        'Advanced'),
(3, 'SQL',          'Beginner'),
(4, 'Go',           'Intermediate'),
(4, 'Docker',       'Intermediate'),
(5, 'Product Thinking', 'Advanced');

-- ============================================================
-- SECOND VIEW: interview_summary
-- Joins interviews with candidate, company, job info
-- ============================================================
CREATE VIEW interview_summary AS
SELECT
    i.interview_id,
    u.name          AS candidate,
    c.name          AS company,
    jp.title        AS job_title,
    i.round,
    i.format,
    i.scheduled_at,
    i.feedback,
    a.status        AS application_status
FROM interview i
JOIN application a  ON i.app_id     = a.app_id
JOIN user        u  ON a.user_id    = u.user_id
JOIN job_posting jp ON a.posting_id = jp.posting_id
JOIN company     c  ON jp.company_id = c.company_id;

-- ============================================================
-- SECOND STORED PROCEDURE: get_candidate_stats
-- Returns all applications for a candidate + interview count
-- Uses the count_interviews FUNCTION internally
-- ============================================================
DELIMITER $$
CREATE PROCEDURE get_candidate_stats(IN p_user_id INT)
BEGIN
    SELECT
        a.app_id,
        c.name                          AS company,
        jp.title                        AS job_title,
        a.status,
        a.applied_date,
        count_interviews(a.app_id)      AS interview_rounds
    FROM application a
    JOIN job_posting jp ON a.posting_id  = jp.posting_id
    JOIN company     c  ON jp.company_id = c.company_id
    WHERE a.user_id = p_user_id
    ORDER BY a.applied_date DESC;
END$$
DELIMITER ;

-- ============================================================
-- SECOND TRIGGER: trg_prevent_duplicate_application
-- Fires BEFORE INSERT on application
-- Prevents same user applying to same posting twice
-- ============================================================
DELIMITER $$
CREATE TRIGGER trg_prevent_duplicate_application
BEFORE INSERT ON application
FOR EACH ROW
BEGIN
    DECLARE existing_count INT;
    SELECT COUNT(*) INTO existing_count
    FROM application
    WHERE user_id = NEW.user_id
      AND posting_id = NEW.posting_id;
    IF existing_count > 0 THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Duplicate application: this candidate already applied to this posting.';
    END IF;
END$$
DELIMITER ;
