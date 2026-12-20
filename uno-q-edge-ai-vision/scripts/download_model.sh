#!/usr/bin/env bash
# Download a lightweight COCO detection model (SSD MobileNet v1, quantised).
# Source: Google Coral public model zoo. Verify licence before shipping.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p models
URL="https://github.com/google-coral/test_data/raw/master/ssd_mobilenet_v2_coco_quant_postprocess.tflite"
echo "Downloading $URL"
curl -L --fail -o models/detect.tflite "$URL"
ls -lh models/detect.tflite
echo "Done. Test with: python3 src/benchmark.py --model models/detect.tflite --image <test.jpg>"
