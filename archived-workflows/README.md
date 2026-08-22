# Archived workflows

These were never committed while this project was active. They are kept here,
outside `.github/workflows/`, so GitHub does not run them: `cd.yml` triggers a
Vercel deploy on every push to `main`, pointed at a `web/` directory that no
longer exists in this repo.

`ci.yml` was adapted and is live in JobHunter. `cd.yml` is not wired up
anywhere — deployment is a later phase there, and it needs a container host for
the Python API because Vercel's serverless runtime cannot run WeasyPrint.
