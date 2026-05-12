import cv2
import numpy as np
import base64
from io import BytesIO
from PIL import Image

def decode_image_from_base64(image_data):
    try:
        if "," in image_data:
            image_data=image_data.split(",")[1]
        decoded=base64.b64decode(image_data)
        pil_image=Image.open(BytesIO(decoded))
        if pil_image.mode=='RGBA':
            pil_image=pil_image.convert('RGB')
        cv_image=cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGB2BGR)
        return cv_image
    except:
        return None

def encode_image_to_base64(image):
    try:
        _, buffer=cv2.imencode('.png', image)
        image_bytes=buffer.tobytes()
        base64_str=base64.b64encode(image_bytes).decode('utf-8')
        return f"data:image/png;base64,{base64_str}"
    except:
        return ""

def draw_detection_box(image, bbox, distance, confidence, safety_status, safety_levels):
    img=image.copy()
    x1,y1,x2,y2=[int(x) for x in bbox]
    level=safety_levels.get(safety_status, {})
    color_hex=level.get("color", "#00FF00")
    hex_color=color_hex.lstrip('#')
    if len(hex_color)==6:
        r,g,b=int(hex_color[0:2],16), int(hex_color[2:4],16), int(hex_color[4:6],16)
        color_bgr=(b,g,r)
    else:
        color_bgr=(0,255,0)
    cv2.rectangle(img, (x1,y1), (x2,y2), color_bgr, 2)
    status_text=level.get("status", safety_status.upper())
    text=f"{status_text}: {distance:.1f}m ({confidence:.0%})"
    font=cv2.FONT_HERSHEY_SIMPLEX
    font_scale=0.5
    thickness=2
    text_size=cv2.getTextSize(text, font, font_scale, thickness)[0]
    text_x=x1
    text_y=max(y1-10, text_size[1]+5)
    cv2.rectangle(img, (text_x-3, text_y-text_size[1]-3), (text_x+text_size[0]+3, text_y+3), color_bgr, -1)
    cv2.putText(img, text, (text_x, text_y), font, font_scale, (255,255,255), thickness)
    return img

def get_bbox_center(bbox):
    x1,y1,x2,y2=bbox
    return ((x1+x2)/2, (y1+y2)/2)

def validate_image_data(image_data):
    try:
        if "," in image_data:
            image_data=image_data.split(",")[1]
        base64.b64decode(image_data)
        return True
    except:
        return False