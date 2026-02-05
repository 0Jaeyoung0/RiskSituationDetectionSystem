# Risk Situation Detection System (위험 상황 감지 시스템)

이 프로젝트는 건설 현장이나 산업 현장에서 작업자와 비작업자를 구분하고, 위험 구역 진입 여부 및 헬멧 착용 여부를 실시간으로 감지하여 위험 상황을 알리는 시스템입니다.

## 📌 주요 기능

1. **실시간 객체 탐지**: Raspberry Pi와 카메라를 이용하여 현장의 영상을 실시간으로 분석합니다.
2. **작업자/비작업자 구분**: 헬멧 착용 여부 및 복장을 기반으로 작업자와 비작업자를 구분합니다.
3. **위험 구역 설정**: 웹 인터페이스를 통해 모니터링할 위험 구역을 설정할 수 있습니다.
4. **위험 상황 감지**:
   - 비작업자가 위험 구역에 진입했을 때
   - 작업자가 위험 구역 내에서 헬멧을 착용하지 않았을 때
   위의 경우 위험 상황(Flag)으로 간주하여 알림을 보냅니다.
5. **웹 모니터링**: 웹 브라우저를 통해 실시간 영상과 감지된 통계(작업자 수, 구역 내 인원 등)를 확인할 수 있습니다.

## 🏗 시스템 아키텍처

- **Raspberry Pi (`src/raspberrypi`)**: 카메라 영상을 캡처하고 YOLOv8 모델을 실행하여 객체를 탐지합니다. 탐지 결과와 영상을 서버로 전송합니다.
- **Server (`src/server`)**: Python Socket.IO 서버로, Raspberry Pi와 웹 클라이언트 간의 데이터를 중계합니다.
- **Client (`src/client`)**: React 기반의 웹 애플리케이션으로, 실시간 영상을 보여주고 위험 구역(ROI)을 설정합니다.

## 🛠 설치 및 실행 방법

### 1. 필수 라이브러리 설치

Python 3.x 환경이 필요하며, 아래 명령어로 필수 라이브러리를 설치합니다.

```bash
pip install -r requirements.txt
```

*참고: `requirements.txt`에는 `opencv-python`, `ultralytics`, `python-socketio`, `eventlet` 등이 포함되어 있습니다.*

### 2. 서버 실행 (Server)

먼저 중계 서버를 실행합니다.

```bash
python src/server/server.py
```
- 서버는 `http://127.0.0.1:5000` 에서 실행됩니다.

### 3. 라즈베리파이/감지기 실행 (Edge Device)

감지 로직이 있는 클라이언트를 실행합니다. (카메라 연결 필요)

```bash
python src/raspberrypi/raspberrypi.py
```
- 서버에 접속하여 영상 캡처 및 분석을 시작합니다.
- *주의: 코드 내 `temp2.jpg` 또는 `temp2.mp4`로 테스트 경로가 설정되어 있을 수 있으니, 실제 카메라 사용 시 `cv2.VideoCapture(0)` 등으로 코드를 확인해 주세요.*

### 4. 웹 모니터링 접속

브라우저에서 `http://127.0.0.1:5000` 으로 접속하여 대시보드를 확인합니다.

## 📂 프로젝트 구조

```
RiskSituationDetectionSystem/
├── models/             # YOLO 학습 모델 (best.pt)
├── src/
│   ├── client/         # React 웹 클라이언트 소스 및 빌드 파일
│   ├── raspberrypi/    # 라즈베리파이(Edge) 감지 및 전송 코드
│   ├── server/         # 중계 서버 코드
│   └── util/           # 모델 변환 및 테스트 유틸리티 (ONNX, PyTorch 등)
└── requirements.txt    # 의존성 목록
```
