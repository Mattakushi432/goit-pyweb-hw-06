SELECT s.name,
       gr.name AS group_name
FROM students s
JOIN groups gr ON s.group_id = gr.id
WHERE gr.id = 1;
