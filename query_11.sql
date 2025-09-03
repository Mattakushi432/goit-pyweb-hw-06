SELECT s.name AS student,
       t.name AS teacher,
       ROUND(AVG(g.grade), 2) AS avg_grade
FROM grades g
JOIN subjects sub ON g.subject_id = sub.id
JOIN teachers t ON sub.teacher_id = t.id
JOIN students s ON g.student_id = s.id
WHERE s.id = 1      -- тут підставляємо ID студента
  AND t.id = 2      -- тут підставляємо ID викладача
GROUP BY s.name, t.name;
