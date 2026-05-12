from fastapi import APIRouter, HTTPException
import asyncio
from pydantic import BaseModel
from .detection import ObstacleDetector
from .utils import decode_image_from_base64, validate_image_data, encode_image_to_base64
from .config import SAFETY_LEVELS, DETECTION_TIMEOUT, ENABLE_DEBUG_MODE

router=APIRouter()
_detector=None
_detector_lock=asyncio.Lock()

async def get_detector():
    global _detector
    async with _detector_lock:
        if _detector is None:
            _detector=ObstacleDetector()
        return _detector

class FrameInput(BaseModel):
    image_data:str

@router.post("/detect")
async def detect_obstacle(frame_input:FrameInput):
    try:
        if not validate_image_data(frame_input.image_data):
            raise HTTPException(status_code=400, detail="invalid image data")

        frame=decode_image_from_base64(frame_input.image_data)
        if frame is None:
            raise HTTPException(status_code=400, detail="failed to decode image")

        detector=await get_detector()
        loop=asyncio.get_event_loop()
        detection_result_dict=await asyncio.wait_for(
            loop.run_in_executor(None, detector.detect_obstacles, frame),
            timeout=DETECTION_TIMEOUT
        )

        detections=detection_result_dict.get("detections", [])
        closest=detector.get_closest_obstacle(detections) if detections else None

        if closest:
            overall_status=closest["safety_status"]
            response={
                "has_detection":True,
                "distance_m":closest["distance"],
                "safety_status":overall_status,
                "confidence":closest["confidence"],
                "class_name":closest["class_name"],
                "message":SAFETY_LEVELS[overall_status]["message"],
                "all_detections":[
                    {
                        "class_name":d["class_name"],
                        "distance_m":d["distance"],
                        "safety_status":d["safety_status"],
                        "confidence":d["confidence"],
                        "bbox":list(d["bbox"])
                    } for d in detections
                ]
            }
        else:
            response={
                "has_detection":False,
                "distance_m":None,
                "safety_status":"safe",
                "confidence":0.0,
                "class_name":None,
                "message":SAFETY_LEVELS["safe"]["message"],
                "all_detections":[]
            }

        if ENABLE_DEBUG_MODE and detection_result_dict.get("annotated_frame") is not None:
            response["debug_image"]=encode_image_to_base64(detection_result_dict["annotated_frame"])

        return response

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/health")
async def health_check():
    return {"status":"healthy"}