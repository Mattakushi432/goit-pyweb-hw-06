SELECT s.name,
       gr.name AS group_name,
       sub.name AS subject,
       g.grade,
       g.date_received
FROM grades g
JOIN students s ON g.student_id = s.id
JOIN groups gr ON s.group_id = gr.id
JOIN subjects sub ON g.subject_id = sub.id
WHERE gr.id = 1    -- ID групи
  AND sub.id = 2;  -- ID предмета
