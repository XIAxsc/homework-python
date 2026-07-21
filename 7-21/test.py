import os

if __name__ == '__main__':
    print(os.getcwd())
    f = open('day37.ipynb', 'r+', encoding='utf-8')

    while True:
        a = f.readline()
        if not a:
            break
        print(a,end='')


    f.close()
