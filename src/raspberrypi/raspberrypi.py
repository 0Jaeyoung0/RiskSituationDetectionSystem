import socketio
import cv2
import base64
import time
import threading
import queue
from ultralytics import YOLO


sio = socketio.Client()

points = [] # 웹 클라이언트가 지정한 영역 좌표를 저장할 리스트
# points의 형식: [{'x': 100, 'y': 200}]

frame_queue = queue.Queue(maxsize=5) # 프레임을 저장할 큐, 최대 5개 프레임 저장
result_queue = queue.Queue(maxsize=5) # 모델 처리 결과를 저장할 큐, 최대 5개 결과 저장

stop_event = threading.Event() # 스레드 종료를 위한 이벤트



@sio.on('connect', namespace='/raspberrypi')
def handle_connect():
    print('Connected to server')

@sio.on('disconnect', namespace='/raspberrypi')
def handle_disconnect():
    print('Disconnected from server')

@sio.on('points', namespace='/raspberrypi')
def handle_points(data):
    """ 
    웹 클라이언트로부터 영역 좌표를 받는 핸들러
    """

    print('Received message')
    print(data)

    global points
    points = data



def encode_frame(frame):
    """ 
    프레임을 base64로 인코딩
    """

    _, buffer = cv2.imencode('.jpg', frame)
    return base64.b64encode(buffer).decode('utf-8')

def is_in_area(cx, cy):
    """ 
    지정된 영역 안에 박스가 있는지 확인

    인자:
    - cx: 박스의 중심 x 좌표
    - cy: 박스의 중심 y 좌표

    반환값:
    - True: 지정된 영역 안에 있음
    - False: 지정된 영역 밖에 있음 
    """

    xmin = min(points[0]['x'], points[1]['x'])
    xmax = max(points[0]['x'], points[1]['x'])
    ymin = min(points[0]['y'], points[1]['y'])
    ymax = max(points[0]['y'], points[1]['y'])

    if xmin <= cx <= xmax and ymin <= cy <= ymax:
        return True
    else:
        return False

def is_helmet_off(xyxy, boxes):
    """ 
    헬멧이 벗겨졌는지 확인
    
    인자:
    - xyxy: [x1, y1, x2, y2] 형식의 좌표
    - boxes: YOLO 모델의 결과로부터 얻은 박스 정보

    반환값:
    - True: 헬멧이 벗겨졌음
    - False: 헬멧이 벗겨지지 않았음
    """

    x1, y1, x2, y2 = xyxy

    xmin = min(x1, x2)
    xmax = max(x1, x2)
    ymin = min(y1, y2)
    ymax = max(y1, y2)

    for i in range(len(boxes)):
        if boxes.cls[i] == 0: # 헬멧 off 클래스
            cx, cy, w, h = boxes.xywh[i]

            if xmin <= cx <= xmax and ymin <= cy <= ymax:
                return True

    return False

def check(result):
    """ 
    YOLO 모델의 결과를 확인하고 위험상황 여부 및 필요 정보를 반환하는 함수

    인자:
    - result: YOLO 모델의 예측 결과
    
    반환값:
    - flag: 위험상황 여부
    - worker_num: 전체 작업자 수
    - non_worker_num: 전체 비작업자 수
    - worker_num_in_area: 지정된 영역 내 작업자 수
    - non_worker_num_in_area: 지정된 영역 내 비작업자 수
    """

    flag = False
    worker_num = 0
    worker_num_in_area = 0
    non_worker_num = 0
    non_worker_num_in_area = 0

    if len(result) != 0:  # 검출이 됐으면
        boxes = result.boxes

        for i in range(len(result)):
            cx, cy, w, h = boxes.xywh[i]

            if boxes.cls[i] == 2: # 비작업자
                non_worker_num += 1
                if len(points) > 0 and is_in_area(cx, cy):
                    non_worker_num_in_area += 1
                    flag = True
            elif boxes.cls[i] == 3: # 작업자
                worker_num += 1
                if len(points) > 0 and is_in_area(cx, cy):
                    worker_num_in_area += 1
                    if is_helmet_off(boxes.xyxy[i], boxes):
                        flag = True

    return flag, worker_num, non_worker_num, worker_num_in_area, non_worker_num_in_area


def capture():
    """ 
    카메라에서 프레임을 캡처하고 저장하는 스레드 
    """

    # cap = cv2.VideoCapture("temp2.mp4")
    # cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    # cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 640)

    # if not cap.isOpened():
    #     print("Error: Could not open camera.")
    #     return
    
    # while not stop_event.is_set():
    #     ret, frame = cap.read()
    #     if not ret:
    #         break

    #     if frame_queue.full():
    #         try:
    #             frame_queue.get_nowait()
    #         except queue.Empty:
    #             pass

    #     frame_queue.put(frame)
    #     time.sleep(0.33)  # 약 30 FPSA

    image_path = "temp2.jpg"
    frame = cv2.imread(image_path)    
    frame = cv2.resize(frame, (640, 640))
    
    while not stop_event.is_set():
        if frame_queue.full():
            try:
                frame_queue.get_nowait()
            except queue.Empty:
                pass

        frame_queue.put(frame)
        time.sleep(1)

def detect():
    """ 
    YOLO 모델을 사용하여 프레임을 예측하고 결과를 저장하는 스레드 
    """

    model = YOLO("../../models/best.pt")

    while not stop_event.is_set():
        frame = frame_queue.get()

        results = model.predict(frame, verbose=False)
        result = results[0]

        if result_queue.full():
            try:
                result_queue.get_nowait()
            except queue.Empty:
                pass

        result_queue.put(result)


def send():
    """ 
    예측 결과를 웹소켓을 통해 전송하는 스레드
    """

    while not stop_event.is_set():
        result = result_queue.get()
        
        flag, worker_num, non_worker_num, worker_num_in_area, non_worker_num_in_area = check(result)
        ploted_frame = result.plot()

        if len(points) >= 2:
            cv2.rectangle(ploted_frame,
                            (int(points[0]['x']), int(points[0]['y'])),
                            (int(points[1]['x']), int(points[1]['y'])),
                            (0, 0, 0), 2)

        encoded_frame = encode_frame(ploted_frame)

        payload = {
            'frame': encoded_frame,
            'flag': flag,
            'workerNum': worker_num,
            'nonWorkerNum': non_worker_num,
            'workerNumInArea': worker_num_in_area,
            'nonWorkerNumInArea': non_worker_num_in_area
        }

        sio.emit('frame', payload, namespace='/raspberrypi')

        time.sleep(0.1)


if __name__ == '__main__':
    try:
        sio.connect('http://127.0.0.1:5000', namespaces=['/raspberrypi']) # namespace를 지정하여 서버에 연결

        capture_thread = threading.Thread(target=capture, daemon=True)
        detect_thread = threading.Thread(target=detect, daemon=True)
        send_thread = threading.Thread(target=send, daemon=True)

        capture_thread.start()
        detect_thread.start()
        send_thread.start()

        while True:
            time.sleep(1)
    
    except socketio.exceptions.ConnectionError as e: 
        print(f"Connect failed: {e}")
        exit(1)

    except KeyboardInterrupt:
        stop_event.set()
        capture_thread.join()
        detect_thread.join()
        send_thread.join()

    finally:
        sio.disconnect()