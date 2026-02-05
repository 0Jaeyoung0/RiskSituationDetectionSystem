import cv2
import time
from ultralytics import YOLO

if __name__ == '__main__':
    model = YOLO("../../models/yolo_v8/yolov8m.pt")

    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 640)

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        start = time.perf_counter()
        results = model.predict(frame, device='cpu')
        end = time.perf_counter()
        print(f"total time: {(end - start) * 1000:.2f}ms")

        # result = results[0]
        # frame = result.plot()
        # cv2.imshow('Detection', frame)

        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()
