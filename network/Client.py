import socket

client_socket = socket.socket()
client_socket.connect(('127.0.0.1', 8080))
print('连接成功')
client_socket.send('欢迎来到Python'.encode('utf-8'))
data = client_socket.recv(1024).decode('utf-8')
print('收到服务端数据：', data)
client_socket.close()
