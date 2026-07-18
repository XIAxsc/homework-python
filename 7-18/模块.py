import os

import numpy as np
import pandas as pd

if __name__ == '__main__':
    ary = np.array(4)
    print(os.getcwd())
    file = open('自定义异常.py','r+',encoding = 'utf-8')
    a = file.readline()
    print(a)

    file.close()

    m = 10
    n = 20
    print(type(m,n))