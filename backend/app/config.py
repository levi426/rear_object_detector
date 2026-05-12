YOLO_MODEL_NAME="yolov8n.pt"
CONFIDENCE_THRESHOLD=0.5
IOU_THRESHOLD=0.45
FOCAL_LENGTH=600.0
REFERENCE_OBJECT_HEIGHT=1.7
MIN_OBJECT_SIZE=10
DANGER_THRESHOLD=2.0
WARNING_THRESHOLD=5.0
SAFETY_LEVELS={
    "danger":{"status":"danger","color":"#ff0000","message":"stop! obstacle detected"},
    "warning":{"status":"warning","color":"#ffd700","message":"slow down, obstacle ahead"},
    "safe":{"status":"safe","color":"#00ff00","message":"path is clear"},
}
MAX_FRAME_SIZE=(640,480)
DETECTION_TIMEOUT=5.0
SERVER_HOST="0.0.0.0"
SERVER_PORT=8000
CORS_ORIGINS=["*"]
ENABLE_DEBUG_MODE=False