SELECT sub.name AS subject,
       t.name AS teacher
FROM subjects sub
JOIN teachers t ON sub.teacher_id = t.id
WHERE t.id = 1;