## 任务描述
# 1. 创建模块 `utils.py`，其中包含：
# - 函数 `greet(name)`：接收一个名字参数，返回问候语"Hello, [name]!"
# 2. 在 `utils.py` 中添加测试代码：
# - 当直接运行 `utils.py` 时，输出 "=== 测试模式 ===" 并测试 greet 函数
# - 当 `utils.py` 被导入时，不执行测试代码

def greet(name):
    print(f"Hello, {name}!")

if __name__ == '__main__':
    print("=== 测试模式 ===")
    greet('xsc')
    greet('csx')