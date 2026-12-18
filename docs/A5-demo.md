# A5 review and recording guide

[Official brief](https://github.com/bipin-a/aidi-1100-2026/blob/main/Assignments/Assignment5.md) · [Specification](../A5.md)

## Rubric checkpoint

| Area | Evidence | Status |
|---|---|---|
| Specification and decisions · 30% | Spec before implementation, four exact examples, A4 change, SQLite, rebuild policy and image packaging | Documented |
| Verification · 30% | Six ordered values and prediction, malformed inputs, reject reason, duplicate prevention, original route | Seven local tests passed. Container tests pending |
| Implementation · 20% | PLUTO → SQLite → lookup → shared module → saved pipeline → HTTP | Windows HTTP passed. Docker run pending |
| Explanation · 20% | Student shows screen, voice and face in eight minutes or less | Recording pending |

## Before recording

Use PowerShell at the repo root. Keep the [24v2 archive](../docs/EVIDENCE.md) in `data/raw/nyc_pluto_24v2_csv.zip`. Start Docker Desktop. Build ahead of time to save recording time.

```powershell
docker version
uv run --locked python import_lots.py --demo
uv run --locked python -m unittest -v test_serving
docker build -t queens-a5 .
```

## 0:00–2:00 · Show validation and repeatability

Show the schema and validation in import_lots.py. Identify the negative area, rejection reason and matching counts and hashes.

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

Show assignment2.py and A5.md. Compare the saved response and explain why two lots require clarification.

```powershell
$uri = 'http://127.0.0.1:8000/predict'
$body = @{address='40-04 201 Street, Queens, NY 11361'; sale_date='2025-01-02'}
Invoke-RestMethod -Method Post -Uri $uri -ContentType application/json -Body ($body | ConvertTo-Json)
$body.address = '131-03 131 Street'
$body | ConvertTo-Json -Compress | curl.exe -i -H 'Content-Type: application/json' --data-binary '@-' $uri
```

## 5:00–7:40 · Show parity and tests

Show prediction.py, features.py and final/example.json. Trace the six inputs, saved threshold and exact prediction. The second command runs HTTP checks against the live server inside the container.

```powershell
docker exec queens-demo python -m unittest -v test_serving
docker exec -e API_URL=http://127.0.0.1:8000 queens-demo python -m unittest -v test_serving
docker stop queens-demo
```

Use the timing as cues. Explain how a new release would be validated and why an ambiguous lookup must stop.
