# A5 review and recording guide

[Official brief](https://github.com/bipin-a/aidi-1100-2026/blob/main/Assignments/Assignment5.md) · [Specification](../A5.md)

## Rubric audit

| Area | Evidence | Status |
|---|---|---|
| Specification and decisions · 30% | Spec before implementation, four exact examples, A4 change, SQLite, rebuild policy and image packaging | Documented |
| Verification · 30% | Six ordered values and prediction, malformed inputs, reject reason, duplicate prevention, original route | Seven tests passed locally and in both container modes |
| Implementation · 20% | PLUTO → SQLite → lookup → shared module → saved pipeline → HTTP | Docker build, run and all four host requests passed |
| Explanation · 20% | Student shows screen, voice and face in eight minutes or less | Recording pending |

### Evidence by part

- Part 1 — [A5.md](../A5.md) committed at 35cbaca before implementation. Four exact request and response pairs, exclusions, date scope and A4 feature change.
- Part 2 — [import_lots.py](../import_lots.py) validates the schema and writes rejects with reasons. Identical rebuild hashes, 323,917 unique BBLs, 777 source rejects and one injected reject. New releases require compatibility checks.
- Parts 3–4 — [prediction.py](../prediction.py) reads indexed SQLite, calls the shared feature module and uses metadata order. [assignment2.py](../assignment2.py) keeps /add. Local HTTP returned the exact 200, 404, 409 and 422 bodies in the spec.
- Part 5 — [test_serving.py](../test_serving.py) checks six exact values, prediction, missing year, API contract and repeat imports. [Docker checker](../check_docker.py) also compares live host responses directly with A5.md.

### Docker evidence

- [Selected output from the successful run](A5-docker.txt) shows the build command, container, four host responses and two passing seven-test suites.
- The checker used a temporary loopback port and stopped the container. The recording uses port 8000 for convenience.
- Starlette warned about future TestClient changes. The locked environment passed both TestClient and live HTTP checks.

## Before recording

Open PowerShell in the course repository. Keep the [24v2 archive](../docs/EVIDENCE.md) in `data/raw/nyc_pluto_24v2_csv.zip`. Start Docker Desktop. The verified image is ready. Use the setup commands below only if rebuilding before recording.

```powershell
Set-Location "$env:USERPROFILE\AIDI-1100\aidi-1100-assignments"
docker version
uv run --locked python import_lots.py --demo
uv run --locked python -m unittest -v test_serving
python check_docker.py
```

The checker runs `docker build -t queens-a5 .`, uses a temporary local port and stops its own container. Confirm the last line in `data/derived/docker-check.txt` says PASS. Keep the image for recording.

## 0:00–2:00 · Show validation and repeatability

From the course repo, show A5.md and import_lots.py. Point out the BBL key, the rejected negative lot area and the identical hashes. Expect 323,917 accepted and 778 rejected including DEMO.

```powershell
uv run --locked python import_lots.py --demo
Select-String -Path data/derived/queens.rejects.csv -Pattern '^DEMO,'
Get-FileHash data/derived/queens.sqlite
uv run --locked python import_lots.py --demo
Get-FileHash data/derived/queens.sqlite
```

## 2:00–3:00 · Start the container

Show Dockerfile and explain the bundled clean SQLite file and model. Wait until the logs report startup complete.

```powershell
docker run -d --rm --name queens-demo -p 127.0.0.1:8000:8000 queens-a5
docker logs queens-demo
```

## 3:00–5:00 · Show HTTP results

Show assignment2.py and A5.md. Expect class 1, probability about 0.83465 and BBL 4062030042. The second request gives 409 because the street occurs in two ZIPs.

```powershell
$uri = 'http://127.0.0.1:8000/predict'
$body = @{address='40-04 201 Street, Queens, NY 11361'; sale_date='2025-01-02'}
Invoke-RestMethod -Method Post -Uri $uri -ContentType application/json -Body ($body | ConvertTo-Json)
$body.address = '131-03 131 Street'
$body | ConvertTo-Json -Compress | curl.exe -i -H 'Content-Type: application/json' --data-binary '@-' $uri
```

## 5:00–7:40 · Show parity and tests

Show prediction.py, features.py and final/example.json. Explain why average area per unit was dropped after A4. Trace the six inputs, saved threshold and exact prediction. The second command runs HTTP checks against the live server inside the container.

```powershell
docker exec queens-demo python -m unittest -v test_serving
docker exec -e API_URL=http://127.0.0.1:8000 queens-demo python -m unittest -v test_serving
docker stop queens-demo
```

Use the timing as cues. Explain how a new release would be validated and why an ambiguous lookup must stop.
