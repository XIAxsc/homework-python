# 练习4：文件读取与统计

## 任务描述
# 1. 创建一个文本文件 `poem.txt`，写入以下内容：
# 春晓
# 春眠不觉晓，处处闻啼鸟。
# 夜来风雨声，花落知多少。
#
# 春夜喜雨
# 好雨知时节，当春乃发生。
# 随风潜入夜，润物细无声。
#
# 春日
# 胜日寻芳泗水滨，无边光景一时新。
# 等闲识得东风面，万紫千红总是春。
#
#
# 2. 编写程序 `poem_analyzer.py` 读取该文件，统计：
# - 总行数
# - 总字符数（不含换行符）
# - 包含"春"字的行数
# - 包含"春"字的字符数（整篇文件中"春"字出现的次数）
# - 每行的字符数
#
# 3. 将统计结果写入到 `poem_statistics.txt` 文件中
#
# ## 要求
# - 使用 `with` 语句处理文件
#     - 正确处理中文字符统计
# - 输出格式清晰美观
# - 统计结果同时输出到屏幕和文件
if __name__ == '__main__':
    line_count = 0
    chars = 0
    char_line_count = 0
    char_count = 0
    line_chars = []
    with open('poem.txt','r',encoding='utf-8') as f1:
        lines = []
        while True:
            line = f1.readline()
            if not line:
                break
            lines.append(line)
            chars += len(line.strip())
            line_count += 1
            if '春' in line:
                char_line_count += 1
                char_count += line.count('春')
            line_chars.append(len(line))

    with open("poem_statistics.txt",'w',encoding='utf-8') as f2:
        f2.write(f'总行数：{line_count}\n总字符数：{chars}\n包含"春"字的行数：{char_line_count}\n'
                 f'包含"春"字的字符数：{char_count}\n')
        i = 0
        for l in line_chars:
            f2.write(f'第{i+1}行的字符数：{l}\n')
            i += 1
    print('==========统计信息==========')
    print(f'总行数：{line_count}\n总字符数：{chars}\n包含"春"字的行数：{char_line_count}\n'
          f'包含"春"字的字符数：{char_count}')
    i = 0
    for l in line_chars:
        print(f'第{i+1}行的字符数：{l}')
        i += 1