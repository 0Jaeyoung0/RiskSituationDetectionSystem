from ultralytics import YOLO
import torch.nn as nn

model = YOLO("../../models/yolo_v8/yolov8x.pt")
print(model)
conv2d_layers = [layer for layer in model.modules() if isinstance(layer, nn.Conv2d)]
print(len(conv2d_layers))

# 파라미터 수 확인
total_params = sum(p.numel() for p in model.parameters())
trainable_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
print(f"총 파라미터 수: {total_params}")
print(f"학습 가능한 파라미터 수: {trainable_params}")

# # imgsz=(height, width)
# result1 = model.export(format="onnx", imgsz=(640, 640))  # int8, half
# print(result1)
