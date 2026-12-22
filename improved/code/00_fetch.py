"""Download the five public files of the publisher's deposit at one fixed revision and check their sha256.
Usage: python3 00_fetch.py <inputs folder>. The OEWS file is fetched by hand (README, section Data)."""
import hashlib, pathlib, sys, urllib.request

BASE = "https://huggingface.co/datasets/Anthropic/EconomicIndex/resolve/f2c8dc763ffb71835f6d1a05b76cd4e67351c2a9/"
FILES = {
    "aei/aei_raw_claude_ai_2025-11-13_to_2025-11-20.csv": ("release_2026_01_15/data/intermediate/aei_raw_claude_ai_2025-11-13_to_2025-11-20.csv", "70dc16780061b84d3f34ddf7fe5c978d65c99a5ef58afd78f9315f886a6a5873"),
    "aei/aei_raw_1p_api_2025-11-13_to_2025-11-20.csv": ("release_2026_01_15/data/intermediate/aei_raw_1p_api_2025-11-13_to_2025-11-20.csv", "432f8d14348ba384dd9c659fa7fdc85754cbae3b5a480c14a344ac4823d0e861"),
    "timeshare/robot_exposure_tasks.csv": ("robot_exposure/robot_exposure_tasks.csv", "28b17551a913fd0d0bad1deb0d1c83584d9a936270e6e545eefb3a8aee081586"),
    "onet/onet_task_statements_20_1.csv": ("release_2025_09_15/data/intermediate/onet_task_statements.csv", "88427f8d2a9f37a7c08b5420c6c66a01cdae6467b716bbbd31989128504b8ebb"),
    "onet/task_matches.csv": ("labor_market_impacts/2026_12/task_matches.csv", "7e40e047f7f5539c87893b2c7a9fa7dd731c80339aa7f69d3091211663c6c2b7"),
}
root = pathlib.Path(sys.argv[1])
for local, (remote, sha) in FILES.items():
    p = root / local
    p.parent.mkdir(parents=True, exist_ok=True)
    if not p.exists():
        urllib.request.urlretrieve(BASE + remote, p)
    got = hashlib.sha256(p.read_bytes()).hexdigest()
    print("ok " if got == sha else "DIFFERENT ", local)
    if got != sha:
        sys.exit(1)
