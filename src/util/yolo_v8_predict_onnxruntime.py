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
    """
    Draws bounding boxes and labels on the input image based on the detected objects.

    Args:
        img: The input image to draw detections on.
        box: Detected bounding box.
        score: Corresponding detection score.
        class_id: Class ID for the detected object.

    Returns:
        None
    """
    # Extract the coordinates of the bounding box
    x1, y1, w, h = box

    # Retrieve the color for the class ID
    color = color_palette[class_id]

    # Draw the bounding box on the image
    cv2.rectangle(img, (int(x1), int(y1)), (int(x1 + w), int(y1 + h)), color, 2)

    # Create the label text with class name and score
    label = f"{classes[class_id]}: {score:.2f}"

    # Calculate the dimensions of the label text
    (label_width, label_height), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)

    # Calculate the position of the label text
    label_x = x1
    label_y = y1 - 10 if y1 - 10 > label_height else y1 + 10

    # Draw a filled rectangle as the background for the label text
    cv2.rectangle(
        img, (label_x, label_y - label_height), (label_x + label_width, label_y + label_height), color, cv2.FILLED
    )

    # Draw the label text on the image
    cv2.putText(img, label, (label_x, label_y), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1, cv2.LINE_AA)

    return img


def preprocess(img, input_width=640, input_height=640):
    # Convert RGB
    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

    # Resize
    img = cv2.resize(img, (input_width, input_height))

    # Normalize
    img = np.array(img) / 255.0

    # Transpose
    img = np.transpose(img, (2, 0, 1))  # Channel first

    # Expand
    img = np.expand_dims(img, axis=0)

    return img.astype(np.float32)


def postprocess(outputs, img, input_width=640, input_height=640):
    # Transpose and squeeze the output to match the expected shape
    outputs = np.transpose(np.squeeze(outputs[0]))

    # Get the number of rows in the outputs array
    rows = outputs.shape[0]

    # Lists to store the bounding boxes, scores, and class IDs of the detections
    boxes = []
    scores = []
    class_ids = []

    # Calculate the scaling factors for the bounding box coordinates
    x_factor = img.shape[1] / input_width
    y_factor = img.shape[0] / input_height

    # Iterate over each row in the outputs array
    for i in range(rows):
        # Extract the class scores from the current row
        classes_scores = outputs[i][4:]

        # Find the maximum score among the class scores
        max_score = np.amax(classes_scores)

        # If the maximum score is above the confidence threshold
        if max_score >= 0.5:
            # Get the class ID with the highest score
            class_id = np.argmax(classes_scores)

            # Extract the bounding box coordinates from the current row
            x, y, w, h = outputs[i][0], outputs[i][1], outputs[i][2], outputs[i][3]

            # Calculate the scaled coordinates of the bounding box
            left = int((x - w / 2) * x_factor)
            top = int((y - h / 2) * y_factor)
            width = int(w * x_factor)
            height = int(h * y_factor)

            # Add the class ID, score, and box coordinates to the respective lists
            class_ids.append(class_id)
            scores.append(max_score)
            boxes.append([left, top, width, height])

    # Apply non-maximum suppression to filter out overlapping bounding boxes
    indices = cv2.dnn.NMSBoxes(boxes, scores, 0.5, 0.7)

    return boxes, scores, class_ids, indices


def plot(img, boxes, scores, class_ids, indices):
    for i in indices:
        # Get the box, score, and class ID corresponding to the index
        box = boxes[i]
        score = scores[i]
        class_id = class_ids[i]

        # Draw the detection on the input image
        img = draw_detections(img, box, score, class_id)

    return img


if __name__ == '__main__':
    '''
    input channel: RGB
    input shape: (1, 3, 224, 224) BCHW
    output shape: (1, 84, 1029)
    '''
    session = onnxruntime.InferenceSession('../../models/yolo_v8/yolov8n.onnx', providers=["CPUExecutionProvider"])
    print(session.get_providers())

    inputs = session.get_inputs()

    input_shape = inputs[0].shape
    input_height = input_shape[2]
    input_width = input_shape[3]

    video_path = "../../data/human-accident_jam_rgb_1048_cctv3.mp4"

    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, input_height)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, input_width)
    # cap.set(cv2.CAP_PROP_FPS, 4)

    total_list = []

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        input_image = preprocess(frame, input_width=input_width, input_height=input_height)
        start = time.perf_counter()
        outputs = session.run(None, {inputs[0].name: input_image})
        end = time.perf_counter()
        boxes, scores, class_ids, indices = postprocess(outputs, frame, input_width=input_width, input_height=input_height)
        print(f"total time: {(end - start) * 1000:.2f}ms")

        # frame = plot(frame, boxes, scores, class_ids, indices)
        # cv2.imshow('Detection', frame)

        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break

    cv2.destroyAllWindows()
    cap.release()
