# Models

Model weights are **not committed** to this repo. Download a lightweight
COCO person/object detection model with:

```bash
bash scripts/download_model.sh
```

That fetches SSD MobileNet v1 (COCO, quantised TFLite) from the TensorFlow
model zoo / Coral public URL into `models/detect.tflite`. Check the licence
of whichever model you finally ship and credit it in the main README.

Alternatives to evaluate on target (measure, then choose):
- EfficientDet-Lite0 (better accuracy, heavier)
- YOLOv8n exported to TFLite/ONNX (check AGPL licence implications)
- Arduino App Lab built-in vision model for UNO Q (fastest deployment)

Record the final choice, input size and quantisation in the README results
table together with measured latency.
