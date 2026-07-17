import socket
import threading
import json
import time
import random
from collections import deque

# 游戏配置
GRID_WIDTH = 20
GRID_HEIGHT = 20
CELL_SIZE = 25          # 仅用于客户端，服务器不需要
GAME_SPEED = 0.15       # 每帧间隔（秒）

class SnakeGameServer:
    def __init__(self, host='0.0.0.0', port=9999):
        self.host = host
        self.port = port
        self.clients = []          # 每个元素为 (conn, addr, snake_id)
        self.snake_data = {}       # snake_id -> { 'positions': deque, 'direction': str, 'alive': bool, 'score': int }
        self.food = None
        self.running = False
        self.lock = threading.Lock()

    def start_server(self):
        server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server_socket.bind((self.host, self.port))
        server_socket.listen(2)
        print(f"服务器启动，等待两个客户端连接... (端口 {self.port})")

        # 等待两个客户端连接
        while len(self.clients) < 2:
            conn, addr = server_socket.accept()
            snake_id = len(self.clients)  # 0 或 1
            self.clients.append((conn, addr, snake_id))
            # 初始化蛇的数据（起始位置不同）
            if snake_id == 0:
                # 蛇0：左侧，朝右
                positions = deque([(5, GRID_HEIGHT//2), (4, GRID_HEIGHT//2), (3, GRID_HEIGHT//2)])
                direction = 'right'
                color = (0, 200, 0)   # 绿色
            else:
                # 蛇1：右侧，朝左
                positions = deque([(GRID_WIDTH-6, GRID_HEIGHT//2), (GRID_WIDTH-5, GRID_HEIGHT//2), (GRID_WIDTH-4, GRID_HEIGHT//2)])
                direction = 'left'
                color = (0, 150, 255) # 蓝色
            self.snake_data[snake_id] = {
                'positions': positions,
                'direction': direction,
                'alive': True,
                'score': 0,
                'color': color
            }
            # 发送欢迎信息（分配ID和颜色）
            welcome = {'type': 'init', 'snake_id': snake_id, 'color': color}
            conn.send((json.dumps(welcome) + '\n').encode())
            # 启动接收线程
            thread = threading.Thread(target=self.handle_client, args=(conn, snake_id))
            thread.daemon = True
            thread.start()
            print(f"客户端 {addr} 连接，分配蛇ID {snake_id}")

        print("两名玩家已连接，游戏开始！")
        self.running = True
        self.food = self.generate_food()
        # 启动游戏循环
        self.game_loop()

    def handle_client(self, conn, snake_id):
        """持续接收客户端的方向指令"""
        buffer = ""
        while True:
            try:
                data = conn.recv(1024).decode()
                if not data:
                    break
                buffer += data
                while '\n' in buffer:
                    line, buffer = buffer.split('\n', 1)
                    try:
                        msg = json.loads(line)
                        if msg['type'] == 'direction':
                            new_dir = msg['direction']
                            # 更新方向（由游戏循环在下一帧应用）
                            with self.lock:
                                # 防止直接反向
                                current = self.snake_data[snake_id]['direction']
                                if (new_dir == 'up' and current != 'down') or \
                                        (new_dir == 'down' and current != 'up') or \
                                        (new_dir == 'left' and current != 'right') or \
                                        (new_dir == 'right' and current != 'left'):
                                    self.snake_data[snake_id]['next_direction'] = new_dir
                    except:
                        pass
            except:
                break
        # 客户端断开
        with self.lock:
            self.snake_data[snake_id]['alive'] = False
        conn.close()

    def generate_food(self):
        while True:
            x = random.randint(0, GRID_WIDTH-1)
            y = random.randint(0, GRID_HEIGHT-1)
            occupied = []
            for sid, data in self.snake_data.items():
                if data['alive']:
                    occupied.extend(data['positions'])
            if (x, y) not in occupied:
                return (x, y)

    def check_collision(self, head, snake_id):
        """检测头部是否撞墙或撞到任何蛇的身体（排除自己的头部）"""
        x, y = head
        if x < 0 or x >= GRID_WIDTH or y < 0 or y >= GRID_HEIGHT:
            return True
        # 检查所有蛇的身体（包括自己的身体，除了头部本身）
        for sid, data in self.snake_data.items():
            if not data['alive']:
                continue
            positions = list(data['positions'])
            # 如果是自己的蛇，检查除头部外的部分
            if sid == snake_id:
                positions = positions[1:]  # 去掉头部
            if (x, y) in positions:
                return True
        return False

    def game_loop(self):
        while self.running:
            time.sleep(GAME_SPEED)
            with self.lock:
                # 1. 应用所有蛇的待处理方向
                for sid, data in self.snake_data.items():
                    if not data['alive']:
                        continue
                    if 'next_direction' in data:
                        data['direction'] = data['next_direction']
                        del data['next_direction']

                # 2. 移动蛇并检测碰撞
                for sid, data in self.snake_data.items():
                    if not data['alive']:
                        continue
                    head = data['positions'][0]
                    x, y = head
                    dir = data['direction']
                    if dir == 'up':
                        new_head = (x, y-1)
                    elif dir == 'down':
                        new_head = (x, y+1)
                    elif dir == 'left':
                        new_head = (x-1, y)
                    else:  # right
                        new_head = (x+1, y)

                    # 检测是否吃到食物
                    eat = (new_head == self.food)

                    # 临时插入新头
                    data['positions'].appendleft(new_head)
                    if not eat:
                        data['positions'].pop()

                    # 碰撞检测（包括墙、自身、对方身体）
                    if self.check_collision(new_head, sid):
                        data['alive'] = False
                        continue

                    # 如果吃到食物，加分并生成新食物
                    if eat:
                        data['score'] += 1
                        self.food = self.generate_food()

                # 3. 检测面对面相撞（蛇头互换位置）
                alive_ids = [sid for sid, d in self.snake_data.items() if d['alive']]
                if len(alive_ids) == 2:
                    s0 = self.snake_data[alive_ids[0]]
                    s1 = self.snake_data[alive_ids[1]]
                    head0 = s0['positions'][0]
                    head1 = s1['positions'][0]
                    # 如果两个蛇头在下一步将交换位置（即互相面对）
                    if head0 == (head1[0] + (1 if s1['direction'] == 'left' else -1 if s1['direction'] == 'right' else 0),
                                 head1[1] + (1 if s1['direction'] == 'up' else -1 if s1['direction'] == 'down' else 0)):
                        # 面对面，比较长度
                        len0 = len(s0['positions'])
                        len1 = len(s1['positions'])
                        if len0 < len1:
                            s0['alive'] = False
                        elif len1 < len0:
                            s1['alive'] = False
                        else:
                            # 等长，同归于尽
                            s0['alive'] = False
                            s1['alive'] = False

                # 4. 检查是否游戏结束（只剩一条蛇或都死亡）
                alive_count = sum(1 for d in self.snake_data.values() if d['alive'])
                if alive_count <= 1:
                    self.running = False
                    # 发送最终状态后关闭连接
                    self.broadcast_state()
                    break

                # 5. 广播状态
                self.broadcast_state()

    def broadcast_state(self):
        """向所有客户端发送游戏状态 JSON"""
        state = {
            'type': 'state',
            'snakes': {},
            'food': self.food,
            'game_over': not self.running
        }
        for sid, data in self.snake_data.items():
            state['snakes'][str(sid)] = {
                'positions': list(data['positions']),
                'color': data['color'],
                'alive': data['alive'],
                'score': data['score']
            }
        msg = json.dumps(state) + '\n'
        for conn, addr, sid in self.clients:
            try:
                conn.send(msg.encode())
            except:
                pass

if __name__ == '__main__':
    server = SnakeGameServer()
    server.start_server()