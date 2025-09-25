import cv2
import threading
import time
import os
import json
from ultralytics import YOLO
import numpy as np
import argparse
import sys
from datetime import datetime

class MultiCameraTracker:
    def __init__(self, camera_sources=None, model_path="yolov8n.pt", config_file=None, confidence=0.5):
        
        if config_file and os.path.exists(config_file):
            with open(config_file, 'r') as f:
                config = json.load(f)
                camera_sources = config.get('camera_sources', [0], camera_sources =config.get('camera_sources', [1]))
                model_path = config.get('model_path', "yolov8n.pt")
                confidence = config.get('confidence_threshold', 0.5)
        
        self.camera_sources = camera_sources or [0]
        self.model_path = model_path
        self.confidence_threshold = confidence
        
        
        try:
            if not os.path.exists(model_path):
                print(f"Model file {model_path} not found. Downloading YOLOv8n model...")
                try:
                    YOLO(model_path).export(format="pt")  
                except:
                   
                    model_path = "yolov8n.pt"
            
            self.model = YOLO(model_path)
            print(f"✓ Loaded model: {model_path}")
        except Exception as e:
            print(f"✗ Error loading model: {e}")
            print("Please make sure the model file exists.")
            sys.exit(1)
            
        self.cameras = {}
        self.lock = threading.Lock()
        self.running = False
        
        
        self.tracked_classes = {
            'animal': ['bird', 'cat', 'dog', 'horse', 'sheep', 'cow', 'elephant', 
                      'bear', 'zebra', 'giraffe', 'deer', 'fox', 'rabbit', 
                      'kangaroo', 'panda', 'chicken', 'duck', 'owl', 'tiger', 
                      'lion', 'monkey', 'mosquito', 'butterfly', 'ant', 'snail', 
                      'snake', 'frog', 'fish'],
            'vehicle': ['car', 'truck', 'bus', 'motorcycle'],
            'person': ['person']
        }
        
        self.all_tracked_classes = set()
        for classes in self.tracked_classes.values():
            self.all_tracked_classes.update(classes)
        
        
        self.colors = {
            'animal': (0, 255, 0),      
            'vehicle': (255, 0, 0),      
            'person': (0, 0, 255),       
            'default': (255, 0, 255)     
        }
        
        
        self.data_dir = os.path.join(os.path.dirname(__file__), 'data')
        os.makedirs(self.data_dir, exist_ok=True)
        
        
        self.log_dir = os.path.join(self.data_dir, 'detections')
        os.makedirs(self.log_dir, exist_ok=True)
        
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.log_file = os.path.join(self.log_dir, f'tracking_log_{timestamp}.json')
        
        print(f"Multi-Camera Tracker initialized with {len(self.camera_sources)} camera(s)")

    def get_object_type(self, class_name):
        """Determine object type based on class name"""
        for obj_type, classes in self.tracked_classes.items():
            if class_name in classes:
                return obj_type
        return 'default'

    def setup_cameras(self):
        """Initialize all camera sources with better error handling"""
        available_cameras = []
        
        for i, source in enumerate(self.camera_sources):
            try:
                
                if isinstance(source, int) or (isinstance(source, str) and source.isdigit()):
                    
                    cap = cv2.VideoCapture(int(source))
                else:
                    
                    cap = cv2.VideoCapture(source)
                
                
                if cap.isOpened():
                    
                    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
                    cap.set(cv2.CAP_PROP_FPS, 30)
                    
                    self.cameras[i] = {
                        'cap': cap,
                        'frame': None,
                        'detections': [],
                        'active': True,
                        'source': source
                    }
                    available_cameras.append(i)
                    print(f"✓ Camera {i} connected to source: {source}")
                else:
                    print(f"✗ Failed to connect to camera {i} with source: {source}")
                    
            except Exception as e:
                print(f"✗ Error initializing camera {i} ({source}): {e}")
        
        return available_cameras

    def capture_frames(self, camera_id):
        """Continuously capture frames from a camera"""
        while self.running:
            try:
                ret, frame = self.cameras[camera_id]['cap'].read()
                if ret:
                    with self.lock:
                        self.cameras[camera_id]['frame'] = frame
                else:
                    
                    time.sleep(1)
                    if not self.cameras[camera_id]['cap'].isOpened():
                        self.reconnect_camera(camera_id)
                
                time.sleep(0.01)
                
            except Exception as e:
                print(f"Error capturing frames from camera {camera_id}: {e}")
                time.sleep(1)

    def reconnect_camera(self, camera_id):
        """Attempt to reconnect to a camera"""
        source = self.cameras[camera_id]['source']
        print(f"Attempting to reconnect to camera {camera_id} ({source})...")
        
        try:
            new_cap = cv2.VideoCapture(source)
            if new_cap.isOpened():
                new_cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
                self.cameras[camera_id]['cap'] = new_cap
                print(f"✓ Reconnected to camera {camera_id}")
            else:
                print(f"✗ Failed to reconnect to camera {camera_id}")
        except Exception as e:
            print(f"Error reconnecting to camera {camera_id}: {e}")

    def process_detections(self, camera_id):
        """Process detections for a specific camera"""
        while self.running:
            frame = None
            with self.lock:
                if self.cameras[camera_id]['frame'] is not None:
                    frame = self.cameras[camera_id]['frame'].copy()
            
            if frame is None:
                time.sleep(0.01)
                continue
            
            try:
                
                results = self.model(frame, verbose=False)
                
                
                detections = []
                for result in results:
                    boxes = result.boxes
                    if boxes is not None:
                        for box in boxes:
                            x1, y1, x2, y2 = map(int, box.xyxy[0])
                            conf = float(box.conf[0])
                            cls_id = int(box.cls[0])
                            class_name = self.model.names[cls_id]
                            
                            
                            if class_name not in self.all_tracked_classes:
                                continue
                            
                            obj_type = self.get_object_type(class_name)
                            
                            
                            if conf < self.confidence_threshold:
                                continue
                            
                            detections.append({
                                'bbox': (x1, y1, x2, y2),
                                'confidence': conf,
                                'class': class_name,
                                'type': obj_type,
                                'camera': camera_id,
                                'timestamp': time.time()
                            })
                
                with self.lock:
                    self.cameras[camera_id]['detections'] = detections
                    
                    
                    if detections:
                        log_entry = {
                            'camera_id': camera_id,
                            'timestamp': time.time(),
                            'detections': detections
                        }
                        
                        
                        with open(self.log_file, 'a') as f:
                            json.dump(log_entry, f)
                            f.write('\n')
                        
                        
                        for detection in detections:
                            print(f"[Camera {camera_id}] {detection['class']} ({detection['confidence']:.2f})")
            
            except Exception as e:
                print(f"Error processing detections for camera {camera_id}: {e}")
            
            time.sleep(0.03) 

    def create_dashboard(self):
        """Create a multi-camera dashboard"""
        cv2.namedWindow("Multi-Camera Animal Tracking System", cv2.WINDOW_NORMAL)
        cv2.resizeWindow("Multi-Camera Animal Tracking System", 1600, 900)

        while self.running:
            frames = []
            with self.lock:
                
                for cam_id, cam_data in self.cameras.items():
                    if cam_data['frame'] is not None:
                        frame = cam_data['frame'].copy()
                        
                        
                        for detection in cam_data['detections']:
                            x1, y1, x2, y2 = detection['bbox']
                            obj_type = detection['type']
                            color = self.colors.get(obj_type, self.colors['default'])
                            
                            
                            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
                            
                            
                            label = f"{detection['class']} {detection['confidence']:.2f}"
                            cv2.putText(frame, label, (x1, y1 - 10), 
                                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
                        
                    
                        cv2.putText(frame, f"Camera {cam_id} ({cam_data['source']})", (10, 30), 
                                   cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
                        
                        
                        cv2.putText(frame, f"FPS: {int(1/0.03)}", (10, 70), 
                                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                        
                        frames.append(frame)
            
            
            if len(frames) > 0:
                if len(frames) == 1:
                    dashboard = frames[0]
                else:
                    
                    rows = []
                    h, w = frames[0].shape[:2]
                    for i in range(0, len(frames), 2):
                        row_frames = frames[i:i+2]
                        if len(row_frames) == 1:
                            
                            black = np.zeros((h, w, 3), dtype=np.uint8)
                            cv2.putText(black, "No Camera", (w//2-50, h//2), 
                                       cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
                            row = np.hstack((row_frames[0], black))
                        else:
                            row = np.hstack(row_frames)
                        rows.append(row)
                    dashboard = np.vstack(rows)
                
                
                dh, dw = dashboard.shape[:2]
                if dw > 1600 or dh > 900:
                    scale = min(1600 / dw, 900 / dh)
                    new_w = int(dw * scale)
                    new_h = int(dh * scale)
                    dashboard = cv2.resize(dashboard, (new_w, new_h))
                
                
                cv2.imshow("Multi-Camera Animal Tracking System", dashboard)
            
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                self.running = False
                break
            
            time.sleep(0.01)

    def start(self):
        """Start the multi-camera tracking system"""
        available_cameras = self.setup_cameras()
        if not available_cameras:
            print("No cameras available. Exiting.")
            return
        
        self.running = True
        
        
        capture_threads = []
        for cam_id in available_cameras:
            thread = threading.Thread(target=self.capture_frames, args=(cam_id,))
            thread.daemon = True
            thread.start()
            capture_threads.append(thread)
        
        
        detection_threads = []
        for cam_id in available_cameras:
            thread = threading.Thread(target=self.process_detections, args=(cam_id,))
            thread.daemon = True
            thread.start()
            detection_threads.append(thread)
        
        print("System started. Press 'q' to exit.")
        print(f"Detection logs are being saved to: {self.log_file}")
        
        
        self.create_dashboard()
        
        
        self.stop()

    def stop(self):
        """Stop the system and release resources"""
        self.running = False
        time.sleep(1)  
        
        for cam_id, cam_data in self.cameras.items():
            if 'cap' in cam_data and cam_data['cap'].isOpened():
                cam_data['cap'].release()
        
        cv2.destroyAllWindows()
        print("System stopped and resources released")

def create_default_config():
    """Create a default configuration file"""
    config = {
        "camera_sources": [0, 1],
        "model_path": "yolov8n.pt",
        "confidence_threshold": 0.5
    }
    
    config_path = os.path.join(os.path.dirname(__file__), "tracking_config.json")
    with open(config_path, 'w') as f:
        json.dump(config, f, indent=4)
    
    print(f"Default configuration created: {config_path}")
    return config_path

def main():
    parser = argparse.ArgumentParser(description="Multi-Camera Animal Tracking System")
    parser.add_argument("--cameras", nargs='+', type=int, help="Camera indices to use (e.g., 0 1)")
    parser.add_argument("--model", type=str, help="Path to YOLO model file")
    parser.add_argument("--config", type=str, help="Path to configuration file")
    parser.add_argument("--confidence", type=float, help="Confidence threshold (0.0-1.0)")
    parser.add_argument("--create-config", action="store_true", help="Create a default configuration file")
    
    args = parser.parse_args()
    
    
    if args.create_config:
        create_default_config()
        return
    
    
    camera_sources = args.cameras if args.cameras else None
    
    
    tracker = MultiCameraTracker(
        camera_sources=camera_sources,
        model_path=args.model if args.model else "yolov8n.pt",
        config_file=args.config,
        confidence=args.confidence if args.confidence else 0.5
    )

    try:
        tracker.start()
    except KeyboardInterrupt:
        print("Interrupted by user")
        tracker.stop()
    except Exception as e:
        print(f"Error: {e}")
        tracker.stop()

if __name__ == "__main__":
    main()

