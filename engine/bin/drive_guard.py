#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Drive 回存守卫（应用层拦截）——母版保护与回存纪律的执行件。

定位（写死，不许拔高）：本脚本是**应用层拦截、非平台权限强制**。
- 它只能约束「经它执行」的回存路径；高权限账号绕开本脚本直调 Drive
  工具，本脚本拦不住——母版只读最终要靠平台权限层（团队真实账号权限
  实测与配置），那是后续权限层待办，不在本脚本能力内。
  官方边界参考：support.google.com/a/users/answer/12380484、
  support.google.com/drive/answer/14254362（Contributor 能编辑其可访问
  文件≠母版只读；普通继承权限不可单文件降级；limited-access 文件夹
  是平台级例外路线，Manager/群组/直接授权须按实际账号核）。
- 写前读 version/md5 只检**漂移**，不是原子锁，不宣称解决多人并发；
  同任务互斥靠任务登记（见 save），版本历史只算恢复手段、不算防错，
  不写进任何保护结论。

功能最小集：
  register-source  取源登记：源 fileId/父夹/版本/md5 写进任务记录。
  save             回存产物：只 create 新 fileId。前置写死：任务记录须
                   已有已登记且非空的 sources（未登记/空 sources 拒）；
                   强制调用与 check-workcopy 同一个前置函数（realpath 在
                   已知隔离 sandbox 内、软/硬链接指回源拒绝、不在
                   sandbox 拒）；源带本地快照的，save 前复核快照 hash
                   与登记绑定一致才许 create。产物名必须含 task 标识
                   （--name 无 task 标识直接拒），远端产物带真实
                   task＋owner 标记（appProperties guard_task/
                   guard_owner，实测 Drive 支持）。查重/恢复以远端
                   标记为准、不依赖本地 state：同任务同内容在位→返回
                   既有件（state 丢失/上次响应超时未落 state 也按标记
                   找回、不另建）；同名异任务/异内容/多件匹配→停为
                   冲突：不覆盖、不自动重复 create，候选只保留本地
                   文件，结论只许写冲突待人判。目标父夹是登记母版
                   夹→拒绝。create 入口写死：共享盘父夹默认首选支持
                   共享盘的 files create（带 supportsAllDrives），不许
                   先试普通上传撞 404 再回退（按当前共享盘 API 参数执行）。
  update           **本工具禁止**：一律拒绝并提示「续改请另存为新
                   任务成果（走 save create 新件）」，不透传、不覆盖
                   既有件。
  trash/delete/move
                   **本轮全禁**：不论目标 ID 是否在母版登记表，一律拒绝、
                   不透传（本轮无需这些能力）。
  publish-replace  **本轮只出方案、不执行**：只输出「待发布方案」（将换
                   哪件、源/目标 hash、影响面），不执行任何覆写；
                   --authorize 任意字符串不再构成放行。真正发布等受控
                   身份/可信批准后另验，本命令今晚不造权限平台。
  check-workcopy   同步目录假本地检查（改文件前跑）：Drive 桌面同步目录/
                   挂载盘里的文件看似本地、保存会同步回云端原件——「本地」
                   不等于安全。检查：①工作副本 realpath 须落在显式声明的
                   非同步任务沙箱目录内（--sandbox，可多次；路径实解析后
                   判定，不许凭观感）；②工作副本是符号链接、或与源同
                   inode（硬链接指回原件）→拒绝；③源 hash 随报告出，
                   --expect-source-sha 给了就核不变；④识别不了同步挂载
                   或路径独立性（未声明沙箱/同步根）→不声称本地安全，
                   降级结论＝「明确下载到已知隔离任务目录再改」。
                   环境分开：Muse 云端 workspace 与员工电脑本地是两个
                   端，本检查只对执行端本地路径负责，口径不跨端套用。

母版登记表：默认双落点解析——源码布局读包内
trade/company-profile/drive-master-registry.json，成员实例布局读
os/config/drive-master-registry.json（安装器复制的登记表单件）；
可用 --registry 或环境变量 DRIVE_GUARD_REGISTRY 覆盖。
**登记表缺失或结构不符（缺 masters 字段）＝拒绝执行**（不许当空名单
放行）；列表解析异常、分页 JSON 缺 files 字段同样拒绝（不当空结果）。

状态与锁：save 须强制带 --state 与 --record，register-source/update
须强制带 --record，缺失即拒。register/save/update 共用**同一把任务
锁**（锁文件恒为 record 路径＋.lock），record/state 在取得锁之后重新
load（锁前快照作废，等锁进程读到的是前者登记完的最新状态）。锁只
称「本执行环境内互斥」——跨主机锁未实现、显名受限，不称互斥/幂等
已全局实现。恢复靠远端标记：产物 appProperties 带 guard_task/
guard_owner＋名含 task 标识，重启/丢 state 后按标记找回 holder，
不依赖本地 state。

漂移比较口径：用已登记 version 比；version 不可比时退 md5、再退
headRevisionId；三者都不可比→显名「未判」并拒绝，不许默认通过。

退出码：0 成功/既有件/方案输出；2 Drive CLI 错误/回读不一致；
3 拒绝（MASTER_PROTECTED／CAPABILITY_DISABLED 等）；
4 CONFLICT 冲突（候选只保留本地＋报告，待人判）；5 DRIFT 源漂移/未判停手；6 用法错误。
结论一律以 stdout 的 JSON 为准，退出码只是出口信号。
"""
from platform_compat import configure_output, lock_stream
configure_output()
import hashlib
import json
import os
import subprocess
import sys
from datetime import datetime, timezone

CLI = os.environ.get("GWS_CLI", "/opt/hatch/bin/hatch_gws_cli")
HERE = os.path.dirname(os.path.abspath(__file__))
def default_registry_path(unit="trade"):
    if unit != "trade":
        from trade_common import unit_dir
        return str(unit_dir(unit) / "company-profile/drive-master-registry.json")
    """默认登记表双落点（第 18 项装后实测后定）：候选树/源码布局＝
    HERE/../../trade/company-profile/（树根事实包旁）；成员实例布局＝
    HERE/../config/（安装器把登记表单件复制到 os/config/）。先到先用；
    两处都无→返回源码布局路径，由 REGISTRY_MISSING 显名拒绝。"""
    cands = [os.path.join(HERE, "..", "..", "trade", "company-profile",
                          "drive-master-registry.json"),
             os.path.join(HERE, "..", "config",
                          "drive-master-registry.json")]
    for c in cands:
        if os.path.exists(c):
            return c
    return cands[0]


DEFAULT_REGISTRY = default_registry_path()


def now():
    return datetime.now(timezone.utc).isoformat()


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def md5_file(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def run_cli(args):
    p = subprocess.run([CLI, "drive"] + args, capture_output=True, text=True, encoding="utf-8")
    if p.returncode != 0:
        return None, (p.stderr or p.stdout or "").strip()
    out = (p.stdout or "").strip()
    if not out:
        return {}, None
    try:
        return json.loads(out), None
    except json.JSONDecodeError:
        return {"raw": out}, None


def get_meta(file_id):
    params = {"fileId": file_id, "supportsAllDrives": True,
              "fields": "id,name,mimeType,md5Checksum,version,headRevisionId,parents,trashed,appProperties"}
    return run_cli(["files", "get", "--params", json.dumps(params)])


def q_escape(value):
    """Drive query 字面量转义：反斜杠与单引号，正常文件名不许因此失败。"""
    return str(value).replace("\\", "\\\\").replace("'", "\\'")


def list_children(parent_id, name=None):
    q = f"'{q_escape(parent_id)}' in parents and trashed = false"
    if name:
        q += f" and name = '{q_escape(name)}'"
    params = {"q": q, "supportsAllDrives": True,
              "includeItemsFromAllDrives": True, "corpora": "allDrives",
              "fields": "files(id,name,md5Checksum,parents,appProperties)"}
    res, err = run_cli(["files", "list", "--params", json.dumps(params),
                        "--page-all"])
    if err:
        return None, err
    files = []
    if isinstance(res, dict) and "files" in res:
        files = res["files"]
    elif isinstance(res, dict) and "raw" in res:
        for line in res["raw"].splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                page = json.loads(line)
            except json.JSONDecodeError:
                return None, "列表解析异常：分页输出含不可解析行，拒绝执行"
            if not isinstance(page, dict):
                return None, "列表解析异常：分页输出结构不符，拒绝执行"
            if "files" not in page:
                return None, "列表解析异常：分页 JSON 缺 files 字段，拒绝执行（不当空结果）"
            files.extend(page["files"])
    else:
        return None, "列表解析异常：输出既无 files 也无分页原文，拒绝执行"
    return files, None


def create_file(parent_id, name, local_path, app_props=None):
    body = {"name": name, "parents": [parent_id]}
    if app_props:
        body["appProperties"] = app_props
    return run_cli(["files", "create", "--json", json.dumps(body),
                    "--upload", local_path,
                    "--params", json.dumps({"supportsAllDrives": True})])


def workcopy_check(file_path, source_path=None, sandboxes=None,
                   expect_source_sha=None):
    """第 14J 前置检查（check-workcopy 与 save 共用同一函数，写死）：
    返回 (status, report)，status ∈ ok/refused/stopped/downgraded。
    ①realpath 须落在显式声明的非同步沙箱内；②符号链接、或与源同 inode
    （硬链接指回原件）→refused；③给了 expect_source_sha 就核源 hash 不变。
    未声明沙箱→downgraded（不声称本地安全）。"""
    real = os.path.realpath(file_path)
    is_link = os.path.islink(file_path)
    report = {"file": file_path, "realpath": real, "is_symlink": is_link,
              "inode": os.stat(file_path).st_ino,
              "nlink": os.stat(file_path).st_nlink,
              "sandbox_roots": [os.path.realpath(s) for s in (sandboxes or [])]}
    if source_path:
        report["source"] = {"path": source_path,
                            "realpath": os.path.realpath(source_path),
                            "sha256": sha256_file(source_path),
                            "inode": os.stat(source_path).st_ino}
    if is_link:
        return "refused", {**report, "code": "LINK_TO_SOURCE",
                           "error": "工作副本是符号链接，可能指回母版/同步原件，拒绝"}
    if source_path and os.stat(file_path).st_ino == os.stat(source_path).st_ino:
        return "refused", {**report, "code": "HARDLINK_TO_SOURCE",
                           "error": "工作副本与源同 inode（硬链接指回原件），改它等于改原件，拒绝"}
    if source_path and expect_source_sha and \
            report["source"]["sha256"] != expect_source_sha:
        return "stopped", {**report, "code": "SOURCE_CHANGED",
                           "error": "源 hash 与登记快照不一致，原件已被动过，停手待人判"}
    roots = report["sandbox_roots"]
    if not roots:
        return "downgraded", {**report, "code": "SANDBOX_UNKNOWN",
                              "error": "未声明非同步任务沙箱目录，无法识别同步挂载/路径独立性，不声称本地安全；降级：明确下载到已知隔离任务目录再改"}
    if not any(real == s or real.startswith(s + os.sep) for s in roots):
        return "refused", {**report, "code": "OUTSIDE_SANDBOX",
                           "error": "工作副本 realpath 不在声明的任务沙箱目录内，拒绝（同步目录/挂载盘里的『本地』文件保存会同步回云端原件）"}
    return "ok", {**report,
                  "note": "realpath 在沙箱内、非链接、与源不同 inode；源 hash 见报告，执行后须再核一次不变"}


def load_json(path, default):
    if path and os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    return default


def store_json(path, data):
    if path:
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=1)


def load_registry(path):
    reg = load_json(path, None)
    if not isinstance(reg, dict) or "masters" not in reg:
        return None  # 结构不符（缺 masters 字段）→调用方拒绝执行
    return {m["fileId"]: m for m in reg["masters"]}


def emit(obj, code):
    print(json.dumps(obj, ensure_ascii=False))
    sys.exit(code)


def main(argv):
    import argparse
    from trade_common import unit_dir, unit_state_dir, unit_registry, resolve_unit, ROOT
    pre = argparse.ArgumentParser(add_help=False)
    pre.add_argument("--unit", default=None)
    scope, remainder = pre.parse_known_args(argv[1:])
    argv = [argv[0], *remainder]
    if len(argv) < 2:
        print(__doc__)
        return 6
    cmd = argv[1]
    unit = resolve_unit(scope.unit, write=cmd in ("save", "register-source", "update"))
    directory = unit_dir(unit)
    opts = {}
    flags = set()
    rest = argv[2:]
    i = 0
    while i < len(rest):
        a = rest[i]
        if a.startswith("--") and i + 1 < len(rest) and not rest[i + 1].startswith("--"):
            opts[a[2:]] = rest[i + 1]
            i += 2
        elif a.startswith("--"):
            flags.add(a[2:])
            i += 1
        else:
            i += 1
    reg_path = opts.get(
        "registry", os.environ.get("DRIVE_GUARD_REGISTRY")
        or default_registry_path(unit))
    if cmd != "check-workcopy" and not os.path.exists(reg_path):
        emit({"status": "refused", "code": "REGISTRY_MISSING",
              "error": f"母版登记表缺失（{reg_path}），拒绝执行（不许当空名单放行）"}, 6)
    # 可选部不得借主部登记表或状态执行；默认旧路径保持兼容。
    from pathlib import Path
    for raw in (reg_path, opts.get('record'), opts.get('state')):
        if not raw: continue
        resolved = Path(raw).expanduser().resolve()
        for row in unit_registry()['units']:
            other = (ROOT / row['dir']).resolve()
            if row['id'] != unit and (resolved == other or other in resolved.parents):
                emit({'status':'refused','error':'路径属于其他业务部'},6)
        if unit != 'trade' and not any(base == resolved or base in resolved.parents for base in (directory, unit_state_dir(unit))):
            emit({'status':'refused','error':'本部登记和运行记录须在本部目录'},6)
    registry = load_registry(reg_path)
    if cmd != "check-workcopy" and registry is None:
        emit({"status": "refused", "code": "REGISTRY_INVALID",
              "error": f"母版登记表结构不符（缺 masters 字段）：{reg_path}，拒绝执行（不当空名单放行）"}, 6)
    record_path = opts.get("record")
    state_path = opts.get("state")
    if cmd in ("save", "register-source", "update") and not record_path:
        emit({"error": f"{cmd} 须强制带 --record（任务记录），缺失即拒"}, 6)
    if cmd == "save" and not state_path:
        emit({"error": "save 须强制带 --state（任务互斥状态），缺失即拒"}, 6)
    # 统一任务锁（写死）：register/save/update 共用同一把锁——锁文件恒为
    # record 路径＋.lock，不许 save 用 state 锁、update 用 record 锁两套。
    # record/state 必须在取得锁之后重新 load（锁前快照作废），等锁进程
    # 拿到的永远是前者登记完的最新状态。本执行环境内互斥（flock 本地
    # 文件），跨主机锁未实现——不称全局互斥。进程退出即释放。
    lock_fd = None
    if cmd in ("save", "register-source", "update"):
        lock_path = os.path.abspath(record_path) + ".lock"
        os.makedirs(os.path.dirname(lock_path), exist_ok=True)
        lock_fd = open(lock_path, "a+b")
        lock_stream(lock_fd)
    record = load_json(record_path, {"sources": [], "saves": [], "events": []})
    state = load_json(state_path, {})

    def save_record():
        record["events"].append({"at": now(), "cmd": cmd})
        store_json(record_path, record)

    if cmd == "register-source":
        fid = opts.get("file-id")
        if not fid:
            emit({"error": "缺少 --file-id"}, 6)
        meta, err = get_meta(fid)
        if err:
            emit({"error": f"取源读元数据失败：{err}"}, 2)
        entry = {"fileId": fid, "name": meta.get("name"),
                 "parents": meta.get("parents"), "md5": meta.get("md5Checksum"),
                 "version": meta.get("version"),
                 "headRevisionId": meta.get("headRevisionId"),
                 "registered_at": now(), "task": opts.get("task"),
                 "owner": opts.get("owner")}
        if opts.get("snapshot"):
            # 源本地快照 hash 绑定：save 时复核快照未变才许 create
            entry["snapshot_path"] = opts["snapshot"]
            entry["snapshot_sha256"] = sha256_file(opts["snapshot"])
        record["sources"].append(entry)
        save_record()
        emit({"status": "registered", "source": entry}, 0)

    if cmd == "save":
        task, owner = opts.get("task"), opts.get("owner")
        parent, local = opts.get("parent"), opts.get("file")
        if not (task and owner and parent and local):
            emit({"error": "save 须带 --task --owner --parent --file"}, 6)
        if parent in registry:
            emit({"status": "refused", "code": "MASTER_PROTECTED",
                  "error": f"目标父夹 {parent} 在母版登记表内（{registry[parent].get('name')}），禁止经回存路径写入母版夹"}, 3)
        # 强制链 0/3：已登记源（写死）——未登记源/空 sources 一律拒
        sources = record.get("sources", [])
        if not sources:
            emit({"status": "refused", "code": "NO_SOURCE_REGISTERED",
                  "error": "任务记录里没有已登记源（sources 为空）：先 register-source 登记取源，才许 save"}, 3)
        # 产物名必须带 task 标识（恢复按标记找回的前提），无标识直接拒
        name = opts.get("name") or f"{task}__{os.path.basename(local)}"
        if task not in name:
            emit({"status": "refused", "code": "NAME_WITHOUT_TASK_MARK",
                  "error": f"产物名「{name}」不带 task 标识（{task}），拒绝：远端产物须带 task＋owner 标记（appProperties）且名含 task，重试/恢复按标记找回"}, 6)
        # 强制链 1/3：前置工作副本核——与 check-workcopy 同一个函数
        # （第 14J），不再是可选独立命令：实际路径核（realpath 在已知
        # 隔离 sandbox 内、软/硬链接指回源拒绝）；源本地快照 hash 绑定
        # 后才许 create（快照已变＝停手）。不在 sandbox 一律拒。
        sandboxes = [s for s in opts.get("sandbox", "").split(":") if s]
        snap_sources = [s for s in sources if s.get("snapshot_path")]
        for s in snap_sources:
            if sha256_file(s["snapshot_path"]) != s.get("snapshot_sha256"):
                emit({"status": "stopped", "code": "SNAPSHOT_DRIFT",
                      "error": f"源 {s['fileId']} 的本地快照 hash 与登记绑定不一致，快照已被动过，停手待人判"}, 5)
        origin = snap_sources[0]["snapshot_path"] if snap_sources else None
        wstatus, wreport = workcopy_check(local, origin, sandboxes)
        if wstatus != "ok":
            emit({"status": "refused", "code": wreport.get("code"),
                  "error": f"前置工作副本核未过（{wstatus}）：{wreport.get('error')}",
                  "workcopy_report": wreport}, 3)
        # 强制链 2/3：源漂移核（只检漂移，不作并发锁）
        # 比较口径：已登记 version 优先；不可比退 md5、再退 headRevisionId；
        # 三者都不可比 → 显名未判并拒绝，不许默认通过。
        for src in record.get("sources", []):
            meta, err = get_meta(src["fileId"])
            if err:
                emit({"error": f"漂移检查读源失败：{err}"}, 2)
            compared = None
            if src.get("version") and meta.get("version"):
                compared = ("version", src["version"], meta["version"])
            elif src.get("md5") and meta.get("md5Checksum"):
                compared = ("md5", src["md5"], meta["md5Checksum"])
            elif src.get("headRevisionId") and meta.get("headRevisionId"):
                compared = ("headRevisionId", src["headRevisionId"],
                            meta["headRevisionId"])
            if compared is None:
                emit({"status": "stopped", "code": "DRIFT_UNJUDGED",
                      "error": f"源 {src['fileId']}（{src.get('name')}）登记与当前元数据都缺可比字段（version/md5/headRevisionId），漂移未判，拒绝默认通过"}, 5)
            if compared[1] != compared[2]:
                emit({"status": "stopped", "code": "DRIFT",
                      "error": f"源 {src['fileId']}（{src.get('name')}）自登记后已变化（{compared[0]} 不一致），停手待人判"}, 5)
        local_md5 = md5_file(local)
        key = f"{parent}/{name}"
        children, err = list_children(parent, name)
        if err:
            emit({"error": f"查重 list 失败：{err}"}, 2)
        # 恢复/查重以远端标记为准（写死）：holder 看 appProperties 的
        # guard_task/guard_owner，不依赖本地 state（state 只是缓存）。
        # state 丢失、或上次上传成功但响应超时未落 state，重跑时按标记
        # 找回既有件、不另建；同名多件匹配＝停为冲突。
        if children:
            def marker(f):
                return (f.get("appProperties") or {})
            mine = [f for f in children
                    if marker(f).get("guard_task") == task
                    and f.get("md5Checksum") == local_md5]
            if len(mine) == 1 and len(children) == 1:
                emit({"status": "existing", "fileId": mine[0]["id"],
                      "name": name,
                      "recovered_by": "remote-marker(appProperties)",
                      "note": "按远端标记找回同任务同内容既有件，返回既有件、未重传（不依赖本地 state）"}, 0)
            holder0 = marker(children[0])
            report = {"type": "save-conflict", "at": now(), "parent": parent,
                      "name": name,
                      "existing_fileIds": [f["id"] for f in children],
                      "existing_md5s": [f.get("md5Checksum") for f in children],
                      "holder": {"task": holder0.get("guard_task"),
                                 "owner": holder0.get("guard_owner")},
                      "challenger_task": task, "challenger_owner": owner,
                      "local_md5": local_md5,
                      "local_candidate_file": local,
                      "rule": "同名异任务/异内容/多件匹配不得覆盖；冲突分支不自动重复 create，候选只保留本地文件，结论只许写冲突待人判"}
            record.setdefault("conflicts", []).append(report)
            save_record()
            emit({"status": "conflict", "code": "CONFLICT",
                  "conflict_report": report}, 4)
        created, err = create_file(parent, name, local,
                                   {"guard_task": task, "guard_owner": owner})
        if err:
            emit({"error": f"create 失败：{err}"}, 2)
        # 强制链 3/3：上传后回读比对——回读 meta/hash 与本地不一致不报成功
        back, berr = get_meta(created.get("id"))
        if berr:
            emit({"error": f"上传后回读失败（不报成功）：{berr}"}, 2)
        if back.get("md5Checksum") != local_md5:
            emit({"status": "failed", "code": "READBACK_MISMATCH",
                  "error": f"上传后回读 md5（{back.get('md5Checksum')}）与本地（{local_md5}）不一致，不报成功、不登记",
                  "created_fileId": created.get("id")}, 2)
        back_marker = back.get("appProperties") or {}
        if back_marker.get("guard_task") != task or \
                back_marker.get("guard_owner") != owner:
            emit({"status": "failed", "code": "MARKER_MISMATCH",
                  "error": "上传后回读 appProperties 标记（guard_task/guard_owner）与本任务不一致，不报成功、不登记（恢复标记不可靠）",
                  "created_fileId": created.get("id")}, 2)
        state[key] = {"task": task, "owner": owner, "at": now(),
                      "fileId": created.get("id")}
        store_json(state_path, state)
        entry = {"fileId": created.get("id"), "name": name, "parent": parent,
                 "md5": local_md5, "sha256": sha256_file(local),
                 "task": task, "owner": owner, "at": now()}
        record["saves"].append(entry)
        save_record()
        emit({"status": "created", "save": entry}, 0)

    if cmd == "update":
        # 本工具禁止（第 16 项）：不许保留声明保护却透传的 update。
        emit({"status": "refused", "code": "CAPABILITY_DISABLED",
              "error": "update 本轮直接禁：既有件不许覆盖，续改请另存为新任务成果（走 save create 新件）"}, 3)

    if cmd in ("trash", "delete", "move"):
        emit({"status": "refused", "code": "CAPABILITY_DISABLED",
              "error": f"{cmd} 本轮全禁：不论目标是否在母版登记表一律拒绝、不透传（本轮无需这些能力）"}, 3)

    if cmd == "check-workcopy":
        f = opts.get("file")
        if not f:
            emit({"error": "check-workcopy 须带 --file"}, 6)
        sandboxes = [s for s in opts.get("sandbox", "").split(":") if s]
        status, report = workcopy_check(f, opts.get("source"), sandboxes,
                                        opts.get("expect-source-sha"))
        report["status"] = status
        emit(report, {"ok": 0, "refused": 3, "stopped": 5,
                      "downgraded": 4}[status])

    if cmd == "publish-replace":
        # 本轮只出「待发布方案」、不执行任何覆写（第 15 项）：
        # --authorize 任意字符串不再构成放行；真正发布等受控身份/可信
        # 批准后另验，本命令不造权限平台。
        fid = opts.get("file-id")
        if not fid or not opts.get("file"):
            emit({"error": "publish-replace 须带 --file-id --file"}, 6)
        if fid not in registry:
            emit({"error": f"{fid} 不在母版登记表内，不走发布入口（新件走 save create；续改只限本任务已登记工作产物走 update）"}, 6)
        meta, err = get_meta(fid)
        if err:
            emit({"error": f"读母版当前元数据失败：{err}"}, 2)
        local = opts["file"]
        plan = {"status": "plan_only", "executed": False,
                "will_replace": {"fileId": fid,
                                 "name": registry[fid].get("name"),
                                 "current_md5": meta.get("md5Checksum"),
                                 "current_version": meta.get("version"),
                                 "current_headRevisionId": meta.get("headRevisionId")},
                "source": {"file": local, "md5": md5_file(local),
                           "sha256": sha256_file(local)},
                "impact": "执行后该母版内容被源文件覆写；旧内容仅靠 Drive 版本历史恢复；所有引用该母版的成员/流程即时受影响",
                "authorize_supplied": bool(opts.get("authorize")),
                "note": "本轮限制：publish-replace 只输出待发布方案、不执行覆写；--authorize 不再构成放行。真正发布等受控身份/可信批准后另验。"}
        emit(plan, 0)

    print(__doc__)
    return 6


if __name__ == "__main__":
    sys.exit(main(sys.argv))
