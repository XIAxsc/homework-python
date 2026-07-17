from socket import socket

server_socket = socket()
server_socket.bind(('127.0.0.1', 8080))
server_socket.listen(5)
print('服务器启动，等待连接...')

client_socket, client_adr = server_socket.accept()
data = client_socket.recv(1024).decode('utf-8')
print('收到客户端数据：', data)

client_socket.send('hello from 服务器！'.encode('utf-8'))

client_socket.close()
server_socket.close()
