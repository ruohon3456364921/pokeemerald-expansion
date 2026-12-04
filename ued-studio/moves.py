# -*- coding: utf-8 -*-
"""招式数据读写：src/data/moves_info.h 的 gMovesInfo[] 数组。

原则同其它模块：
  * 只改目标条目的目标字段行，其它行/条目逐字保留；
  * 不认识的字段（argument、additionalEffects、battleAnimScript…）一律只读；
  * 解析不了就报错，不猜。
"""
from __future__ import annotations

import re
from typing import Dict, List, Optional

MOVES_FILE = "src/data/moves_info.h"

MON_START = re.compile(r'^\s*\[(MOVE_[A-Z0-9_]+)\]\s*=\s*$')
BLOCK_OPEN = re.compile(r'^\s*\{\s*$')
FIELD_RE = re.compile(r'^(\s*)\.([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*?)\s*$')
NAME_RE = re.compile(r'COMPOUND_STRING\(\s*"((?:[^"\\]|\\.)*)"\s*\)', re.S)

# 数值字段：名字 -> (最小值, 最大值)
NUM_FIELDS = {
    "power": (0, 511),
    "accuracy": (0, 100),
    "pp": (0, 40),
    "priority": (-7, 7),
    "criticalHitStage": (0, 3),
    "strikeCount": (1, 15),
}
# 枚举字段
ENUM_FIELDS = ("effect", "type", "category", "target")
# 布尔字段：名字 -> (分组, 中文说明)
BOOL_FIELDS = {
    # 接触与判定
    "makesContact": ("判定", "接触（可触发静电/尖刺等）"),
    "punchingMove": ("判定", "拳类"),
    "bitingMove": ("判定", "咬类"),
    "slicingMove": ("判定", "切类"),
    "pulseMove": ("判定", "波动类"),
    "EnergyMove": ("判定", "能量类"),
    "soundMove": ("判定", "声音类"),
    "ballisticMove": ("判定", "弹类"),
    "powderMove": ("判定", "粉末类"),
    "danceMove": ("判定", "舞蹈类"),
    "windMove": ("判定", "风类"),
    "explosion": ("判定", "爆炸类（触发湿气等）"),
    "hammerMove": ("判定", "锤类"),
    "DrillMove": ("判定", "钻类"),
    "healingMove": ("判定", "回复招式"),
    "ignoresProtect": ("判定", "无视守住/保护"),
    "magicCoatAffected": ("判定", "可被魔法反射"),
    "snatchAffected": ("判定", "可被抢夺"),
    "ignoresSubstitute": ("判定", "无视替身"),
    "ignoresTargetAbility": ("判定", "无视目标特性"),
    "ignoresTargetDefenseEvasionStages": ("判定", "无视防御/闪避等级"),
    "ignoresKingsRock": ("判定", "不受王者之证影响"),
    "forcePressure": ("判定", "额外消耗对手 PP"),
    "cantUseTwice": ("判定", "不能连续使用"),
    "minimizeDoubleDamage": ("判定", "对变小目标双倍伤害"),
    "validApprenticeMove": ("判定", "可被学徒使用"),
    # 天气 / 地形
    "alwaysHitsInRain": ("天气与场地", "雨天必中"),
    "accuracy50InSun": ("天气与场地", "晴天命中减半"),
    "alwaysHitsInHailSnow": ("天气与场地", "冰雹/雪天必中"),
    "thawsUser": ("天气与场地", "使用时解除自身冰冻"),
    "damagesUnderground": ("天气与场地", "可打中潜水/挖洞"),
    "damagesUnderwater": ("天气与场地", "可打中潜水"),
    "damagesAirborne": ("天气与场地", "可打中飞翔/弹跳"),
    "damagesAirborneDoubleDamage": ("天气与场地", "打空中目标双倍"),
    "ignoreTypeIfFlyingAndUngrounded": ("天气与场地", "对未接地目标无视属性"),
    # 命中条件
    "alwaysHitsOnSameType": ("命中条件", "同属性时必中"),
    "noAffectOnSameTypeTarget": ("命中条件", "对同属性目标无效"),
    "accDecreaseIfUserNotSameType": ("命中条件", "非同属性时命中下降"),
    "alwaysCriticalHit": ("命中条件", "必定要害"),
    "multiHit": ("命中条件", "多段攻击（覆盖 strikeCount）"),
    # 禁止项
    "gravityBanned": ("禁止项", "重力下禁止使用"),
    "mirrorMoveBanned": ("禁止项", "不能被鹦鹉学舌"),
    "meFirstBanned": ("禁止项", "不能被抢先"),
    "mimicBanned": ("禁止项", "不能被模仿"),
    "metronomeBanned": ("禁止项", "不能被挥指抽到"),
    "copycatBanned": ("禁止项", "不能被模仿（Copycat）"),
    "assistBanned": ("禁止项", "不能被协助"),
    "sleepTalkBanned": ("禁止项", "不能被梦话挑中"),
    "instructBanned": ("禁止项", "不能被指挥"),
    "encoreBanned": ("禁止项", "不能被再来一次"),
    "parentalBondBanned": ("禁止项", "亲子爱不追加第二击"),
    "skyBattleBanned": ("禁止项", "空中战禁用"),
    "sketchBanned": ("禁止项", "不能被写生"),
    "dampBanned": ("禁止项", "湿气下禁用"),
}
FLAG_DISCOVER_RE = re.compile(r'^(?:bool32|u32)\s+([A-Za-z_][A-Za-z0-9_]*)\s*:\s*1\s*;')


def discover_flags(struct_text: str):
    """从 struct MoveInfo 的顶层位域里发现标记字段。

    只取结构体顶层（union 内部的不算）；padding 忽略。
    没在 BOOL_FIELDS 里登记的新字段会归到「自定义」组，标签用字段名。
    """
    m = re.search(r'struct MoveInfo\s*\{(.*?)\n\};', struct_text, re.S)
    if not m:
        return []
    out, depth = [], 0
    for line in m.group(1).split("\n"):
        depth += line.count("{") - line.count("}")
        if depth != 0:
            continue
        fm = FLAG_DISCOVER_RE.match(line.strip())
        if not fm:
            continue
        key = fm.group(1)
        if key.startswith("padding"):
            continue
        group, label = BOOL_FIELDS.get(key, ("自定义（结构体新增）", key))
        out.append((key, group, label))
    return out


# 只读展示（不提供编辑）
READONLY_FIELDS = ("description", "argument", "additionalEffects",
                   "battleAnimScript", "zMove", "contestEffect",
                   "contestCategory", "contestComboStarterId",
                   "contestComboMoves")


def split_lines(text: str) -> List[str]:
    return text.split("\n")


def _strip_literals(line: str) -> str:
    out = []
    i, n = 0, len(line)
    while i < n:
        c = line[i]
        if c == '"':
            i += 1
            while i < n:
                if line[i] == "\\":
                    i += 2
                    continue
                if line[i] == '"':
                    i += 1
                    break
                i += 1
            out.append('""')
            continue
        if c == "/" and i + 1 < n and line[i + 1] == "/":
            break
        out.append(c)
        i += 1
    return "".join(out)


def _brace_delta(line: str) -> int:
    code = _strip_literals(line)
    return code.count("{") - code.count("}")


def read_moves(text: str):
    """解析成 [{symbol, start, end, fields:{name:{value,line,indent}}, order:[...]}]"""
    lines = split_lines(text)
    out = []
    i = 0
    while i < len(lines):
        m = MON_START.match(lines[i])
        if not m:
            i += 1
            continue
        start = i
        j = i + 1
        while j < len(lines) and not lines[j].strip():
            j += 1
        if j >= len(lines) or not lines[j].strip().startswith("{"):
            i += 1
            continue
        depth = _brace_delta(lines[j])
        fields, order = {}, []
        k = j + 1
        while k < len(lines) and depth > 0:
            line = lines[k]
            if depth == 1:
                fm = FIELD_RE.match(line)
                if fm and not line.lstrip().startswith("//"):
                    indent, name, value = fm.groups()
                    fields[name] = {"value": value, "line": k, "indent": indent}
                    order.append(name)
            depth += _brace_delta(line)
            k += 1
        block_end = k - 1
        ordered = sorted(fields, key=lambda name: fields[name]["line"])
        for idx, name in enumerate(ordered):
            line = fields[name]["line"]
            stop = fields[ordered[idx + 1]]["line"] - 1 if idx + 1 < len(ordered) \
                else block_end - 1
            fields[name]["raw"] = "\n".join(lines[line:stop + 1])
        out.append({"symbol": m.group(1), "start": start, "end": block_end,
                    "fields": fields, "order": order})
        i = k
    return out


def _unescape(value: str) -> str:
    return value.replace('\\"', '"').replace("\\\\", "\\")


ESCAPES = {"n": "\n", "t": "\t", "r": "\r", "\\": "\\", '"': '"', "'": "'", "0": ""}


def unescape_c(text: str) -> str:
    return re.sub(r'\\(.)', lambda m: ESCAPES.get(m.group(1), m.group(1)), text)


def parse_description(block) -> str:
    """把 .description 的 COMPOUND_STRING 多行字面量拼成可读文本。"""
    field = block["fields"].get("description")
    if not field:
        return ""
    raw = field.get("raw") or field["value"]
    pieces = re.findall(r'"((?:[^"\\]|\\.)*)"', raw, re.S)
    return unescape_c("".join(pieces))


def parse_name(block) -> str:
    field = block["fields"].get("name")
    if not field:
        return ""
    m = NAME_RE.search(field["value"])
    return _unescape(m.group(1)) if m else field["value"]


def _num(fields, key):
    field = fields.get(key)
    if not field:
        return None
    raw = field["value"].strip().rstrip(",").strip()
    return int(raw) if re.fullmatch(r'-?\d+', raw) else None


def _bool(fields, key) -> Optional[bool]:
    field = fields.get(key)
    if not field:
        return False
    raw = field["value"].strip().rstrip(",").strip()
    if raw == "TRUE":
        return True
    if raw == "FALSE":
        return False
    return None


def move_view(block) -> dict:
    fields = block["fields"]
    nums = {key: _num(fields, key) for key in NUM_FIELDS}
    bools = {key: _bool(fields, key) for key in BOOL_FIELDS}
    enums = {}
    for key in ENUM_FIELDS:
        field = fields.get(key)
        enums[key] = field["value"].strip().rstrip(",").strip() if field else ""
    unsupported = [name for name in block["order"] if name not in
                   set(NUM_FIELDS) | set(ENUM_FIELDS) | set(BOOL_FIELDS)
                   and name != "name"]
    return {
        "symbol": block["symbol"],
        "name": parse_name(block),
        "descriptionText": parse_description(block),
        "numbers": nums,
        "bools": bools,
        "enums": enums,
        "readonly": {name: fields[name]["value"] for name in READONLY_FIELDS
                     if name in fields},
        "extraFields": unsupported,
        "editable": True,
    }


def validate_changes(changes: Dict[str, object], allowed_flags=None):
    clean = {}
    for key, value in (changes or {}).items():
        if key == "name":
            text = str(value or "").strip()
            if not text:
                raise ValueError("招式名称不能为空")
            if len(text) > 12:
                raise ValueError("招式名称最长 12 个字符（界面会显示不全）")
            if '"' in text or "\\" in text or "\n" in text:
                raise ValueError("招式名称里不能有引号、反斜杠或换行")
            clean["name"] = text
            continue
        if key in NUM_FIELDS:
            lo, hi = NUM_FIELDS[key]
            try:
                num = int(value)
            except (TypeError, ValueError):
                raise ValueError("%s 必须是整数" % key)
            if not lo <= num <= hi:
                raise ValueError("%s 必须在 %d..%d 之间" % (key, lo, hi))
            clean[key] = num
            continue
        if key in ENUM_FIELDS:
            text = str(value or "").strip()
            if not re.match(r'^[A-Z][A-Z0-9_]*$', text):
                raise ValueError("%s 必须是常量名" % key)
            clean[key] = text
            continue
        if key in BOOL_FIELDS or (allowed_flags is not None and key in allowed_flags):
            clean[key] = bool(value)
            continue
        raise ValueError("不支持的招式字段: %s" % key)
    return clean


def _render(key: str, value) -> str:
    if key == "name":
        return 'COMPOUND_STRING("%s")' % value
    if isinstance(value, bool):
        return "TRUE" if value else "FALSE"
    return str(value)


def apply_changes(text: str, symbol: str, changes: Dict[str, object],
                  allowed_flags=None) -> str:
    """只替换/插入目标条目的目标字段行。"""
    lines = split_lines(text)
    blocks = read_moves(text)
    block = next((b for b in blocks if b["symbol"] == symbol), None)
    if block is None:
        raise KeyError("找不到招式 %s" % symbol)
    clean = validate_changes(changes, allowed_flags)
    lines = list(lines)
    replacements = []   # (line_index, new_line)
    inserts = []        # (anchor_index, [lines]) 小到大插入
    field_anchor = None
    anchor_order = [n for n in ("category", "priority", "accuracy", "pp",
                                "target", "type", "power", "effect", "name")]
    for name in anchor_order:
        if name in block["fields"]:
            field_anchor = block["fields"][name]["line"]
            break
    for key, value in clean.items():
        field = block["fields"].get(key)
        rendered = _render(key, value)
        if field is None:
            # 缺省值等于“不写”，避免无意义的 diff
            if isinstance(value, bool) and not value:
                continue
            if not isinstance(value, bool) and str(rendered) in ("0", ""):
                continue
            anchor = field_anchor if field_anchor is not None else block["end"] - 1
            inserts.append((anchor, "        .%s = %s," % (key, rendered)))
            continue
        indent = field["indent"]
        raw = lines[field["line"]]
        comma = "," if raw.rstrip().endswith(",") else ""
        if key == "name":
            new_line = '%s.name = COMPOUND_STRING("%s")%s' % (indent, value, comma)
        else:
            new_line = "%s.%s = %s%s" % (indent, key, rendered, comma)
        replacements.append((field["line"], new_line))
    for line_no, new_line in replacements:
        lines[line_no] = new_line
    inserts.sort(key=lambda pair: pair[0])
    offset = 0
    for anchor, new_line in inserts:
        lines.insert(anchor + 1 + offset, new_line)
        offset += 1
    return "\n".join(lines)
