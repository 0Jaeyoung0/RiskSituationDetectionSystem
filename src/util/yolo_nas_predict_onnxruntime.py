import onnxruntime
import numpy as np
import cv2

import time

classes = [
    "person",
    "bicycle",
    "car",
    "motorcycle",
    "airplane",
    "bus",
    "train",
    "truck",
    "boat",
    "traffic light",
    "fire hydrant",
    "stop sign",
    "parking meter",
    "bench",
    "bird",
    "cat",
    "dog",
    "horse",
    "sheep",
    "cow",
    "elephant",
    "bear",
    "zebra",
    "giraffe",
    "backpack",
    "umbrella",
    "handbag",
    "tie",
    "suitcase",
    "frisbee",
    "skis",
    "snowboard",
    "sports ball",
    "kite",
    "baseball bat",
    "baseball glove",
    "skateboard",
    "surfboard",
    "tennis racket",
    "bottle",
    "wine glass",
    "cup",
    "fork",
    "knife",
    "spoon",
    "bowl",
    "banana",
    "apple",
    "sandwich",
    "orange",
    "broccoli",
    "carrot",
    "hot dog",
    "pizza",
    "donut",
    "cake",
    "chair",
    "couch",
    "potted plant",
    "bed",
    "dining table",
    "toilet",
    "tv",
    "laptop",
    "mouse",
    "remote",
    "keyboard",
    "cell phone",
    "microwave",
    "oven",
    "toaster",
    "sink",
    "refrigerator",
    "book",
    "clock",
    "vase",
    "scissors",
    "teddy bear",
    "hair drier",
    "toothbrush",
]
color_palette = np.random.uniform(0, 255, size=(len(classes), 3))


def draw_detections(img, box, score, class_id):
    x1, y1, x2, y2 = box

    color = color_palette[class_id]

    cv2.rectangle(img, (x1, y1), (x2, y2), color, 2)

    label = f"{classes[class_id]}: {score:.2f}"

    (label_width, label_height), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)

    label_x = x1
    label_y = y1 - 10 if y1 - 10 > label_height else y1 + 10

    cv2.rectangle(
        img, (label_x, label_y - label_height), (label_x + label_width, label_y + label_height), color, cv2.FILLED
    )

    cv2.putText(img, label, (label_x, label_y), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1, cv2.LINE_AA)

    return img

def plot(img, result, input_width=640, input_height=640):
    x_factor = img.shape[1] / input_width
    y_factor = img.shape[0] / input_height

    for i in range(result.shape[0]):
        x1, y1, x2, y2 = result[i, 1:5]
        score = float(result[i, 5])
        class_id = int(result[i, 6])

        x1 = int(x1 * x_factor)
        y1 = int(y1 * y_factor)
        x2 = int(x2 * x_factor)
        y2 = int(y2 * y_factor)

        # Draw the detection on the input image
        img = draw_detections(img, (x1, y1, x2, y2), score, class_id)

    return img

def preprocess(img, input_width=640, input_height=640):
    # Convert RGB
    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

    # Resize
    img = cv2.resize(img, (input_width, input_height))

    # Transpose
    img = np.transpose(img, (2, 0, 1))  # Channel first

    # Expand
    img = np.expand_dims(img, axis=0)

    return img.astype(np.uint8)


if __name__ == '__main__':
    '''
    input channel: RGB, int
    input shape: BCHW
    '''
    session = onnxruntime.InferenceSession('../../models/yolo_nas/yolo_nas_s_640.onnx', providers=["CPUExecutionProvider"])
    print(session.get_providers())

    inputs = [o.name for o in session.get_inputs()]
    outputs = [o.name for o in session.get_outputs()]

    video_path = "../../data/human-accident_jam_rgb_1048_cctv3.mp4"

    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 640)
    # cap.set(cv2.CAP_PROP_FPS, 4)

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        image = preprocess(frame, input_width=640, input_height=640)
        start = time.perf_counter()
        result = session.run(outputs, {inputs[0]: image})  # shape = [B, 7], [batch_index, x1, y1, x2, y2, class score, class index]
        end = time.perf_counter()

        print(f"total time: {(end - start) * 1000:.2f}ms")

        #frame = plot(frame, result[0], input_width=640, input_height=640)
        #cv2.imshow('Detection', frame)

        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()
