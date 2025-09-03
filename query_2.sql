SELECT s.name,
       sub.name AS subject,
       ROUND(AVG(g.grade), 2) AS avg_grade
FROM students s
JOIN grades g ON s.id = g.student_id
JOIN subjects sub ON g.subject_id = sub.id
WHERE sub.id = 1
GROUP BY s.id, sub.name
ORDER BY avg_grade DESC
LIMIT 1;
