import sys
import random
from PyQt5.QtWidgets import QWidget, QApplication, QMessageBox
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QPainter, QColor, QFont

# 游戏配置
GRID_WIDTH = 20          # 网格列数
GRID_HEIGHT = 20         # 网格行数
CELL_SIZE = 25           # 每格像素
INTERVAL = 200           # 游戏循环间隔（毫秒）

class SnakeGame(QWidget):
    def __init__(self):
        super().__init__()
        self.initUI()
        self.initGame()

    def initUI(self):
        """初始化窗口"""
        self.setWindowTitle('贪吃蛇 - WASD控制')
        self.setFixedSize(GRID_WIDTH * CELL_SIZE, GRID_HEIGHT * CELL_SIZE)
        self.show()

    def initGame(self):
        """初始化游戏状态"""
        # 蛇身：列表头部为蛇头，坐标 (列, 行)
        self.snake = [(GRID_WIDTH // 2, GRID_HEIGHT // 2),
                      (GRID_WIDTH // 2 - 1, GRID_HEIGHT // 2),
                      (GRID_WIDTH // 2 - 2, GRID_HEIGHT // 2)]
        self.direction = 'right'      # 当前移动方向
        self.next_direction = 'right' # 下次移动实际方向（防止一帧内多次转向）
        self.food = self.generateFood()
        self.score = 0
        self.game_over = False
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.gameLoop)
        self.timer.start(INTERVAL)
        # 确保窗口能接收键盘事件
        self.setFocusPolicy(Qt.StrongFocus)

    def generateFood(self):
        """生成食物，位置不能与蛇身重叠"""
        while True:
            x = random.randint(0, GRID_WIDTH - 1)
            y = random.randint(0, GRID_HEIGHT - 1)
            if (x, y) not in self.snake:
                return (x, y)

    def keyPressEvent(self, event):
        """键盘事件处理"""
        if self.game_over:
            # 游戏结束后按任意键重新开始（这里按R键或空格）
            if event.key() in (Qt.Key_R, Qt.Key_Space):
                self.restartGame()
            return

        key = event.key()
        # 方向映射，防止直接反向
        if key == Qt.Key_W and self.direction != 'down':
            self.next_direction = 'up'
        elif key == Qt.Key_S and self.direction != 'up':
            self.next_direction = 'down'
        elif key == Qt.Key_A and self.direction != 'right':
            self.next_direction = 'left'
        elif key == Qt.Key_D and self.direction != 'left':
            self.next_direction = 'right'
        else:
            super().keyPressEvent(event)

    def gameLoop(self):
        """游戏循环（定时器触发）"""
        if self.game_over:
            return

        # 更新方向
        self.direction = self.next_direction

        # 计算新蛇头
        head = self.snake[0]
        x, y = head
        if self.direction == 'up':
            new_head = (x, y - 1)
        elif self.direction == 'down':
            new_head = (x, y + 1)
        elif self.direction == 'left':
            new_head = (x - 1, y)
        elif self.direction == 'right':
            new_head = (x + 1, y)
        else:
            return

        # 碰撞检测
        if self.checkCollision(new_head):
            self.gameOver()
            return

        # 移动蛇
        self.snake.insert(0, new_head)

        # 判断是否吃到食物
        if new_head == self.food:
            self.score += 1
            self.food = self.generateFood()
        else:
            self.snake.pop()  # 移除尾部

        # 重绘界面
        self.update()

    def checkCollision(self, head):
        """检测是否撞墙或撞自身"""
        x, y = head
        # 撞墙
        if x < 0 or x >= GRID_WIDTH or y < 0 or y >= GRID_HEIGHT:
            return True
        # 撞自身（注意新头未加入蛇身，所以直接检查是否已存在）
        if head in self.snake:
            return True
        return False

    def gameOver(self):
        """游戏结束处理"""
        self.game_over = True
        self.timer.stop()
        self.update()  # 触发绘制，显示游戏结束信息

    def restartGame(self):
        """重新开始游戏"""
        self.timer.stop()
        self.initGame()

    def paintEvent(self, event):
        """绘制界面"""
        qp = QPainter(self)
        qp.setRenderHint(QPainter.Antialiasing)

        # 绘制网格（可选，美观）
        self.drawGrid(qp)

        # 绘制蛇身
        self.drawSnake(qp)

        # 绘制食物
        self.drawFood(qp)

        # 绘制得分
        self.drawScore(qp)

        # 如果游戏结束，覆盖提示
        if self.game_over:
            self.drawGameOver(qp)

    def drawGrid(self, qp):
        """绘制浅色网格线"""
        qp.setPen(QColor(200, 200, 200))
        for x in range(0, GRID_WIDTH * CELL_SIZE, CELL_SIZE):
            qp.drawLine(x, 0, x, GRID_HEIGHT * CELL_SIZE)
        for y in range(0, GRID_HEIGHT * CELL_SIZE, CELL_SIZE):
            qp.drawLine(0, y, GRID_WIDTH * CELL_SIZE, y)

    def drawSnake(self, qp):
        """绘制蛇身（头部颜色稍亮）"""
        for i, (x, y) in enumerate(self.snake):
            rect = (x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
            if i == 0:
                qp.setBrush(QColor(0, 150, 0))   # 蛇头深绿
            else:
                qp.setBrush(QColor(0, 200, 0))   # 蛇身亮绿
            qp.setPen(Qt.NoPen)
            qp.drawRect(*rect)
            # 边框分隔
            qp.setPen(QColor(0, 100, 0))
            qp.drawRect(*rect)

    def drawFood(self, qp):
        """绘制食物（红色圆点）"""
        x, y = self.food
        cx = x * CELL_SIZE + CELL_SIZE // 2
        cy = y * CELL_SIZE + CELL_SIZE // 2
        radius = CELL_SIZE // 2 - 2
        qp.setBrush(QColor(255, 0, 0))
        qp.setPen(Qt.NoPen)
        qp.drawEllipse(cx - radius, cy - radius, radius * 2, radius * 2)

    def drawScore(self, qp):
        """在窗口左上角显示得分"""
        qp.setPen(QColor(0, 0, 0))
        qp.setFont(QFont('Arial', 12, QFont.Bold))
        qp.drawText(10, 20, f'得分: {self.score}')

    def drawGameOver(self, qp):
        """游戏结束覆盖层"""
        qp.setPen(Qt.NoPen)
        qp.setBrush(QColor(0, 0, 0, 180))  # 半透明黑色
        qp.drawRect(0, 0, self.width(), self.height())

        qp.setPen(QColor(255, 255, 255))
        qp.setFont(QFont('Arial', 20, QFont.Bold))
        text = f'游戏结束\n得分: {self.score}\n按 R 或 空格键 重新开始'
        qp.drawText(self.rect(), Qt.AlignCenter, text)


if __name__ == '__main__':
    app = QApplication(sys.argv)
    game = SnakeGame()
    sys.exit(app.exec_())