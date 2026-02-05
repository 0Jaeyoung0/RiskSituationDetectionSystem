import cv2
import time
from super_gradients.training import models
from super_gradients.common.object_names import Models

if __name__ == '__main__':
    model = models.get(Models.YOLO_NAS_S, pretrained_weights="coco")

    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 640)

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        start = time.perf_counter()
        results = model.predict(frame, fuse_model=False)
        end = time.perf_counter()
        print(f"total time: {(end - start) * 1000:.2f}ms")


        #cv2.imshow('Detection', frame)

        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()
