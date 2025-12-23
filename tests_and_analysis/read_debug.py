
try:
    with open('d:/code/gomoku/debug_output.txt', 'r', encoding='utf-8') as f:
        print(f.read())
except Exception as e:
    print(e)
    try:
        with open('d:/code/gomoku/debug_output.txt', 'r', encoding='mbcs') as f:
            print(f.read())
    except Exception as e2:
        print(e2)
