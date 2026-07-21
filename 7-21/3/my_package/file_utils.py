# 2. **file_utils.py**:
# - 函数 `read_first_line(file_path)`: 接收文件路径，返回文件的第一行内容
# - 使用 `with` 语句确保文件正确关闭
#     - 处理文件不存在的异常

def read_first_line(file_path):
    try:
        with open(file_path,'r',encoding='utf-8') as f:
            return f.readline()
    except FileNotFoundError as e:
        print(e)