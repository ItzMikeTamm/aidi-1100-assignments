"""Build the demo image and check a disposable container from the host and inside."""
import json
import subprocess
import time
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

IMAGE = "queens-a5"
LOG = Path("data/derived/docker-check.txt")


def record(line):
    print(line, flush=True)
    with LOG.open("a", encoding="utf8") as stream:
        print(line, file=stream)


def docker(*args):
    record("docker " + " ".join(args))
    process = subprocess.Popen(["docker", *args], stdout=subprocess.PIPE,
                               stderr=subprocess.STDOUT, text=True, errors="replace")
    lines = []
    for line in process.stdout:
        record(line.rstrip())
        lines.append(line)
    if process.wait():
        raise RuntimeError(f"Docker {args[0]} failed. See {LOG}")
    return "".join(lines).strip()


def check_http(base):
    for _ in range(60):
        try:
            with urlopen(base + "/add?a=4&b=5", timeout=2) as response:
                if json.load(response) != {"sum": 9}:
                    raise ValueError("Unexpected /add result")
            break
        except (URLError, OSError):
            time.sleep(1)
    else:
        raise TimeoutError("Container did not become ready")
    # Read the exact request and response bodies from the approved spec.
    cases = [line for line in Path("A5.md").read_text(encoding="utf8").splitlines()
             if line.startswith("| ") and '"sale_date"' in line]
    if len(cases) != 4:
        raise ValueError("Expected four specification examples")
    for line in cases:
        _, body, status, expected, _ = line.split(chr(96))
        request = Request(base + "/predict", body.encode(), {"Content-Type": "application/json"})
        try:
            response = urlopen(request, timeout=30)
        except HTTPError as error:
            response = error
        with response:
            observed = json.load(response)
            record(f"POST /predict {response.status} {observed}")
            if response.status != int(status.strip(" |")) or observed != json.loads(expected):
                raise ValueError(f"Acceptance mismatch for {body}")


def main():
    LOG.parent.mkdir(parents=True, exist_ok=True)
    LOG.write_text("", encoding="utf8")
    docker("version", "--format", "{{.Server.Version}}")
    docker("build", "-t", IMAGE, ".")
    container = docker("run", "-d", "--rm", "-p", "127.0.0.1::8000", IMAGE).splitlines()[-1]
    try:
        port = docker("port", container, "8000/tcp")
        check_http("http://" + port)
        docker("exec", container, "python", "-m", "unittest", "-v", "test_serving")
        docker("exec", "-e", "API_URL=http://127.0.0.1:8000", container,
               "python", "-m", "unittest", "-v", "test_serving")
    finally:
        docker("stop", container)
    record("PASS: four host requests and both container test suites")


if __name__ == "__main__":
    main()
