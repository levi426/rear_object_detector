import cv2
import numpy as np
from ultralytics import YOLO
from .config import YOLO_MODEL_NAME, CONFIDENCE_THRESHOLD, IOU_THRESHOLD, FOCAL_LENGTH, REFERENCE_OBJECT_HEIGHT, MIN_OBJECT_SIZE, DANGER_THRESHOLD, WARNING_THRESHOLD, SAFETY_LEVELS, ENABLE_DEBUG_MODE
from .utils import draw_detection_box, get_bbox_center

class ObstacleDetector:
    def __init__(self, model_name=YOLO_MODEL_NAME):
        self.model_name=model_name
        self.model=YOLO(model_name) if model_name else None

    def detect_obstacles(self, frame):
        if self.model is None or frame is None or frame.size==0:
            return {"detections":[], "has_detection":False, "annotated_frame":None, "total_detections":0}

        results=self.model(frame, conf=CONFIDENCE_THRESHOLD, iou=IOU_THRESHOLD, verbose=False)
        detections=[]
        annotated_frame=frame.copy() if ENABLE_DEBUG_MODE else None

        if results and len(results)>0:
            result=results[0]
            if result.boxes is not None and len(result.boxes)>0:
                for box in result.boxes:
                    x1,y1,x2,y2=box.xyxy[0].tolist()
                    confidence=float(box.conf[0])
                    class_id=int(box.cls[0])
                    class_name=result.names.get(class_id, "unknown")
                    bbox_width=x2-x1
                    bbox_height=y2-y1
                    bbox_area=bbox_width*bbox_height

                    if bbox_area<MIN_OBJECT_SIZE:
                        continue

                    distance=self._estimate_distance(bbox_height, frame.shape[1])
                    safety_status=self._get_safety_status(distance)

                    detection={
                        "bbox":(x1,y1,x2,y2),
                        "confidence":confidence,
                        "class_id":class_id,
                        "class_name":class_name,
                        "distance":distance,
                        "safety_status":safety_status,
                        "bbox_width":bbox_width,
                        "bbox_height":bbox_height,
                        "center":get_bbox_center((x1,y1,x2,y2))
                    }
                    detections.append(detection)

                    if ENABLE_DEBUG_MODE and annotated_frame is not None:
                        annotated_frame=draw_detection_box(annotated_frame, (x1,y1,x2,y2), distance, confidence, safety_status, SAFETY_LEVELS)

                detections.sort(key=lambda x: x["distance"])

        return {
            "detections":detections,
            "has_detection":len(detections)>0,
            "annotated_frame":annotated_frame,
            "total_detections":len(detections)
        }

    def _estimate_distance(self, bbox_height, frame_width):
        if bbox_height<=1:
            return 50.0
        adjusted_focal_length=FOCAL_LENGTH*(frame_width/640.0)
        distance=(REFERENCE_OBJECT_HEIGHT*adjusted_focal_length)/bbox_height
        return max(0.3, min(distance, 30.0))

    def _get_safety_status(self, distance):
        if distance<DANGER_THRESHOLD:
            return "danger"
        elif distance<WARNING_THRESHOLD:
            return "warning"
        else:
            return "safe"

    def get_closest_obstacle(self, detections):
        if not detections:
            return None
        return min(detections, key=lambda x: x["distance"])