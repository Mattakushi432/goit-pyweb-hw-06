SELECT DISTINCT sub.name AS subject,
       s.name AS student
FROM grades g
JOIN subjects sub ON g.subject_id = sub.id
JOIN students s ON g.student_id = s.id
WHERE s.id = 1;   -- ID студента
