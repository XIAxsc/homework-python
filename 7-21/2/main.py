# 3. 创建主程序 `main.py`：
# - 导入 `utils` 模块
# - 使用 `greet` 函数问候不同的名字

## 要求
# - 理解 `__name__` 属性的两种不同取值
# - 使用 `if __name__ == "__main__":` 来组织测试代码
# - 在测试代码中至少包含两个测试用例

import utils

if __name__ == '__main__':
    utils.greet('xsc')
    utils.greet('csx')