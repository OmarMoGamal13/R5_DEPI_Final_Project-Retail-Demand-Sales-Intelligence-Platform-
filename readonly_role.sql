-- Optional but recommended: run once in the Neon SQL Editor (as the owner) to create a read-only user for the notebook.
-- Replace the password with a long random one, then build the notebook's DB_URL from this user.
CREATE ROLE notebook_ro WITH LOGIN PASSWORD 'CHANGE_ME_long_random_password';
GRANT CONNECT ON DATABASE neondb TO notebook_ro;   -- use your database name if it is not neondb
GRANT USAGE ON SCHEMA public TO notebook_ro;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO notebook_ro;
