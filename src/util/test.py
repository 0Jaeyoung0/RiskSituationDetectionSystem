import cv2
import time
from ultralytics import YOLO


def find_overlapping_area(box1, box2):
    box1_x1, box1_y1, box1_x2, box1_y2 = box1
    box2_x1, box2_y1, box2_x2, box2_y2 = box2

    # 교차 영역의 좌표 계산
    overlap_x1 = max(box1_x1, box2_x1)
    overlap_y1 = max(box1_y1, box2_y1)
    overlap_x2 = min(box1_x2, box2_x2)
    overlap_y2 = min(box1_y2, box2_y2)

    # 교차 영역의 넓이 계산
    overlap_width = overlap_x2 - overlap_x1
    overlap_height = overlap_y2 - overlap_y1

    # 유효한 교차 영역인지 확인
    if overlap_width > 0 and overlap_height > 0:
        return overlap_width * overlap_height
    else:
        return 0  # 겹치지 않는 경우


if __name__ == '__main__':
    # YOLOv8 모델 로드
    model = YOLO("../../models/best.pt")

    # 비디오 파일 경로 또는 웹캠 ID
    video_path = "../../data/human-accident_jam_rgb_1048_cctv3.mp4"  # 웹캠을 사용하려면 0을 입력
    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 640)

    # 비디오 저장을 위한 설정
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')  # 코덱 설정
    fps = cap.get(cv2.CAP_PROP_FPS)  # 원본 비디오의 FPS 가져오기
    frame_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))  # 프레임 가로 크기
    frame_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))  # 프레임 세로 크기

    # 결과를 저장할 VideoWriter 객체
    out = cv2.VideoWriter('../../data/temp.mp4', fourcc, fps, (frame_width, frame_height))

    boundary_area_xyxy = [0, 0, 900, 500]  # 영역을 기준으로 검출할 경우의 임의 경계

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        # 모델을 사용하여 사람 검출, 사람 클래스는 COCO 데이터셋 기준으로 클래스 ID 0번
        start = time.perf_counter()
        results = model.predict(frame, device='cpu')  # results의 길이는 입력되는 이미지 수의 크기와 같다. 여기서는 계속 이미지 1개를 예측하기 떄문에 길이는 1로 나온다. ex) 이미지 2개를 예측하면 그에 대한 결과가 2개가 나온다.
        end = time.perf_counter()
        print(f"inference time: {end - start}")

        result = results[0]
        boxes = result.boxes

        flag = 0  # green

        if len(boxes) != 0:  # 검출이 됐으면
            for x1, y1, x2, y2 in boxes.xyxy:
                center_x = (x1 + x2) / 2
                center_y = (y1 + y2) / 2

                if (center_x > boundary_area_xyxy[0] and center_x < boundary_area_xyxy[2]) and (center_y > boundary_area_xyxy[1] and center_y < boundary_area_xyxy[3]):
                    flag = 1

        # frame = result.plot()
        #
        # cv2.rectangle(frame, (boundary_area_xyxy[0], boundary_area_xyxy[1]), (boundary_area_xyxy[2], boundary_area_xyxy[3]), (255, 255, 255), 2)

        # if flag != 0:
        #     red_filter = frame.copy()
        #     red_filter[:] = (0, 0, 255)  # 빨간색으로 채운 필터
        #     frame = cv2.addWeighted(red_filter, 0.5, frame, 0.5, 0)  # 필터와 원본 프레임을 합성

        cv2.imshow('Detection', frame)

        # 처리된 프레임을 동영상 파일로 저장
        out.write(frame)

        # 'q' 키를 누르면 종료
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('s'):
            cv2.imwrite("../temp.png", frame)

    cap.release()
    out.release()
    cv2.destroyAllWindows()
