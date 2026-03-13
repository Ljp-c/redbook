#!/usr/bin/env python3
"""
彻底修复所有 Python 文件的编码问题
"""
import os
import re
from pathlib import Path

def clean_content(content):
    """清理内容中的非法字符"""
    # 移除所有非打印字符，保留换行符
    cleaned = ''
    for char in content:
        code = ord(char)
        # 保留基本字符、中文和换行
        if code < 128 or (0x4e00 <= code <= 0x9fff) or code in (0x0a, 0x0d):
            cleaned += char
        elif code == 0x09:  # tab
            cleaned += char
        elif code == 0xfffd:  # 替换字符
            cleaned += ''
        else:
            # 尝试保留其他可能的中文字符
            cleaned += char if code > 255 else ''
    return cleaned

def fix_file(filepath):
    """修复单个文件"""
    try:
        # 尝试多种编码读取
        content = None
        for encoding in ['utf-8', 'gbk', 'gb2312', 'latin-1', 'cp1252']:
            try:
                with open(filepath, 'r', encoding=encoding) as f:
                    content = f.read()
                break
            except:
                continue
        
        if content is None:
            print(f"Cannot read: {filepath}")
            return False
        
        # 清理内容
        cleaned = clean_content(content)
        
        # 检查是否包含 Python 文件的基本结构
        if 'def ' not in cleaned and 'class ' not in cleaned and 'import ' not in cleaned:
            print(f"Warning: {filepath} may be corrupted")
        
        # 写回 UTF-8
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(cleaned)
        
        # 验证语法
        try:
            compile(cleaned, filepath, 'exec')
            print(f"Fixed: {filepath}")
            return True
        except SyntaxError as e:
            print(f"Syntax error in {filepath}: {e.lineno}")
            return False
            
    except Exception as e:
        print(f"Error with {filepath}: {e}")
        return False

def main():
    src_dir = Path('src')
    fixed = 0
    failed = 0
    
    for filepath in src_dir.rglob('*.py'):
        if fix_file(filepath):
            fixed += 1
        else:
            failed += 1
    
    print(f"\nDone! Fixed: {fixed}, Failed: {failed}")

if __name__ == '__main__':
    main()
