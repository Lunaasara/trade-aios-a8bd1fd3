#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读者：两者。离线检查 Markdown 断链、元数据及模板泄漏。
方法来源：project-kb-template/tools 的 check-links、wiki-lint、check-template-leakage；重写为 Python，不调用原 shell。
"""
import sys
sys.dont_write_bytecode = True
import re
from pathlib import Path
from urllib.parse import unquote, urlsplit
from customer import ChineseParser
from trade_common import ROOT, main_guard


def check(folder, blocklist=None, strict=False):
    errors=[]; ids={}; count=0
    blocked=[]
    if blocklist:
        blocked=[l.strip() for l in Path(blocklist).read_text(encoding='utf-8').splitlines() if l.strip() and not l.lstrip().startswith('#')]
    for path in sorted(Path(folder).rglob('*.md')):
        if any(x in {'.git','.tmp-test','node_modules','__pycache__'} for x in path.relative_to(Path(folder)).parts) or path.is_symlink(): continue
        count+=1; text=path.read_text(encoding='utf-8'); lines=text.splitlines()
        if text.startswith('---\n'):
            if '\n---' not in text[4:]: errors.append(f'{path}: frontmatter 未闭合')
            else:
                head=text.split('---',2)[1]; fields={}
                for line in head.splitlines():
                    if not line.strip() or line.lstrip().startswith('#'): continue
                    m=re.match(r'^([\w-]+):\s*(.*)$',line)
                    if not m:
                        if not line.startswith((' ','\t')): errors.append(f'{path}: frontmatter 行格式错误')
                        continue
                    if m[1] in fields: errors.append(f'{path}: 重复元数据 {m[1]}')
                    fields[m[1]]=m[2]
                for field in (('doc_id','title','description','status','updated') if strict else ()):
                    if not fields.get(field): errors.append(f'{path}: 缺少 frontmatter 字段 {field}')
                docid=fields.get('doc_id')
                if docid:
                    if not re.fullmatch(r'[a-z0-9][a-z0-9-]*',docid): errors.append(f'{path}: doc_id 格式错误')
                    if docid in ids: errors.append(f'{path}: doc_id 重复于 {ids[docid]}')
                    ids[docid]=path
        elif strict and path.name!='README.md': errors.append(f'{path}: 缺少 frontmatter')
        body=re.sub(r'```.*?```','',text,flags=re.S)
        for raw in re.findall(r'\[[^\]]*\]\(([^)]+)\)',body):
            raw=raw.strip(); raw=raw[1:raw.index('>')] if raw.startswith('<') and '>' in raw else raw.split(' "',1)[0]
            parsed=urlsplit(raw)
            if parsed.scheme or raw.startswith('#') or not parsed.path: continue
            dest=Path(unquote(parsed.path)); dest=dest if dest.is_absolute() else path.parent/dest
            if not dest.exists(): errors.append(f'{path}: 断链 {raw}')
            elif parsed.fragment and dest.suffix=='.md':
                headings=re.findall(r'^#+\s+(.+)$',dest.read_text(encoding='utf-8'),re.M)
                anchors={re.sub(r'[^\w\-\u3400-\u9fff ]','',h.lower()).replace(' ','-') for h in headings}
                if unquote(parsed.fragment) not in anchors: errors.append(f'{path}: 锚点不存在 {raw}')
        for token in blocked:
            if token in text: errors.append(f'{path}: 模板泄漏词 {token}')
        if re.search(r'\{\{[A-Z_][A-Z0-9_]*\}\}|YOUR_(?:COMPANY|NAME|DOMAIN)|<客户名称>',text): errors.append(f'{path}: 未替换模板占位符')
        if re.search(r'sk-[A-Za-z0-9_-]{20,}|ghp_[A-Za-z0-9_]{20,}|-----BEGIN (?:RSA |OPENSSH |EC )?PRIVATE KEY-----',text): errors.append(f'{path}: 疑似凭证泄漏')
    return count,errors


def main():
    p=ChineseParser(description=__doc__); p.add_argument('folder',nargs='?',default=str(ROOT/'trade/knowledge'))
    p.add_argument('--blocklist'); p.add_argument('--strict-frontmatter',action='store_true'); a=p.parse_args()
    if not Path(a.folder).is_dir(): raise ValueError('检查目录不存在')
    count,errors=check(a.folder,a.blocklist,a.strict_frontmatter)
    for e in errors: print(e)
    print(f'知识检查 {count} 份；问题 {len(errors)} 项'); return bool(errors)

if __name__ == '__main__': sys.exit(main_guard(main))
