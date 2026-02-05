from super_gradients.common.object_names import Models
from super_gradients.training import models
from super_gradients.conversion import DetectionOutputFormatMode
from super_gradients.conversion.conversion_enums import ExportQuantizationMode
import torch.nn as nn

model = models.get(Models.YOLO_NAS_L, pretrained_weights="coco")
print(model)
conv2d_layers = [layer for layer in model.modules() if isinstance(layer, nn.Conv2d)]
print(len(conv2d_layers))
total_params = sum(p.numel() for p in model.parameters())
trainable_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
print(f"총 파라미터 수: {total_params}")
print(f"학습 가능한 파라미터 수: {trainable_params}")

# # input_image_shape=(height, width)
# export_result1 = model.export("../../models/yolo_nas/yolo_nas_l_224.onnx", input_image_shape=(224, 224), output_predictions_format=DetectionOutputFormatMode.FLAT_FORMAT)
# # export_result2 = model.export("../models/yolo_nas_s_224_FP16.onnx", input_image_shape=(224, 224), output_predictions_format=DetectionOutputFormatMode.FLAT_FORMAT, quantization_mode=ExportQuantizationMode.FP16)
# # export_result3 = model.export("../models/yolo_nas_s_224_INT8.onnx", input_image_shape=(224, 224), output_predictions_format=DetectionOutputFormatMode.FLAT_FORMAT, quantization_mode=ExportQuantizationMode.INT8)
# # export_result4 = model.export("../models/yolo_nas_s_224_FP32_NoProcess.onnx", input_image_shape=(224, 224), output_predictions_format=DetectionOutputFormatMode.FLAT_FORMAT, preprocessing=False, postprocessing=False)
# # export_result5 = model.export("../models/yolo_nas_s_224_FP16_NoProcess.onnx", input_image_shape=(224, 224), output_predictions_format=DetectionOutputFormatMode.FLAT_FORMAT, quantization_mode=ExportQuantizationMode.FP16, preprocessing=False, postprocessing=False)
# # export_result6 = model.export("../models/yolo_nas_s_224_INT8_NoProcess.onnx", input_image_shape=(224, 224), output_predictions_format=DetectionOutputFormatMode.FLAT_FORMAT, quantization_mode=ExportQuantizationMode.INT8, preprocessing=False, postprocessing=False)
#
# export_result7 = model.export("../../models/yolo_nas/yolo_nas_l_640.onnx", input_image_shape=(640, 640), output_predictions_format=DetectionOutputFormatMode.FLAT_FORMAT)
# # export_result8 = model.export("../models/yolo_nas_s_640_FP16.onnx", input_image_shape=(640, 640), output_predictions_format=DetectionOutputFormatMode.FLAT_FORMAT, quantization_mode=ExportQuantizationMode.FP16)
# # export_result9 = model.export("../models/yolo_nas_s_640_INT8.onnx", input_image_shape=(640, 640), output_predictions_format=DetectionOutputFormatMode.FLAT_FORMAT, quantization_mode=ExportQuantizationMode.INT8)
# # export_result10 = model.export("../models/yolo_nas_s_640_FP32_NoProcess.onnx", input_image_shape=(640, 640), output_predictions_format=DetectionOutputFormatMode.FLAT_FORMAT, preprocessing=False, postprocessing=False)
# # export_result11 = model.export("../models/yolo_nas_s_640_FP16_NoProcess.onnx", input_image_shape=(640, 640), output_predictions_format=DetectionOutputFormatMode.FLAT_FORMAT, quantization_mode=ExportQuantizationMode.FP16, preprocessing=False, postprocessing=False)
# # export_result12 = model.export("../models/yolo_nas_s_640_INT8_NoProcess.onnx", input_image_shape=(640, 640), output_predictions_format=DetectionOutputFormatMode.FLAT_FORMAT, quantization_mode=ExportQuantizationMode.INT8, preprocessing=False, postprocessing=False)
#
# print(export_result1, end="\n\n------------------------------------------------------------------------------------\n\n")
# print(export_result7, end="\n\n------------------------------------------------------------------------------------\n\n")
