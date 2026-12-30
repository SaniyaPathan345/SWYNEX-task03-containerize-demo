# 🐳 Delivery Pipeline Demo: Containerized

**Swynex DevOps Internship · Task 03: Containerize demo**
*Simulated practice project. All data is fictional.*

👩‍💻 **Prepared by: Saniya Pathan** ([@SaniyaPathan345](https://github.com/SaniyaPathan345))

![Python](https://img.shields.io/badge/Python-3.13-2563eb?logo=python&logoColor=white)
![Docker](https://img.shields.io/badge/Container-Docker-2496ed?logo=docker&logoColor=white)
![GitHub Actions](https://img.shields.io/badge/CI-GitHub_Actions-0f1b33?logo=githubactions&logoColor=white)

📄 **[Read the project report (PDF)](docs/Task-03-Containerize-Demo-Report.pdf)**

---

## 🎯 What I built

A small web dashboard for pipeline runs, packaged with Docker. It builds on my
[Task 02 CI project](https://github.com/SaniyaPathan345/SWYNEX-task02-ci-tests):
the same validator checks the data before the app starts.

![Four gates: lint, test, data, Docker](docs/pipeline.png)

## 🖥️ Dashboard

![Dashboard screenshot from a local run](docs/dashboard.png)

*Screenshot from a local run. The dashboard has live search and status filter buttons.*

## ▶️ Run it

```bash
docker build -t pipeline-demo .
docker run --rm -p 8000:8000 pipeline-demo
```

Dashboard: http://localhost:8000 · Health: http://localhost:8000/health

## ⚙️ Environment configuration

| Variable | Default | Purpose |
|---|---|---|
| `PORT` | `8000` | Port the app listens on inside the container |
| `DATA_FILE` | `data/original/practice-data.csv` | CSV checked and shown at startup |

```bash
docker run --rm -e PORT=9000 -p 9000:9000 pipeline-demo
```
You can also copy `.env.example` to `.env` and use `--env-file .env`.

## 🔄 Original to output workflow

| Step | Input | Action | Output |
|---|---|---|---|
| 1 | `data/original/practice-data.csv` (supplied, synthetic) | Kept unchanged | 24 records, 5 fields |
| 2 | Task 02 `validate.py` | Reused as startup check | Bad data is refused |
| 3 | Code + data | `docker build` | `pipeline-demo` image |
| 4 | Image | `docker run` | Dashboard and `/health` |

## 🔒 Container checks

| Case | Expected |
|---|---|
| User inside container | not root (uid other than 0) |
| Start with `PORT=9000` | `/health` answers on port 9000 |
| Normal start | 24 records loaded |

Evidence: the logs of the Docker gate in the Actions tab.
The Docker gate in GitHub Actions also checks the user and the port setting.

## 🧠 Decisions

- `python:3.13-slim` keeps the image small
- The container runs as a non-root user
- A health check shows whether the app is responding
- `.dockerignore` lets in only the source code and one data file

## ✅ Validation evidence (local run)

"PASS" means the observed result matched the expected one.

| ID | Case | Expected | Observed | Result | Log |
|---|---|---|---|---|---|
| T01 | Normal input | exit code 0 | exit code 0 | ✅ PASS | [log](evidence/T01.log) |
| T02 | Missing or empty input | exit code 2 | exit code 2 | ✅ PASS | [log](evidence/T02.log) |
| T03 | Constraint violation | exit code 1 | exit code 1 | ✅ PASS | [log](evidence/T03.log) |
| T04 | Missing value in a record | exit code 1 | exit code 1 | ✅ PASS | [log](evidence/T04.log) |
| T05 | Lint gate blocks an unused import | exit code 1 | exit code 1 | ✅ PASS | [log](evidence/T05.log) |
| T06 | Test gate blocks a failing test | exit code 1 | exit code 1 | ✅ PASS | [log](evidence/T06.log) |
| T07 | Lint gate on project code | exit code 0 | exit code 0 | ✅ PASS | [log](evidence/T07.log) |
| T08 | Full test suite | exit code 0 | exit code 0 | ✅ PASS | [log](evidence/T08.log) |

The Docker build, container start and health check run in the **Docker gate** on
GitHub Actions. See the [Actions tab](../../actions).

## 📁 Project structure

```
Dockerfile                 container definition
.github/workflows/ci.yml   lint, test, data and Docker gates
src/app.py                 dashboard
src/validate.py            data gate (from Task 02)
tests/                     automated tests
data/                      supplied files and synthetic bad inputs
evidence/                  logs and results
docs/                      PDF report and diagram
```

## ⚠️ Assumptions and limitations

- Allowed stage, status and version values are my assumption from the practice data.
- Data is built into the image, so a data change needs a rebuild.
- Demo server only: no login, HTTPS or deployment.
