#!/usr/bin/env python3
"""
批量修复文件编码问题
将 GBK/ANSI 编码的文件转换为 UTF-8
"""
import os
from pathlib import Path

def fix_file_encoding(filepath):
    """尝试修复单个文件的编码"""
    encodings = ['gbk', 'gb2312', 'cp936', 'latin-1']
    
    for encoding in encodings:
        try:
            with open(filepath, 'r', encoding=encoding) as f:
                content = f.read()
            
            # 写回 UTF-8
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            
            print(f"Fixed: {filepath} (was {encoding})")
            return True
        except:
            continue
    
    print(f"Failed: {filepath}")
    return False

def main():
    src_dir = Path('src')
    fixed_count = 0
    failed_count = 0
    
    for filepath in src_dir.rglob('*.py'):
        try:
            # 尝试以 UTF-8 读取
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 检查是否包含乱码
            if '\ufffd' in content:
                if fix_file_encoding(filepath):
                    fixed_count += 1
                else:
                    failed_count += 1
        except UnicodeDecodeError:
            # 不是 UTF-8，尝试修复
            if fix_file_encoding(filepath):
                fixed_count += 1
            else:
                failed_count += 1
        except Exception as e:
            print(f"Error with {filepath}: {e}")
            failed_count += 1
    
    print(f"\nDone! Fixed: {fixed_count}, Failed: {failed_count}")

if __name__ == '__main__':
    main()
