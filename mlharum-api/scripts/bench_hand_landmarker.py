"""Compare MediaPipe Hand Landmarker speed and results on CPU and GPU.

    venv/bin/python scripts/bench_hand_landmarker.py PHOTO_OR_FOLDER [...]

Run from mlharum-api/. Reads photos and the model only: no database, no running
API, nothing written. Takes about --seconds per mode (default 15).

Each mode runs in its own process, because a failed GPU start can abort Python.
The modes run one after the other so they do not compete for the processor.
"""
import argparse
import json
import os
import re
import statistics
import subprocess
import sys
import time

# Same landmarks and thresholds as services/mediapipe_service.py.
INDEX_MCP, PINKY_MCP = 5, 17
MIN_CONFIDENCE = 0.7
WARMUP = 5
START_ALLOWANCE = 25  # extra seconds for startup before a mode is stopped
EXTENSIONS = (".jpg", ".jpeg", ".png")
SOFTWARE_RENDERERS = ("llvmpipe", "softpipe", "swiftshader", "swrast")


def find_photos(paths, limit):
    found = []
    for path in paths:
        if os.path.isdir(path):
            for root, _, names in os.walk(path):
                found += [os.path.join(root, n) for n in names if n.lower().endswith(EXTENSIONS)]
        elif os.path.isfile(path):
            found.append(path)
        else:
            sys.exit(f"Not found: {path}")
    return sorted(set(found))[:limit]


def run_worker(mode, model, seconds, photos):
    """Child process: time detect() and print one JSON line."""
    import cv2
    import mediapipe as mp
    from mediapipe.tasks import python
    from mediapipe.tasks.python import vision

    delegate = getattr(python.BaseOptions.Delegate, mode.upper())
    started = time.perf_counter()
    detector = vision.HandLandmarker.create_from_options(vision.HandLandmarkerOptions(
        base_options=python.BaseOptions(model_asset_path=model, delegate=delegate),
        num_hands=1,
        min_hand_detection_confidence=MIN_CONFIDENCE,
        min_hand_presence_confidence=MIN_CONFIDENCE,
    ))
    startup_ms = (time.perf_counter() - started) * 1000

    images = []
    for path in photos:
        bgr = cv2.imread(path)
        if bgr is None:
            continue
        # The GPU path needs four channels; the CPU path matches the API.
        if mode == "gpu":
            data, fmt = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGBA), mp.ImageFormat.SRGBA
        else:
            data, fmt = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB), mp.ImageFormat.SRGB
        images.append((path, data, fmt))
    if not images:
        raise SystemExit("No readable photos")

    def detect(data, fmt):
        # A new mp.Image each time, as in the API, so the GPU upload is counted.
        start = time.perf_counter()
        result = detector.detect(mp.Image(image_format=fmt, data=data))
        return result, (time.perf_counter() - start) * 1000

    warmup_end = time.perf_counter() + seconds / 3
    for i in range(WARMUP):
        detect(*images[i % len(images)][1:])
        if time.perf_counter() > warmup_end:
            break

    times = {path: [] for path, _, _ in images}
    spans = {}
    deadline = time.perf_counter() + seconds
    rounds = 0
    while rounds == 0 or time.perf_counter() < deadline:
        for path, data, fmt in images:
            result, ms = detect(data, fmt)
            times[path].append(ms)
            if rounds == 0:
                spans[path] = None
                if result.hand_landmarks:
                    a, b = (result.hand_landmarks[0][i] for i in (INDEX_MCP, PINKY_MCP))
                    h, w = data.shape[:2]
                    spans[path] = (((a.x - b.x) * w) ** 2 + ((a.y - b.y) * h) ** 2) ** 0.5
        rounds += 1
    print("RESULT " + json.dumps({"startup_ms": startup_ms, "times": times, "spans": spans}), flush=True)
    # Skip destructors: GPU teardown can crash after the results are already out.
    sys.stdout.flush()
    os._exit(0)


def run_mode(mode, args, photos):
    """Returns (result or None, log text)."""
    command = [sys.executable, os.path.abspath(__file__), "--worker", mode,
               "--model", args.model, "--seconds", str(args.seconds), *photos]
    try:
        done = subprocess.run(command, capture_output=True, text=True, timeout=args.seconds + START_ALLOWANCE)
    except subprocess.TimeoutExpired as e:
        log = (e.stderr or b"").decode(errors="replace")
        return None, log + "\nStopped: too slow or stuck."
    for line in done.stdout.splitlines():
        if line.startswith("RESULT "):
            return json.loads(line[7:]), done.stderr
    return None, done.stderr + f"\n(exit code {done.returncode})"


def summarize(mode, result):
    with_hand = [t for p, ts in result["times"].items() if result["spans"][p] for t in ts]
    without = [t for p, ts in result["times"].items() if not result["spans"][p] for t in ts]
    print(f"\n{mode.upper()}  (startup {result['startup_ms']:.0f} ms)")
    for label, ts in (("hand found", with_hand), ("no hand", without)):
        if ts:
            p95 = sorted(ts)[min(len(ts) - 1, int(len(ts) * 0.95))]
            print(f"  {label:<11} median {statistics.median(ts):6.1f} ms   p95 {p95:6.1f} ms   ({len(ts)} runs)")
    return statistics.median(with_hand) if with_hand else None


def main():
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("photos", nargs="+", help="photos or folders; use photos that show an open hand")
    parser.add_argument("--model", default=os.path.join(here, "weights", "hand_landmarker.task"))
    parser.add_argument("--seconds", type=float, default=15, help="timing length per mode")
    parser.add_argument("--limit", type=int, default=20, help="use at most this many photos")
    parser.add_argument("--worker", choices=("cpu", "gpu"), help=argparse.SUPPRESS)
    args = parser.parse_args()

    if args.worker:
        run_worker(args.worker, args.model, args.seconds, args.photos)
        return

    if not os.path.isfile(args.model):
        sys.exit(f"Model not found: {args.model}")
    photos = find_photos(args.photos, args.limit)
    if not photos:
        sys.exit("No photos found")
    print(f"{len(photos)} photos, about {args.seconds:.0f} s per mode")

    cpu, cpu_log = run_mode("cpu", args, photos)
    if cpu is None:
        sys.exit("CPU run failed:\n" + cpu_log[-2000:])
    cpu_ms = summarize("cpu", cpu)

    gpu, gpu_log = run_mode("gpu", args, photos)
    # "GPU" can silently mean a software renderer or a different graphics chip.
    renderer = re.search(r"renderer: ([^\n]+)", gpu_log)
    name = renderer.group(1).strip() if renderer else "unknown (not in the log)"
    if gpu is None:
        print(f"\nGPU  did not finish on this machine.\n  renderer    {name}\n  End of its log:\n" + gpu_log[-1500:])
        sys.exit(1)
    gpu_ms = summarize("gpu", gpu)

    print(f"  renderer    {name}")
    if any(s in name.lower() for s in SOFTWARE_RENDERERS):
        print("  WARNING: this is software rendering on the CPU, not a real GPU run.")

    print("\nCOMPARISON")
    if cpu_ms and gpu_ms:
        print(f"  speed       GPU is {cpu_ms / gpu_ms:.2f}x the CPU speed ({cpu_ms - gpu_ms:+.1f} ms saved per photo)")
    else:
        print("  speed       no hand found in one of the modes; use photos with a clear open hand")
    both = [p for p in cpu["spans"] if cpu["spans"][p] and gpu["spans"].get(p)]
    differ = [p for p in cpu["spans"] if bool(cpu["spans"][p]) != bool(gpu["spans"].get(p))]
    if both:
        # Fruit size = mango px / knuckle px x span, so size moves by the inverse ratio.
        changes = [(cpu["spans"][p] / gpu["spans"][p] - 1) * 100 for p in both]
        print(f"  fruit size  changes by {statistics.mean(changes):+.2f}% on average, "
              f"{max(changes, key=abs):+.2f}% at worst ({len(both)} photos)")
    print(f"  detection   hand found in only one mode: {len(differ)} photos")
    for path in differ:
        print(f"              {path}")


if __name__ == "__main__":
    main()
