## 任务描述
# 1. 创建一个模块 `math_tools.py`，其中包含两个函数：
# - `square(n)`: 返回数值的平方
# - `factorial(n)`: 返回数值的阶乘

def square(n):
    return n ** 2


def factorial(n):
    if n == 0 or n == 1:
        return 1
    return n * factorial(n - 1)

