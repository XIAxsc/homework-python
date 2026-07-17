import sys
import socket
import json
import threading
from PyQt5.QtWidgets import QWidget, QApplication, QMessageBox
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QPainter, QColor, QFont, QBrush

GRID_WIDTH = 20
GRID_HEIGHT = 20
CELL_SIZE = 25

class SnakeClient(QWidget):
    def __init__(self, host='127.0.0.1', port=9999):
        super().__init__()
        self.host = host
        self.port = port
        self.snake_id = None
        self.snake_color = None
        self.snakes = {}       # snake_id -> {positions, color, alive, score}
        self.food = None
        self.game_over = False
        self.socket = None
        self.initUI()
        self.connect_to_server()

    def initUI(self):
        self.setWindowTitle('贪吃蛇联机 - 客户端')
        self.setFixedSize(GRID_WIDTH * CELL_SIZE, GRID_HEIGHT * CELL_SIZE)
        self.setFocusPolicy(Qt.StrongFocus)
        self.show()

    def connect_to_server(self):
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.connect((self.host, self.port))
            # 启动接收线程
            recv_thread = threading.Thread(target=self.receive_messages)
            recv_thread.daemon = True
            recv_thread.start()
        except Exception as e:
            QMessageBox.critical(self, "连接失败", f"无法连接到服务器：{e}")
            sys.exit(1)

    def receive_messages(self):
        buffer = ""
        while True:
            try:
                data = self.socket.recv(1024).decode()
                if not data:
                    break
                buffer += data
                while '\n' in buffer:
                    line, buffer = buffer.split('\n', 1)
                    try:
                        msg = json.loads(line)
                        if msg['type'] == 'init':
                            self.snake_id = msg['snake_id']
                            self.snake_color = tuple(msg['color'])
                            # 窗口标题显示控制
                            self.setWindowTitle(f'贪吃蛇联机 - 蛇{self.snake_id+1}')
                        elif msg['type'] == 'state':
                            self.update_state(msg)
                    except:
                        pass
            except:
                break
        self.socket.close()

    def update_state(self, msg):
        self.snakes = {}
        for sid, data in msg['snakes'].items():
            self.snakes[int(sid)] = {
                'positions': data['positions'],
                'color': tuple(data['color']),
                'alive': data['alive'],
                'score': data['score']
            }
        self.food = tuple(msg['food']) if msg['food'] else None
        self.game_over = msg.get('game_over', False)
        self.update()  # 重绘

    def keyPressEvent(self, event):
        if self.game_over or self.snake_id is None:
            return
        key = event.key()
        dir_map = {
            Qt.Key_W: 'up',
            Qt.Key_S: 'down',
            Qt.Key_A: 'left',
            Qt.Key_D: 'right'
        }
        if key in dir_map:
            direction = dir_map[key]
            msg = {'type': 'direction', 'direction': direction}
            try:
                self.socket.send((json.dumps(msg) + '\n').encode())
            except:
                pass
        else:
            super().keyPressEvent(event)

    def paintEvent(self, event):
        qp = QPainter(self)
        qp.setRenderHint(QPainter.Antialiasing)

        # 绘制网格
        qp.setPen(QColor(200, 200, 200))
        for x in range(0, GRID_WIDTH * CELL_SIZE, CELL_SIZE):
            qp.drawLine(x, 0, x, GRID_HEIGHT * CELL_SIZE)
        for y in range(0, GRID_HEIGHT * CELL_SIZE, CELL_SIZE):
            qp.drawLine(0, y, GRID_WIDTH * CELL_SIZE, y)

        # 绘制所有蛇
        for sid, data in self.snakes.items():
            if not data['alive']:
                continue
            color = QColor(*data['color'])
            positions = data['positions']
            for i, (x, y) in enumerate(positions):
                rect = (x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
                if i == 0:
                    qp.setBrush(color.darker(150))   # 头部深色
                else:
                    qp.setBrush(color)
                qp.setPen(Qt.NoPen)
                qp.drawRect(*rect)
                qp.setPen(color.darker(200))
                qp.drawRect(*rect)

        # 绘制食物
        if self.food:
            x, y = self.food
            cx = x * CELL_SIZE + CELL_SIZE // 2
            cy = y * CELL_SIZE + CELL_SIZE // 2
            radius = CELL_SIZE // 2 - 2
            qp.setBrush(QColor(255, 0, 0))
            qp.setPen(Qt.NoPen)
            qp.drawEllipse(cx - radius, cy - radius, radius * 2, radius * 2)

        # 绘制得分（自己）
        if self.snake_id is not None and self.snake_id in self.snakes:
            score = self.snakes[self.snake_id]['score']
            qp.setPen(QColor(0, 0, 0))
            qp.setFont(QFont('Arial', 12, QFont.Bold))
            qp.drawText(10, 20, f'得分: {score}')

        # 游戏结束覆盖层
        if self.game_over:
            qp.setPen(Qt.NoPen)
            qp.setBrush(QColor(0, 0, 0, 180))
            qp.drawRect(0, 0, self.width(), self.height())
            qp.setPen(QColor(255, 255, 255))
            qp.setFont(QFont('Arial', 18, QFont.Bold))
            # 显示获胜者
            alive_snakes = [sid for sid, d in self.snakes.items() if d['alive']]
            if len(alive_snakes) == 1:
                winner = alive_snakes[0]
                text = f'蛇{winner+1} 获胜！\n按空格重新连接'
            else:
                text = '平局！\n按空格重新连接'
            qp.drawText(self.rect(), Qt.AlignCenter, text)

    def closeEvent(self, event):
        if self.socket:
            self.socket.close()

if __name__ == '__main__':
    app = QApplication(sys.argv)
    # 从命令行参数获取服务器IP，默认为127.0.0.1
    host = sys.argv[1] if len(sys.argv) > 1 else '127.0.0.1'
    client = SnakeClient(host=host)
    sys.exit(app.exec_())