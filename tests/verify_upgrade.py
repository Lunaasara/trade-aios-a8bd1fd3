#!/usr/bin/env python3
"""读者：两者。仓内真实安装升级演练，保存原始命令与输出，最后删除实例。"""
import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / '.tmp-test/upgrade-verify'
REPORT = ROOT / 'tests/UPGRADE-VERIFY.md'


def main():
    if WORK.exists():
        raise SystemExit('测试目录已存在，请先核对上次演练；本工具不覆盖。')
    WORK.mkdir(parents=True)
    transcript = ['# 真实安装与升级验收', '', '读者：两者。', '',
                  '本次使用当前工作目录源码，未运行 Git、未联网。所有测试实例均在 ./.tmp-test/ 内；演练结束删除。', '',
                  '以下为实际执行的原始命令、标准输出、标准错误与退出码。', '']

    def run(args):
        transcript.extend(['```sh', shlex.join(args), '```', '```text'])
        result = subprocess.run(args, cwd=ROOT, env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'),
                                capture_output=True, text=True, timeout=120)
        transcript.extend([result.stdout.rstrip(), result.stderr.rstrip(), f'退出码：{result.returncode}', '```', ''])
        if result.returncode:
            raise RuntimeError('验收命令失败：' + shlex.join(args))

    instance = './.tmp-test/upgrade-verify/instance'
    try:
        run(['python3', '-B', '-c', "from pathlib import Path; import json; data=json.loads(Path('examples/trade-answers.example.json').read_text()); data['tasks']=''; Path('.tmp-test/upgrade-verify/answers.json').write_text(json.dumps(data, ensure_ascii=False)); print('创建最小安装回答：本次不生成个人任务技能草稿')"])
        run(['python3', '-B', 'install/setup.py', '--target', instance,
             '--answers', './.tmp-test/upgrade-verify/answers.json'])
        mutate = '''from pathlib import Path
import json, hashlib
root = Path('.tmp-test/upgrade-verify/instance')
product = root / 'company-profile/product-master.md'
product.write_text(product.read_text() + '\\n用户修改：保留真实产品说明。\\n', encoding='utf-8')
manifest = json.loads(Path('install/seeds/manifest.json').read_text())
seed = root / manifest['cards'][0]['target']
seed.write_text(seed.read_text() + '\\n用户修改：保留我的种子纠正正文。\\n', encoding='utf-8')
answers = root / 'os/answers.json'
data = json.loads(answers.read_text())
data['automation_level'] = 'L2-only'
answers.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\\n', encoding='utf-8')
print('已改产品主表、种子卡；配置设为 L2-only')
'''
        run(['python3', '-B', '-c', mutate])
        run(['python3', '-B', instance + '/os/bin/customer.py', 'new', '升级验证客户', '--domain', 'upgrade.test'])
        capture = '''from pathlib import Path
import json, hashlib
root = Path('.tmp-test/upgrade-verify/instance')
manifest = json.loads(Path('install/seeds/manifest.json').read_text())
card = next(p for p in (root / 'os/clients').glob('*.md') if p.read_text().startswith('---'))
paths = ['company-profile/product-master.md', manifest['cards'][0]['target'], str(card.relative_to(root)), 'os/answers.json']
hashes = {p: hashlib.sha256((root / p).read_bytes()).hexdigest() for p in paths}
Path('.tmp-test/upgrade-verify/before.json').write_text(json.dumps(hashes, ensure_ascii=False, indent=2))
print(json.dumps(hashes, ensure_ascii=False, indent=2))
'''
        run(['python3', '-B', '-c', capture])
        run(['python3', '-B', 'install/setup.py', '--target', instance, '--upgrade'])
        verify = '''from pathlib import Path
import json, hashlib
root = Path('.tmp-test/upgrade-verify/instance')
before = json.loads(Path('.tmp-test/upgrade-verify/before.json').read_text())
for p, expected in before.items():
    actual = hashlib.sha256((root / p).read_bytes()).hexdigest()
    assert actual == expected, p
    print('PASS 保留原内容：' + p + ' SHA256=' + actual)
answers = json.loads((root / 'os/answers.json').read_text())
assert answers['automation_level'] == 'L2-only'
print('PASS 配置保持 L2-only')
manifest = json.loads(Path('install/seeds/manifest.json').read_text())
entry = manifest['cards'][0]
side = root / (entry['target'] + '.new')
assert side.read_bytes() == (Path('install/seeds') / entry['file']).read_bytes()
assert str(side.relative_to(root)) in (root / 'os/pending-merges.md').read_text()
print('PASS 官方种子另存 .md.new 并登记待合并')
print('真实全新安装 → 修改四项 → 当前源码升级：全部通过')
'''
        run(['python3', '-B', '-c', verify])
        transcript.extend(['验收结论：四项文件逐字节保留，配置仍为 L2-only；官方种子提供待合并稿。', ''])
    finally:
        shutil.rmtree(WORK)
        transcript.extend(['测试实例目录已删除：`./.tmp-test/upgrade-verify/`。其余测试临时目录在整项任务结束前统一删除。', ''])
        REPORT.write_text('\n'.join(transcript), encoding='utf-8')
    print('PASS 真实安装升级演练；原始命令与输出：tests/UPGRADE-VERIFY.md')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
