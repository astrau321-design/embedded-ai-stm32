# Mac setup (no hardware on hand)

Goal: everything that can be prepared without the board, so deployment day
is only "plug in, deploy, measure".

## 1. GitHub account + repo (5 min)

1. Create an account on github.com with a professional username
   (e.g. `houssam-ardem`).
2. Create a public repository `uno-q-edge-ai-vision` (no README, this
   project already has one).
3. From this folder on the Mac:

```bash
cd uno-q-edge-ai-vision
git init && git add . && git commit -m "Software prep: detector pipeline, benchmark, docs"
git branch -M main
git remote add origin https://github.com/<username>/uno-q-edge-ai-vision.git
git push -u origin main
```

## 2. Python environment on macOS

```bash
python3 --version            # 3.10+ expected; install from python.org if needed
cd uno-q-edge-ai-vision
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 -m pytest tests/ -q
python3 src/benchmark.py --dry-run --iterations 50
```

The dry run validates timing/logging code with a synthetic detector.
Its numbers describe the Mac pipeline overhead only — never publish them
as board results.

## 3. Arduino App Lab on Mac

1. Download Arduino App Lab from arduino.cc (Software section) and install.
2. Open it once, sign in if prompted, and browse the built-in examples,
   especially any vision / object-detection example for UNO Q. Note the
   example name — deployment starts from the closest official example.
3. No board needed for this step; connection happens on deployment day.

## 4. Model (optional on Mac, required on board)

```bash
bash scripts/download_model.sh
python3 src/benchmark.py --model models/detect.tflite --image <test-image.jpg>
```

Use a photo with a person in it as test image. Check that detections print
sensibly before ever touching the board.

## 5. What NOT to do yet

- Do not publish FPS/latency numbers from the Mac.
- Do not add a CV line about this project until on-target measurements exist.
- Do not commit model weights or personal photos to the repo.
