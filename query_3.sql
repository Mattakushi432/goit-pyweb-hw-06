SELECT gr.name AS group_name,
       sub.name AS subject,
       ROUND(AVG(g.grade), 2) AS avg_grade
FROM grades g
JOIN students s ON g.student_id = s.id
JOIN groups gr ON s.group_id = gr.id
JOIN subjects sub ON g.subject_id = sub.id
WHERE sub.id = 1
GROUP BY gr.name, sub.name
ORDER BY avg_grade DESC;
