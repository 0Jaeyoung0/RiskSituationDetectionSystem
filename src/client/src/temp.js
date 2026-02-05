import React, { useEffect, useState, useRef } from 'react';
import { io } from 'socket.io-client';

function App() {
    const socketRef = useRef(null);
    const polygonCanvasRef = useRef(null); // 폴리곤용 캔버스
    const [frame, setFrame] = useState(null);
    const [polygonPoints, setPolygonPoints] = useState([]); // 폴리곤의 점들
    const [isDrawingAble, setIsDrawingAble] = useState(false); // 드로잉 가능 상태
    const [isDrawing, setIsDrawing] = useState(false); // 드로잉 상태
    const [tempPoint, setTempPoint] = useState(null); // 현재 마우스 위치
    const [canvasSize, setCanvasSize] = useState({ width: 0, height: 0 }); // 기본 캔버스 크기

    useEffect(() => {
        socketRef.current = io('http://localhost:5000');

        socketRef.current.on('connect', () => {
            console.log('Connected to server');
        });

        socketRef.current.on('disconnect', () => {
            console.log('Disconnected from server');
        });

        socketRef.current.on('frame', (data) => {
            console.log('Received frame');
            setFrame(`data:image/jpeg;base64,${data}`);
        });

        return () => {
            socketRef.current.disconnect(); // 컴포넌트 언마운트 시 소켓 연결 해제
        };
    }, []);

    const handleCanvasClick = (e) => {
        if (!isDrawingAble) return;

        if (isDrawing === false) {
            setIsDrawing(true);
            setPolygonPoints([])
        }

        const canvas = polygonCanvasRef.current;
        const rect = canvas.getBoundingClientRect();
        const x = e.clientX - rect.left;
        const y = e.clientY - rect.top;

        // 첫 번째 점과 마지막 점을 연결하여 폴리곤을 닫음 (단, 자동으로 완료 상태로 변경하지 않음)
        if (polygonPoints.length > 2 && Math.abs(x - polygonPoints[0].x) < 10 && Math.abs(y - polygonPoints[0].y) < 10) {
            setIsDrawing(false);
            setTempPoint(null); // 임시 점 초기화
        }
        else {
            setPolygonPoints((prev) => [...prev, { x, y }]);
        }
    };

    const handleMouseMove = (e) => {
        if (!isDrawingAble) return;

        const canvas = polygonCanvasRef.current;
        const rect = canvas.getBoundingClientRect();
        const x = e.clientX - rect.left;
        const y = e.clientY - rect.top;

        setTempPoint({ x, y });
    };

    const handleStartDrawing = () => {
        setIsDrawingAble(true);
        setPolygonPoints([]); // 새로 시작 시 기존 점 초기화
        setTempPoint(null); // 임시 점 초기화
    };

    const handleCompletePolygon = () => {
        setIsDrawingAble(false);

        // 서버로 데이터 전송
        if (polygonPoints.length > 2) {
            socketRef.current.emit('points', polygonPoints);
            console.log('Polygon sent to server:', polygonPoints);
        } else {
            console.warn('Polygon requires at least 3 points.');
        }
    };

    const drawPolygon = () => {
        const canvas = polygonCanvasRef.current;
        if (!canvas) return;

        const ctx = canvas.getContext('2d');
        ctx.clearRect(0, 0, canvas.width, canvas.height);

        // 폴리곤 그리기
        if (polygonPoints.length > 0) {
            ctx.beginPath();
            ctx.moveTo(polygonPoints[0].x, polygonPoints[0].y);
            polygonPoints.forEach((point) => ctx.lineTo(point.x, point.y));
            if (!isDrawing && polygonPoints.length > 2) {
                ctx.closePath(); // 첫 번째 점과 마지막 점을 연결하여 폴리곤을 닫음
            }
            ctx.strokeStyle = 'red';
            ctx.lineWidth = 2;
            ctx.stroke();

            if (!isDrawing && polygonPoints.length > 2) {
                ctx.fillStyle = 'rgba(255, 0, 0, 0.3)';
                ctx.fill();
            }
        }

        // 마우스가 움직일 때 그려지는 선
        if (isDrawing && tempPoint) {
            ctx.beginPath();
            ctx.moveTo(
                polygonPoints[polygonPoints.length - 1]?.x || tempPoint.x,
                polygonPoints[polygonPoints.length - 1]?.y || tempPoint.y
            );
            ctx.lineTo(tempPoint.x, tempPoint.y);
            ctx.strokeStyle = 'red';
            ctx.lineWidth = 2;
            ctx.stroke(); // 일반 선으로 그리기
        }
    };

    useEffect(() => {
        if (frame) {
            const img = new Image();
            img.src = frame;
            img.onload = () => {
                setCanvasSize({ width: img.width, height: img.height });
            };
        }
    }, [frame]);

    useEffect(() => {
        drawPolygon();
    }, [polygonPoints, isDrawing, tempPoint]);

    return (
        <div
            style={{
                padding: '20px',
                backgroundColor: '#121212',
                minHeight: '100vh',
                color: '#FFFFFF',
                fontFamily: 'Arial, sans-serif',
            }}
        >
            <h1 style={{ textAlign: 'center', color: '#FFFFFF' }}>React Websocket</h1>
            <div style={{ marginBottom: '20px', textAlign: 'center' }}>
                <h3 style={{ color: '#AAAAAA' }}>Video Stream:</h3>
                {frame ? (
                    <div
                        style={{
                            position: 'relative',
                            display: 'inline-block',
                            border: '2px solid #444',
                            borderRadius: '8px',
                        }}
                    >
                        <img
                            src={frame}
                            width={canvasSize.width}
                            height={canvasSize.height}
                            alt="Video Stream"
                            style={{
                                display: 'block',
                                width: '100%',
                                height: 'auto',
                                borderRadius: '8px',
                            }}
                        />
                        <canvas
                            ref={polygonCanvasRef}
                            width={canvasSize.width}
                            height={canvasSize.height}
                            onClick={handleCanvasClick}
                            onMouseMove={handleMouseMove}
                            style={{
                                position: 'absolute',
                                top: 0,
                                left: 0,
                                cursor: isDrawing ? 'crosshair' : 'pointer',
                            }}
                        />
                    </div>
                ) : (
                    <p style={{ color: '#AAAAAA' }}>Waiting for video stream...</p>
                )}
                <div style={{ marginTop: '10px' }}>
                    {!isDrawingAble ? (
                        <button
                            onClick={handleStartDrawing}
                            style={{
                                backgroundColor: '#333',
                                color: '#FFF',
                                border: '1px solid #555',
                                borderRadius: '5px',
                                padding: '10px 20px',
                                cursor: 'pointer',
                                marginRight: '10px',
                            }}
                        >
                            설정
                        </button>
                    ) : (
                        <button
                            onClick={handleCompletePolygon}
                            style={{
                                backgroundColor: '#FF5733',
                                color: '#FFF',
                                border: 'none',
                                borderRadius: '5px',
                                padding: '10px 20px',
                                cursor: 'pointer',
                                marginRight: '10px',
                            }}
                        >
                            완료
                        </button>
                    )}
                </div>
            </div>
        </div>
    );
}

export default App;
