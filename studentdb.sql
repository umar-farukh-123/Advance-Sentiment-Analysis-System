CREATE DATABASE IF NOT EXISTS studentdb;
USE studentdb;

CREATE TABLE IF NOT EXISTS student_feedback (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_name VARCHAR(50) NOT NULL,
    student_id VARCHAR(20) NOT NULL,
    semester VARCHAR(10),
    department VARCHAR(50),
    teacher_name VARCHAR(50),
    subject VARCHAR(50),
    review TEXT,
    short_review VARCHAR(500),
    sentiment VARCHAR(20),
    sentiment_score FLOAT,
    keywords VARCHAR(255),
    word_count INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
