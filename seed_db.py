import random
from faker import Faker
import psycopg2
from psycopg2 import OperationalError
import os
import time
import platform

fake = Faker()


DATABASE_URL = os.getenv("DATABASE_URL")

DB_SETTINGS = {
    "dbname": os.getenv("POSTGRES_DB", "hw6"),
    "user": os.getenv("POSTGRES_USER", "postgres"),
    "password": os.getenv("POSTGRES_PASSWORD", "postgres"),
    "host": os.getenv("POSTGRES_HOST", "127.0.0.1"),
    "port": os.getenv("POSTGRES_PORT", "5432"),
    "connect_timeout": int(os.getenv("POSTGRES_CONNECT_TIMEOUT", "5")),
}

RETRY_SECONDS = int(os.getenv("DB_RETRY_SECONDS", "15"))
SLEEP_BETWEEN = int(os.getenv("DB_RETRY_INTERVAL", "2"))

host_info = DB_SETTINGS.get("host") if not DATABASE_URL else "<from DATABASE_URL>"
print(
    f"Connecting to PostgreSQL at {host_info}:{DB_SETTINGS['port']} db='{DB_SETTINGS['dbname']}' as user='{DB_SETTINGS['user']}'.\n"
    f"Will retry for up to {RETRY_SECONDS}s (every {SLEEP_BETWEEN}s). Press Ctrl+C to cancel."
)

should_try_docker_host = False
if not DATABASE_URL:
    h = (DB_SETTINGS.get("host") or "").lower()
    if h in {"127.0.0.1", "localhost"} and platform.system() in {"Windows", "Darwin"}:
        should_try_docker_host = True

start = time.time()
conn = None
last_err = None
attempt = 0
switched_host = False
try:
    while time.time() - start < RETRY_SECONDS:
        attempt += 1
        try:
            if DATABASE_URL:
                conn = psycopg2.connect(DATABASE_URL)
            else:
                conn = psycopg2.connect(**DB_SETTINGS)
            break
        except OperationalError as e:
            last_err = e
            remaining = max(0, RETRY_SECONDS - int(time.time() - start))
            err_msg = str(e).split("\n")[0]
            print(f"Attempt {attempt}: connection failed ({err_msg}). Retry in {SLEEP_BETWEEN}s (remaining ~{remaining}s)...")

            if (not DATABASE_URL) and should_try_docker_host and (not switched_host) and attempt == 1:
                DB_SETTINGS["host"] = "host.docker.internal"
                switched_host = True
                print("Hint: Switching to host.docker.internal for subsequent attempts (Docker on Windows/Mac).")

            time.sleep(SLEEP_BETWEEN)
        except Exception as e:
            last_err = e
            break
except KeyboardInterrupt:
    raise SystemExit("Interrupted by user during database connection attempts. Exiting.")

if conn is None:
    tried_host = "<from DATABASE_URL>" if DATABASE_URL else DB_SETTINGS['host']
    details = (
        f"Could not connect to PostgreSQL after {RETRY_SECONDS}s.\n"
        f"Tried host={tried_host} port={DB_SETTINGS['port']} dbname={DB_SETTINGS['dbname']} user={DB_SETTINGS['user']}.\n"
        f"Used connect_timeout={DB_SETTINGS.get('connect_timeout')}s for each attempt.\n"
        "Make sure PostgreSQL is running and accessible. You can override settings via env vars: "
        "DATABASE_URL, POSTGRES_HOST, POSTGRES_PORT, POSTGRES_DB, POSTGRES_USER, POSTGRES_PASSWORD, POSTGRES_CONNECT_TIMEOUT, DB_RETRY_SECONDS, DB_RETRY_INTERVAL.\n"
        "Tips:\n"
        " - If your DB runs in Docker on Windows/Mac, try POSTGRES_HOST=host.docker.internal (this script will auto-try it after first failure).\n"
        " - Start a local container: docker run --name hw6-db -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=hw6 -p 5432:5432 -d postgres:16\n"
        " - Or point to external DB: set POSTGRES_HOST, POSTGRES_PORT accordingly, or supply a full DATABASE_URL.\n"
    )
    raise SystemExit(f"Connection failed: {last_err}\n\n{details}")

cur = conn.cursor()
try:
    cur.execute("SELECT 1 FROM groups LIMIT 1;")
    cur.execute("SELECT 1 FROM teachers LIMIT 1;")
    cur.execute("SELECT 1 FROM subjects LIMIT 1;")
    cur.execute("SELECT 1 FROM students LIMIT 1;")
    cur.execute("SELECT 1 FROM grades LIMIT 1;")
except Exception:
    cur.close()
    with conn.cursor() as c2:
        sql_path = os.path.join(os.path.dirname(__file__), "create_db.sql")
        with open(sql_path, "r", encoding="utf-8") as f:
            c2.execute(f.read())
    conn.commit()
    cur = conn.cursor()

cur.execute("TRUNCATE grades, students, groups, subjects, teachers RESTART IDENTITY CASCADE;")

groups = ["Group A", "Group B", "Group C"]
for group in groups:
    cur.execute("INSERT INTO groups (name) VALUES (%s);", (group,))

teachers = [fake.name() for _ in range(random.randint(3, 5))]
for teacher in teachers:
    cur.execute("INSERT INTO teachers (name) VALUES (%s);", (teacher,))

sybjects_list = ["Math", "Physics", "Informatics", "Chemistry", "English", "Biology", "Philosophy"]
subjects = random.sample(sybjects_list, random.randint(5, 8))
for subject in subjects:
    teacher_id = random.randint(1, len(teachers))
    cur.execute("INSERT INTO subjects (name, teacher_id) VALUES (%s, %s);", (subject, teacher_id))

students = [fake.name() for _ in range(random.randint(30, 50))]
for student in students:
    group_id = random.randint(1, len(groups))
    cur.execute("INSERT INTO students (name, group_id) VALUES (%s, %s);", (student, group_id))

cur.execute("SELECT id FROM students;")
students_ids = [row[0] for row in cur.fetchall()]
cur.execute("SELECT id FROM subjects;")
subjects_ids = [row[0] for row in cur.fetchall()]

for student_id in students_ids:
    for subject_id in subjects_ids:
        for _ in range(random.randint(5, 20)):
            grade = random.randint(1, 12)
            date_received = Faker().date_between(start_date='-1y', end_date='today')
            cur.execute(
                "INSERT INTO grades (student_id, subject_id, grade, date_received) VALUES (%s, %s, %s, %s);",
                (student_id, subject_id, grade, date_received)
            )

conn.commit()
cur.close()
conn.close()

print("Database seeded successfully.")
