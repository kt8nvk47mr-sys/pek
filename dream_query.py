import os
path = r'C:\Users\Epoly\.local\share\mimocode\memory\projects\19b74bce-dfe0-4534-92dd-3f349e7dd304\MEMORY.md'
with open(path, 'r', encoding='utf-8') as f:
    content = f.read()
lines = content.split('\n')
print(f'Lines: {len(lines)}')
print(f'Size: {len(content.encode("utf-8"))} bytes')
print(f'Size KB: {len(content.encode("utf-8"))/1024:.1f}')
