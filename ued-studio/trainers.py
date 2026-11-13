# -*- coding: utf-8 -*-
"""普通 NPC 训练家队伍读写：src/data/trainers.party（Showdown 风格文本）。

设计原则：
  * 只重排被编辑的那个训练家块，其它块逐字保留；
  * 块内没改的行原样输出（保留原始写法与顺序），只有被改/新增的行重新生成；
  * 解析不了的块标记为只读，不猜。
"""
from __future__ import annotations

import os
import re
from typing import Dict, List, Optional

PARTY_FILE = os.path.join("src", "data", "trainers.party")

TRAINER_HEAD = re.compile(r"^=== (TRAINER_[A-Z0-9_]+) ===\s*$")
PROP_RE = re.compile(r"^([A-Za-z][A-Za-z ]*?):\s*(.*)$")
MOVE_RE = re.compile(r"^-\s+(.+?)\s*$")

TRAINER_KEYS = [
    "Name", "Class", "Pic", "Gender", "Music", "Items", "Double Battle",
    "AI", "Mugshot", "Multi Party", "Difficulty", "Party Size",
    "Battle Type", "Starting Status", "Back Pic",
]
READONLY_KEYS = {"Pool Rules", "Pool Pick Functions", "Pool Prune", "Copy Pool", "Macro"}
MON_KEYS = ["Level", "IVs", "EVs", "Ability", "Nature", "Ball", "Shiny",
            "Happiness", "Dynamax Level", "Gigantamax", "Tera Type", "Tags"]

STAT_ORDER = ["HP", "Atk", "Def", "SpA", "SpD", "Spe"]


def same_value(a: str, b: str) -> bool:
    """人类写法与常量写法视为同一个值（'Hiker' == 'TRAINER_CLASS_HIKER'）。"""
    def key(v):
        v = (v or "").strip()
        return re.sub(r"[^A-Z0-9]+", "_", v.upper()).strip("_")
    return key(a) == key(b)


def to_const(value: str, prefix: str) -> str:
    """按 trainerproc 的 fprint_constant 规则把人类写法转成常量名。

    'Aqua Grunt M' -> 'TRAINER_PIC_AQUA_GRUNT_M'；已经是常量就原样返回。
    """
    v = (value or "").strip()
    if not v:
        return ""
    if v.startswith(prefix + "_"):
        return v
    out = []
    for ch in v:
        if ch.isdigit() or ("A" <= ch <= "Z"):
            out.append(ch)
        elif "a" <= ch <= "z":
            out.append(ch.upper())
        elif ch == "'":
            continue
        else:
            out.append("_")
    return prefix + "_" + "".join(out)
STAT_ALIASES = {"HP": "HP", "ATK": "Atk", "DEF": "Def", "SPA": "SpA",
                "SPD": "SpD", "SPE": "Spe", "SPEED": "Spe",
                "SPATK": "SpA", "SPDEF": "SpD"}

SPECIES_LINE_RE = re.compile(
    r"^(?:(?P<nick>.+?)\s+)?\((?P<sp>SPECIES_[A-Z0-9_]+|[A-Za-z][A-Za-z0-9 ]*?)\)"
    r"(?:\s*\((?P<g>[MF])\))?(?:\s*@\s*(?P<item>.+))?$")
PLAIN_SPECIES_RE = re.compile(
    r"^(?P<sp>SPECIES_[A-Z0-9_]+|[A-Za-z][A-Za-z0-9]*)(?:\s*\((?P<g>[MF])\))?"
    r"(?:\s*@\s*(?P<item>.+))?$")


# ------------------------------------------------------------------ 解析

def split_lines(text: str) -> List[str]:
    return text.split("\n")


def parse_species_line(line: str) -> Optional[dict]:
    s = line.strip()
    m = SPECIES_LINE_RE.match(s)
    if m:
        return {"nickname": (m.group("nick") or "").strip(),
                "species": m.group("sp").strip(),
                "gender": m.group("g") or "",
                "item": (m.group("item") or "").strip(), "raw": line}
    m = PLAIN_SPECIES_RE.match(s)
    if m:
        return {"nickname": "", "species": m.group("sp").strip(),
                "gender": m.group("g") or "",
                "item": (m.group("item") or "").strip(), "raw": line}
    return None


def parse_pairs(value: str) -> Dict[str, int]:
    out = {}
    for part in (value or "").split("/"):
        m = re.match(r"^\s*(\d+)\s+(.+?)\s*$", part)
        if not m:
            continue
        key = STAT_ALIASES.get(m.group(2).strip().upper(), m.group(2).strip())
        out[key] = int(m.group(1))
    return out


def format_pairs(stats: List[int]) -> str:
    return " / ".join("%d %s" % (int(v), name) for v, name in zip(stats, STAT_ORDER))


def _prop(key: str, value: str, raw: Optional[str] = None) -> dict:
    return {"key": key, "value": value, "orig": value, "raw": raw}


def read_trainers(text: str):
    lines = split_lines(text)
    starts = [i for i, l in enumerate(lines) if TRAINER_HEAD.match(l)]
    out = []
    for k, start in enumerate(starts):
        end = starts[k + 1] if k + 1 < len(starts) else len(lines)
        block = lines[start:end]
        while block and not block[-1].strip():
            block.pop()
        symbol = TRAINER_HEAD.match(lines[start]).group(1)
        props, mons, unknown = [], [], []
        phase, cur = "props", None
        for line in block[1:]:
            s = line.strip()
            if not s or s.startswith("//"):
                continue
            if phase == "props":
                m = PROP_RE.match(s)
                if m and m.group(1).strip() in TRAINER_KEYS + sorted(READONLY_KEYS):
                    props.append(_prop(m.group(1).strip(), m.group(2).strip(), line))
                    continue
                sp = parse_species_line(line)
                if sp is None:
                    unknown.append(line)
                    continue
                cur = {"species": sp, "props": [], "moves": []}
                mons.append(cur)
                phase = "mons"
                continue
            if s.startswith("- "):
                if cur is not None:
                    cur["moves"].append(_prop("-", MOVE_RE.match(s).group(1).strip(), line))
                continue
            sp = parse_species_line(line)
            if sp is not None and ":" not in s:
                cur = {"species": sp, "props": [], "moves": []}
                mons.append(cur)
                continue
            m = PROP_RE.match(s)
            if m and cur is not None and m.group(1).strip() in MON_KEYS:
                cur["props"].append(_prop(m.group(1).strip(), m.group(2).strip(), line))
                continue
            unknown.append(line)
        out.append({"symbol": symbol, "props": props, "mons": mons,
                    "unknown": unknown, "start": start})
    return out


def mon_view(mon: dict) -> dict:
    props = {p["key"]: p["value"] for p in mon["props"]}
    sp = mon["species"]
    ivs, evs = props.get("IVs"), props.get("EVs")
    iv_map = parse_pairs(ivs) if ivs else {}
    ev_map = parse_pairs(evs) if evs else {}
    return {
        "species": sp["species"],
        "speciesSymbol": to_const(sp["species"], "SPECIES"),
        "itemSymbol": to_const(sp["item"], "ITEM"),
        "moveSymbols": [to_const(m["value"], "MOVE") for m in mon["moves"]],
        "nickname": sp["nickname"],
        "gender": sp["gender"], "item": sp["item"],
        "level": int(props["Level"]) if props.get("Level", "").isdigit() else None,
        "ivs": [iv_map.get(k) for k in STAT_ORDER] if ivs else None,
        "evs": [ev_map.get(k) for k in STAT_ORDER] if evs else None,
        "ability": props.get("Ability", ""),
        "nature": props.get("Nature", ""),
        "ball": props.get("Ball", ""),
        "shiny": props.get("Shiny", ""),
        "happiness": props.get("Happiness", ""),
        "moves": [m["value"] for m in mon["moves"]],
    }


def trainer_view(block: dict) -> dict:
    props = {p["key"]: p["value"] for p in block["props"]}
    return {
        "symbol": block["symbol"],
        "props": props,
        "mons": [mon_view(m) for m in block["mons"]],
        "editable": not block["unknown"]
                    and not any(k in props for k in READONLY_KEYS),
        "unknown": block["unknown"],
    }


# ------------------------------------------------------------------ 生成

def format_species_line(mon: dict) -> str:
    species = mon["species"]
    nick = (mon.get("nickname") or "").strip()
    line = ("%s (%s)" % (nick, species)) if nick else species
    if mon.get("gender"):
        line += " (%s)" % mon["gender"]
    if (mon.get("item") or "").strip():
        line += " @ " + mon["item"].strip()
    return line


PROP_PREFIX = {"Class": "TRAINER_CLASS", "Pic": "TRAINER_PIC",
               "Music": "TRAINER_ENCOUNTER_MUSIC", "AI": "AI_FLAG", "Items": "ITEM"}
MON_PREFIX = {"Ability": "ABILITY", "Nature": "NATURE", "Ball": "BALL"}


def same_prop(key: str, value: str, orig: str) -> bool:
    value, orig = str(value), str(orig)
    if key in ("IVs", "EVs"):
        return parse_pairs(value) == parse_pairs(orig)
    if key == "Level":
        try:
            return int(value) == int(str(orig).strip())
        except (TypeError, ValueError):
            return value.strip() == orig.strip()
    prefix = PROP_PREFIX.get(key) or MON_PREFIX.get(key)
    if prefix:
        return to_const(value, prefix) == to_const(orig, prefix)
    return value.strip() == orig.strip()


def build_block(symbol: str, lines_by_prop, mons) -> List[str]:
    lines = ["=== %s ===" % symbol]
    lines.extend(lines_by_prop)
    if mons:
        lines.append("")
    for i, mon in enumerate(mons):
        lines.extend(mon)
        if i != len(mons) - 1:
            lines.append("")
    return lines


def build_from_view(symbol: str, block: dict, props: Dict[str, str], mons: List[dict]) -> List[str]:
    """用视图数据拼回块文本：语义没变的行一律沿用原始写法。"""
    prop_lines = []
    present = {p["key"] for p in block["props"]}
    for entry in block["props"]:
        key, orig = entry["key"], entry["value"]
        if key in props:
            value = str(props[key]).strip()
            prop_lines.append(entry["raw"] if same_prop(key, value, orig)
                              else "%s: %s" % (key, value))
        else:
            prop_lines.append(entry["raw"])
    for key in TRAINER_KEYS:
        if key in props and key not in present:
            value = str(props[key]).strip()
            if value:
                prop_lines.append("%s: %s" % (key, value))

    mon_lines = []
    for i, src in enumerate(block["mons"][:len(mons)]):
        view = mons[i]
        sp = src["species"]
        species = str(view.get("species") or sp["species"])
        nick = str(view.get("nickname") or "")
        gender = str(view.get("gender") or "")
        item = str(view.get("item") or "")
        sp_unchanged = (to_const(species, "SPECIES") == to_const(sp["species"], "SPECIES")
                        and nick == sp["nickname"] and gender == sp["gender"]
                        and to_const(item, "ITEM") == to_const(sp["item"], "ITEM"))
        lines = [sp["raw"] if sp_unchanged
                 else format_species_line({"species": species, "nickname": nick,
                                           "gender": gender, "item": item})]
        mon_props = {p["key"]: p for p in src["props"]}
        wanted = [("Level", view.get("level")), ("IVs", view.get("ivs")),
                  ("EVs", view.get("evs")), ("Ability", view.get("ability")),
                  ("Nature", view.get("nature")), ("Ball", view.get("ball")),
                  ("Shiny", view.get("shiny")), ("Happiness", view.get("happiness"))]
        emitted = set()
        for key, value in wanted:
            old = mon_props.get(key)
            if value in (None, "", []):
                if old is not None:
                    continue  # 用户清空 -> 保留原样，避免误删
                continue
            text = format_pairs(value) if key in ("IVs", "EVs") else (
                str(int(value)) if key == "Level" else str(value))
            emitted.add(key)
            if old is not None and same_prop(key, text, old["value"]):
                lines.append(old["raw"])
            else:
                lines.append("%s: %s" % (key, text))
        for key, old in mon_props.items():
            if key not in emitted:
                lines.append(old["raw"])
        wanted_moves = [str(m) for m in (view.get("moves") or [])]
        if len(wanted_moves) == len(src["moves"]) and all(
                to_const(a, "MOVE") == to_const(b["value"], "MOVE")
                for a, b in zip(wanted_moves, src["moves"])):
            lines.extend(m["raw"] for m in src["moves"])
        else:
            lines.extend("- " + mv for mv in wanted_moves)
        mon_lines.append(lines)

    for i in range(len(block["mons"]), len(mons)):
        view = mons[i]
        lines = [format_species_line({"species": str(view.get("species") or ""),
                                      "nickname": str(view.get("nickname") or ""),
                                      "gender": str(view.get("gender") or ""),
                                      "item": str(view.get("item") or "")})]
        if view.get("level") is not None:
            lines.append("Level: %d" % int(view["level"]))
        if view.get("ivs") is not None:
            lines.append("IVs: " + format_pairs(view["ivs"]))
        if view.get("evs") is not None:
            lines.append("EVs: " + format_pairs(view["evs"]))
        for key, value in (("Ability", view.get("ability")), ("Nature", view.get("nature")),
                           ("Ball", view.get("ball")), ("Shiny", view.get("shiny"))):
            if value not in (None, ""):
                lines.append("%s: %s" % (key, value))
        lines.extend("- " + str(m) for m in (view.get("moves") or []))
        mon_lines.append(lines)

    return build_block(symbol, prop_lines, mon_lines)


def apply_trainer(text: str, symbol: str, props: Dict[str, str], mons: List[dict]) -> str:
    lines = split_lines(text)
    blocks = read_trainers(text)
    idx = next((i for i, b in enumerate(blocks) if b["symbol"] == symbol), None)
    if idx is None:
        raise KeyError("找不到训练家 %s" % symbol)
    block = blocks[idx]
    start = block["start"]
    end = blocks[idx + 1]["start"] if idx + 1 < len(blocks) else len(lines)
    tail = lines[end:] if idx + 1 < len(blocks) else []
    # 末尾的空行（块间分隔）保留在下一块之前，这里只负责本块
    body = lines[start:end]
    trailing = 0
    while body and not body[-1].strip():
        body.pop()
        trailing += 1
    new_body = build_from_view(symbol, block, props, mons)
    if idx + 1 < len(blocks):
        new_text_lines = lines[:start] + new_body + [""] + lines[end:]
    else:
        new_text_lines = lines[:start] + new_body + [""] * trailing
    return "\n".join(new_text_lines)
