import React, { useEffect, useState, useRef } from 'react';
import { io } from 'socket.io-client';

function App() {
    const socketRef = useRef(null);
    const [frame, setFrame] = useState(null);
    const [flag, setFlag] = useState(false);
    const [workerNum, setWorkerNum] = useState(0);
    const [nonWorkerNum, setNonWorkerNum] = useState(0);
    const [workerNumInArea, setWorkerNumInArea] = useState(0);
    const [nonWorkerNumInArea, setNonWorkerNumInArea] = useState(0);

    const [originImageSize, setOriginImageSize] = useState({ width: 0, height: 0 });
    const [imageSize, setImageSize] = useState({ width: 640, height: 640 });

    const canvasRef = useRef(null); // 정사각형용 캔버스
    const [startPoint, setStartPoint] = useState(null); // 시작점
    const [endPoint, setEndPoint] = useState(null); // 끝점
    const [currentPoint, setCurrentPoint] = useState(null); // 현재 마우스 포인트
    const [isDrawingAble, setIsDrawingAble] = useState(false); // 드로잉 가능 상태
    const [isDrawing, setIsDrawing] = useState(false); // 드로잉 상태

    useEffect(() => {
        socketRef.current = io('http://127.0.0.1:5000/web');

        socketRef.current.on('connect', () => {
            console.log('Connected to server');
        });

        socketRef.current.on('disconnect', () => {
            console.log('Disconnected from server');
        });

        socketRef.current.on('frame', (data) => {
            console.log('Received frame');
            setFrame(`data:image/jpeg;base64,${data.frame}`);
            setFlag(data.flag);
            setWorkerNum(data.workerNum);
            setNonWorkerNum(data.nonWorkerNum);
            setWorkerNumInArea(data.workerNumInArea);
            setNonWorkerNumInArea(data.nonWorkerNumInArea);
        });

        return () => {
            socketRef.current.disconnect(); // 컴포넌트 언마운트 시 소켓 연결 해제
        };
    }, []);

    useEffect(() => {
        if (frame) {
            const img = new Image();
            img.src = frame;
            img.onload = () => {
                setOriginImageSize({ width: img.width, height: img.height });
            };
        }
    }, [frame]);

    const handleCanvasMouseDown = (e) => {
        if (!isDrawingAble) return;

        setStartPoint(null);
        setEndPoint(null)
        setCurrentPoint(null);

        const canvas = canvasRef.current;
        const rect = canvas.getBoundingClientRect();
        const x = e.clientX - rect.left;
        const y = e.clientY - rect.top;

        setStartPoint({ x, y });
        setIsDrawing(true);
    };

    const handleCanvasMouseMove = (e) => {
        if (!isDrawing || !isDrawingAble) return;

        const canvas = canvasRef.current;
        const rect = canvas.getBoundingClientRect();
        const x = e.clientX - rect.left;
        const y = e.clientY - rect.top;

        setCurrentPoint({ x, y });
    };

    const handleCanvasMouseUp = (e) => {
        if (!isDrawing || !isDrawingAble || !startPoint) return;

        const canvas = canvasRef.current;
        const rect = canvas.getBoundingClientRect();
        const x = e.clientX - rect.left;
        const y = e.clientY - rect.top;

        setEndPoint({ x, y });
        setIsDrawing(false);
    };

    const handleStartDrawing = () => {
        setIsDrawingAble(true);
        setStartPoint(null);
        setEndPoint(null);
        setCurrentPoint(null);
    };

    const convertCoordinate = () => {
        let scaleX, scaleY;

        scaleX = originImageSize.width / imageSize.width;
        scaleY = originImageSize.height / imageSize.height;

        const startConverted = {
            x: startPoint.x * scaleX,
            y: startPoint.y * scaleY
        };

        const endConverted = {
            x: endPoint.x * scaleX,
            y: endPoint.y * scaleY
        };

        return [startConverted, endConverted];
    };

    const handleCompleteDrawing = () => {
        if (startPoint && endPoint) {
            const area = convertCoordinate();
            socketRef.current.emit('points', area);
            console.log('Points sent to server:', area);
        }

        setIsDrawingAble(false);
        setStartPoint(null);
        setEndPoint(null);
        setCurrentPoint(null);
    };

    const drawSquare = () => {
        const canvas = canvasRef.current;
        if (!canvas) return;

        const ctx = canvas.getContext('2d');
        ctx.clearRect(0, 0, canvas.width, canvas.height);

        if (startPoint && currentPoint) {
            ctx.beginPath();
            ctx.moveTo(startPoint.x, startPoint.y);
            ctx.lineTo(currentPoint.x, startPoint.y);
            ctx.lineTo(currentPoint.x, currentPoint.y);
            ctx.lineTo(startPoint.x, currentPoint.y);
            ctx.closePath();
            ctx.strokeStyle = 'red';
            ctx.lineWidth = 2;
            ctx.stroke();
            ctx.fillStyle = 'rgba(255, 0, 0, 0.3)';
            ctx.fill();
        }
    };

    useEffect(() => {
        drawSquare();
    }, [startPoint, currentPoint]);

    return (
        <div
            style={{
                display: 'flex',
                padding: '20px',
                backgroundColor: '#121212',
                minHeight: '100vh',
                color: '#FFFFFF',
                fontFamily: 'Arial, sans-serif',
            }}
        >
            {/* Left Content */}
            <div style={{flex: 1}}>
                <h1 style={{textAlign: 'center', color: '#FFFFFF'}}>Video Stream:</h1>
                <div style={{marginBottom: '20px', textAlign: 'center'}}>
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
                                width={imageSize.width}
                                height={imageSize.height}
                                alt="Video Stream"
                                style={{
                                    display: 'block',
                                    borderRadius: '8px',
                                }}
                            />
                            <canvas
                                ref={canvasRef}
                                width={imageSize.width}
                                height={imageSize.height}
                                onMouseDown={handleCanvasMouseDown}
                                onMouseMove={handleCanvasMouseMove}
                                onMouseUp={handleCanvasMouseUp}
                                style={{
                                    position: 'absolute',
                                    top: 0,
                                    left: 0,
                                    cursor: isDrawing ? 'crosshair' : 'pointer',
                                }}
                            />
                        </div>
                    ) : (
                        <div
                            style={{
                                position: 'relative',
                                display: 'inline-block',
                                border: '2px solid #444',
                                borderRadius: '8px',
                            }}
                        >
                            <p
                                style={{
                                    color: '#AAAAAA',
                                    width: `${imageSize.width}px`,
                                    height: `${imageSize.height}px`,
                                    display: 'flex',
                                    justifyContent: 'center',
                                    alignItems: 'center',
                                }}
                            >
                                No signal
                            </p>
                        </div>
                    )}
                    <div style={{marginTop: '10px'}}>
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
                                onClick={handleCompleteDrawing}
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

            {/* Right Sidebar */}
            <div
                style={{
                    width: '300px',
                    padding: '20px',
                    backgroundColor: flag ? '#FF0000' : '#1E1E1E',
                    borderRadius: '8px',
                    marginLeft: '20px',
                    color: '#FFFFFF',
                }}
            >
                <h2 style={{textAlign: 'center'}}>
                    {flag ? '⚠️ Warning!' : 'Information'}
                </h2>
                <div style={{marginBottom: '10px'}}>
                    <p>
                        <strong>Total:</strong> {workerNum + nonWorkerNum}
                    </p>
                </div>
                <div style={{marginBottom: '10px'}}>
                    <p>
                        <strong>Worker:</strong> {workerNum}
                    </p>
                </div>
                <div style={{marginBottom: '10px'}}>
                    <p>
                        <strong>Non worker:</strong> {nonWorkerNum}
                    </p>
                </div>
                <div style={{marginBottom: '10px'}}>
                    <p>
                        <strong>Worker in area:</strong> {workerNumInArea}
                    </p>
                </div>
                <div style={{marginBottom: '10px'}}>
                    <p>
                        <strong>Non worker in area:</strong> {nonWorkerNumInArea}
                    </p>
                </div>
            </div>
        </div>
    );
}

export default App;
