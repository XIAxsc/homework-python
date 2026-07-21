# 4. **主程序 main.py**:
# - 使用两种方式导入包：
# - 方式1: `import my_package.string_utils`
# - 方式2: `from my_package import file_utils`
# - 测试两个模块的功能
#
# ## 要求
# - 创建完整的包结构
# - 正确处理异常情况
# - 编写清晰的文档字符串
import my_package.string_utils
from my_package import file_utils

if __name__ == '__main__':
    s = 'hello world!'
    print(my_package.string_utils.reverse_string(s))
    print(file_utils.read_first_line('test.txt'))
    print(file_utils.read_first_line('no.txt'))