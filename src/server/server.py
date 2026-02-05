import eventlet # 비동기 wsgi 서버 라이브러리 
eventlet.monkey_patch()
import socketio # 웹소켓 어플리케이션 개발을 위한 라이브러리


sio = socketio.Server(cors_allowed_origins='*', async_mode='eventlet', logger=True, engineio_logger=True) # SocketIO 서버 객체 생성

# 네임스페이스 정의
class RaspberrypiNamespace(socketio.Namespace):
    """ 
    Raspberrypi와 통신하는 네임스페이스
    Raspberrypi로부터 프레임을 받고, 웹 클라이언트로 전송하는 역할
    """

    def on_connect(self, sid, environ):
        print(f'Raspberrypi connected: {sid}')

    def on_disconnect(self, sid, reason):
        print(f'Raspberrypi disconnected: {sid}')

    def on_frame(self, sid, data):
        """ 
        Raspberrypi로부터 프레임을 받는 핸들러
        event: frame 
        """

        self.emit('frame', data, namespace='/web')

class WebNamespace(socketio.Namespace):
    """ 
    웹과 통신하는 네임스페이스 
    웹으로부터 포인트 데이터를 받고, Raspberrypi로 전송하는 역할
    """

    def on_connect(self, sid, environ):
        print(f'Web connected: {sid}')

    def on_disconnect(self, sid, reason):
        print(f'Web disconnected: {sid}')

    def on_points(self, sid, data):
        """ 
        웹으로부터 포인트 데이터를 받는 핸들러 
        event: points
        """

        self.emit('points', data, namespace='/raspberrypi')

# 네임스페이스 등록
sio.register_namespace(RaspberrypiNamespace('/raspberrypi'))
sio.register_namespace(WebNamespace('/web'))

# 정적 파일들 정의
static_files = {
    '/': '../client/build/index.html',
    '/favicon.ico': '../client/build/favicon.ico',
    '/logo192.png': '../client/build/logo192.png',
    '/logo512.png': '../client/build/logo192.png',
    '/manifest.json': '../client/build/manifest.json',
    '/static': '../client/build/static',
}

# WSGI 인터페이스를 통해 통신
app = socketio.WSGIApp(sio, static_files=static_files)


if __name__ == '__main__':
    eventlet.wsgi.server(eventlet.listen(('127.0.0.1', 5000)), app) # wsgi 서버와 app을 연결하고 5000번 포트로 실행
    """127.0.0.1:5000으로 웹사이트 접속 가능"""