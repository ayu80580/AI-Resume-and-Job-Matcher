-- Database initialization script for AI Resume Job Matcher

CREATE DATABASE IF NOT EXISTS resume_matcher CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE resume_matcher;

-- Match results table
CREATE TABLE IF NOT EXISTS match_results (
    id INT AUTO_INCREMENT PRIMARY KEY,
    resume_filename VARCHAR(255) NOT NULL,
    job_description_filename VARCHAR(255),
    match_score FLOAT NOT NULL,
    matched_skills JSON,
    missing_skills JSON,
    resume_skills JSON,
    job_skills JSON,
    details JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_created_at (created_at),
    INDEX idx_match_score (match_score)
);

-- Create a user for the application (optional, for production)
-- CREATE USER IF NOT EXISTS 'app_user'@'%' IDENTIFIED BY 'secure_password';
-- GRANT SELECT, INSERT, UPDATE ON resume_matcher.* TO 'app_user'@'%';
-- FLUSH PRIVILEGES;