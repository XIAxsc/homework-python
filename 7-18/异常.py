def divide(a, b):
    try:
        assert b != 0,'被除数不能为0！'
        if b == 0:
            raise Exception('666，你把0当除数，诗人握持')
        result = a / b
        print("计算结果：", result)
    except ZeroDivisionError:
        # 捕获“除以零”异常
        print("错误：除数不能为0！")
    else:
        # 无异常时执行
        print("计算成功")
    finally:
        # 无论是否异常，都会执行
        print("除法运算结束\n")

if __name__ == '__main__':
    try:
        # 测试
        divide(6, 2)  # 无异常：计算结果：3.0 → 计算成功 → 除法运算结束
        divide(6, 0)  # 有异常：错误：除数不能为0！ → 除法运算结束
    except Exception as e:
        print(e)
