# Troubleshooting

Problems met while building Track Ticket, and what fixed them.

## `docker compose up -d` hangs on "Creating"

**Symptom:** the image downloads and the network and volume are created, but `Container ... Creating` keeps counting up and never finishes.

**Cause (most likely):** the line `./sql/init:/docker-entrypoint-initdb.d` in `docker-compose.yml`. It shares a folder from a Windows path (with spaces in it) with the container. Commenting that line out made the container start in under a second. I found this by testing, and did not confirm why it hangs.

**Fix:** keep the mount disabled while the project is on Windows, and load the SQL files by hand:

```powershell
Get-Content sql\init\01_create_schemas.sql | docker compose exec -T postgres psql -U track_ticket -d track_ticket
```

Re-enable the mount after moving the project into the Linux filesystem (Ubuntu on WSL).

## Disk space disappeared after a failed Docker start

**Symptom:** free space on C: dropped by several GB, even though `docker system df` showed everything at 0 B.

**Cause:** Docker Desktop keeps its data in one virtual disk file that grows but does not shrink by itself.

**Fix:** close Docker Desktop, shut Windows down fully and start it again. The space came back after that.

## `Connection refused` on port 5433

**Symptom:** a Python script fails with `connection to server at "127.0.0.1", port 5433 failed: Connection refused`.

**Cause:** the database container is stopped (for example after `docker compose stop` or a restart).

**Fix:** open Docker Desktop, then run `docker compose up -d` and check with `docker compose ps`.

## `CRLF will be replaced by LF` warning on `git add`

**Symptom:** Git prints this warning for files created on Windows.

**Cause:** `.gitattributes` stores files with LF line endings, and the file on disk has CRLF.

**Fix:** it is only a warning and the files are stored correctly. To avoid it, set VS Code's `files.eol` to `\n`.

## `raw.bookings` is not empty before a test run

**Fix:** empty the tables before generating a fresh batch, because each run starts with empty seats and could otherwise create clashes with an earlier batch:

```powershell
docker compose exec postgres psql -U track_ticket -d track_ticket -c "TRUNCATE raw.bookings, quality.clean_bookings, quality.injection_log;"
```

## `pip install dbt-postgres` fails with "certificate has expired"

**Symptom:** the install stops with `dbt-core-experimental-parser` and `CERTIFICATE_VERIFY_FAILED`.

**Cause (not fully confirmed):** that package downloads a file from GitHub while it installs, and Python rejected the certificate.

**Fix:** point Python at the certificate list from the `certifi` package, for that terminal window only:

```powershell
pip install certifi
$env:SSL_CERT_FILE = (python -c "import certifi; print(certifi.where())")
pip install "dbt-core>=1.12,<1.13" dbt-postgres
```

## `Mount denied ... is inside the WSL distro` (Docker VMM)

**Symptom:** `docker compose up -d` from a project in Ubuntu fails with `Mount denied` and a message about Docker VMM.

**Cause:** Docker Desktop was using the Docker VMM backend, which can only mount folders from Windows drives.

**Fix:** in Docker Desktop settings, set "Choose Virtual Machine Manager (VMM)" to WSL 2, then Apply and restart the engine.

## `The command 'docker' could not be found in this WSL 2 distro`

**Symptom:** `docker compose ...` in an Ubuntu terminal prints this message, even though Docker works in PowerShell. Note that `docker --version` still works there, because a placeholder answers it, so it proves nothing.

**Status:** not solved. Restarting Docker Desktop and running `wsl --shutdown` did not fix it, and this version of Docker Desktop has no per-distro switch. Turning off Resource saver is untested. The project currently runs from the Windows folder.

## Database is empty after changing Docker Desktop settings

**Symptom:** after switching the Docker Desktop backend, `docker compose up -d` printed `Volume ... Created` and the database had no tables.

**Cause (probable):** a new, empty volume was created, so the old one was no longer used.

**Fix:** rebuild the structure by running every file in `sql/init` in order, then run the loader scripts and the two generator scripts again.