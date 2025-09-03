SELECT DISTINCT sub.name AS subject,
       s.name AS student,
       t.name AS teacher
FROM grades g
JOIN subjects sub ON g.subject_id = sub.id
JOIN teachers t ON sub.teacher_id = t.id
JOIN students s ON g.student_id = s.id
WHERE s.id = 1   -- ID студента
  AND t.id = 2;  -- ID викладача
