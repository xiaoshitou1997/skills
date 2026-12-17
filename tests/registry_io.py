"""受限 YAML 读取器——治理登记表（mv-engineering-governance/registries/*.yaml）专用。

仓内零依赖纪律（环境无 PyYAML，CI 同）：登记表只用本仓 schema 需要的子集，解析器按
子集白名单实现，白名单外构造一律拒绝——宁拒不猜，歧义构造不得静默解析：

- 顶层为映射；缩进以空格计（Tab 缩进即错），层级缩进须逐层加深、同层精确相等；
- 标量不加引号、原样取字符串（登记表无类型推导，格式合法性由 validate 按字段判）；
- 列表两种形态：行内 ``[a, b]``（含空列表 ``[]``）与块列表（``- `` 起头）；
  同一列表内标量项与映射项不得混用；
- 映射值可嵌套映射或块列表（登记项两层结构：条目键 → applies_to/verification 子块）；
- 注释只认整行（去缩进后 ``#`` 起头）；标量内部的 ``#`` 属于值本身
  （source 锚点 ``path#anchor`` 依赖此语义），不支持行尾注释；
- 键为 ``[\\w-]+``、不加引号、同块内不得重复；值含 ``: `` 或白名单外首字符
  （``& * | > { ' "``）即拒绝。
"""
import re
from pathlib import Path

_TAB = re.compile(r'^ *\t')
_KEY = re.compile(r'([\w-]+):(?:[ \t]+(.*))?$')
_LIST_ITEM = re.compile(r'-[ \t]+(.*)$')
_BAD_VALUE_START = ('&', '*', '|', '>', '{', "'", '"')
_INLINE_LIST_FORBIDDEN = ('[', ']', '{', '}', '\t')


class RegistryFormatError(ValueError):
    """登记表文本不符合受限子集——按解析失败处置，不做容错推断。"""


def _clean_lines(text, where):
    lines = []
    for number, raw in enumerate(text.splitlines(), start=1):
        if _TAB.match(raw):
            raise RegistryFormatError('%s:%d: 缩进含 Tab' % (where, number))
        stripped = raw.strip()
        if not stripped or stripped.startswith('#'):
            continue
        indent = len(raw) - len(raw.lstrip(' '))
        lines.append((number, indent, stripped))
    return lines


def _scalar(value, where):
    if value.startswith(_BAD_VALUE_START):
        raise RegistryFormatError('%s: 标量以保留字符起头: %s' % (where, value))
    if ': ' in value or value.endswith(':'):
        raise RegistryFormatError('%s: 标量含 ": "（本子集不支持引号转义）: %s' % (where, value))
    return value


def _inline_list(value, where):
    if not (value.startswith('[') and value.endswith(']')):
        raise RegistryFormatError('%s: 行内列表须 [a, b] 形态: %s' % (where, value))
    inner = value[1:-1].strip()
    if not inner:
        return []
    items = [item.strip() for item in inner.split(',')]
    for item in items:
        if not item:
            raise RegistryFormatError('%s: 行内列表含空项: %s' % (where, value))
        if any(ch in item for ch in _INLINE_LIST_FORBIDDEN):
            raise RegistryFormatError('%s: 行内列表项含嵌套括号: %s' % (where, item))
        _scalar(item, where)
    return items


def _value(value, where):
    return _inline_list(value, where) if value.startswith('[') else _scalar(value, where)


def _mapping(lines, index, indent, where, first=None):
    """Parse mapping entries at exactly ``indent``; ``first`` injects a list-item head key.

    ``first`` carries the key/value text of a ``- key: value`` head line that is not
    itself in ``lines``; it is consumed without advancing ``index``.
    """
    result = {}
    pending = first
    while index < len(lines) or pending is not None:
        if pending is not None:
            number, line_indent, text, from_pending = None, indent, pending, True
        else:
            number, line_indent, text, from_pending = *lines[index], False
        if line_indent < indent:
            break
        if line_indent != indent:
            raise RegistryFormatError('%s:%s: 同层缩进须精确相等' % (where, number))
        matched = _KEY.fullmatch(text)
        if not matched:
            raise RegistryFormatError('%s:%s: 须为 key: value 形态: %s' % (where, number, text))
        key, value = matched.group(1), (matched.group(2) or '').strip()
        if key in result:
            raise RegistryFormatError('%s:%s: 重复键: %s' % (where, number, key))
        if value:
            result[key] = _value(value, '%s:%s' % (where, number))
            if not from_pending:
                index += 1
        else:
            offset = 0 if from_pending else 1
            child = index + offset
            if child >= len(lines) or lines[child][1] <= indent:
                raise RegistryFormatError('%s:%s: 键无值且无更深子块: %s' % (where, number, key))
            child_indent = lines[child][1]
            if lines[child][2].startswith('- '):
                result[key], index = _block_list(lines, child, child_indent, where)
            else:
                result[key], index = _mapping(lines, child, child_indent, where)
        pending = None
    return result, index


def _block_list(lines, index, indent, where):
    items = []
    while index < len(lines) and lines[index][1] == indent:
        number, _, text = lines[index]
        if not text.startswith('- '):
            break
        rest = text[2:].strip()
        if not rest:
            raise RegistryFormatError('%s:%d: 列表项为空' % (where, number))
        if _KEY.match(rest) and not rest.startswith('['):
            key = _KEY.match(rest).group(1)
            value = (_KEY.match(rest).group(2) or '').strip()
            item, index = _mapping(lines, index + 1, indent + 2, where,
                                   first='%s: %s' % (key, value) if value else '%s:' % key)
            items.append(item)
        else:
            items.append(_value(rest, '%s:%d' % (where, number)))
            index += 1
    if not items:
        raise RegistryFormatError('%s: 空块列表（空列表用 []）' % where)
    if len({type(item).__name__ for item in items}) != 1:
        raise RegistryFormatError('%s: 块列表标量项与映射项不得混用' % where)
    return items, index


def load_registry(path):
    """Parse one registry file into a dict tree; raise RegistryFormatError on any violation."""
    path = Path(path)
    where = path.name
    lines = _clean_lines(path.read_text(encoding='utf-8'), where)
    if not lines:
        raise RegistryFormatError('%s: 登记表为空' % where)
    data, index = _mapping(lines, 0, lines[0][1], where)
    if index != len(lines):
        raise RegistryFormatError('%s:%d: 顶层缩进不一致' % (where, lines[index][0]))
    return data
