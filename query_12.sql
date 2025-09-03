WITH last_lesson AS (
    SELECT g.subject_id, MAX(g.date_received) AS last_date
    FROM grades g
    WHERE g.subject_id = 1   -- тут підставляємо ID предмета
    GROUP BY g.subject_id
)
SELECT gr.name AS group_name,
       s.name AS student,
       g.grade,
       g.date_received
FROM grades g
JOIN students s ON g.student_id = s.id
JOIN groups gr ON s.group_id = gr.id
JOIN last_lesson ll ON g.subject_id = ll.subject_id AND g.date_received = ll.last_date
WHERE gr.id = 2;   -- тут підставляємо ID групи
