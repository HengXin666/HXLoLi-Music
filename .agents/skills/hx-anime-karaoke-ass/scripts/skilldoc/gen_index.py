#!/usr/bin/env python3
"""Rewrite the entry pages that point to every file under steps/, scripts/ and assets/. Run: hx-karaoke skilldoc/gen_index.py"""
import ast
import pathlib
import re
import warnings

warnings.simplefilter('ignore', SyntaxWarning)
SKILL = pathlib.Path(__file__).resolve().parents[2]
NOISE = {'__pycache__', 'node_modules', '.git', '.venv', 'venv'}
MARK = '## 本组文件'
CJK = {'，': ', ', '、': ', ', '：': ': ', '；': '; ', '（': '(', '）': ')', '。': '. ', '“': '"', '”': '"',
       '—': ' - ', '…': '...', '・': '·', '「': '"', '」': '"', '《': '"', '》': '"', '【': '[', '】': ']',
       '～': '~', '〜': '~', '！': '!', '？': '?', '―': ' - ', '／': '/'}
# A path in a description would be read as a pointer; the line already names its file
PATH_RE = re.compile(r'`?\b(?:scripts|steps|shared|assets|references|templates|entries)/[^\s`),;]*`?')
# The prose gate wants a space after , ; : ! ? outside code spans
SPACE_RE = re.compile(r'([,;:!?])(?=[^\s\d)\]\'"`])')
KIND = {'.css': '样式', '.json': '配置或数据', '.html': '页面', '.png': '图片', '.ico': '图标', '.svg': '图标',
        '.wasm': 'WebAssembly 二进制', '.ttf': '字体', '.woff2': '字体', '.txt': '文本', '.tsbuildinfo': 'TypeScript 增量构建缓存'}


def clean(text):
    for a, b in CJK.items():
        text = text.replace(a, b)
    text = PATH_RE.sub('', text[:110]).replace('()', '').replace(' :', ':')
    if text.count('`') % 2:
        text = text.replace('`', '')
    parts = re.split(r'(`[^`]*`)', text)
    parts = [x if x.startswith('`') else SPACE_RE.sub(r'\1 ', x) for x in parts]
    text = re.sub(r'\s+', ' ', ''.join(parts)).strip()
    return re.sub(r'[.,;:!\s(]+$', '', text) or '无说明'


def first_comment(lines, pattern):
    for line in lines:
        m = re.match(pattern, line)
        if m and m.group(1).strip('*/ '):
            return clean(m.group(1))
    return None


def describe(path):
    try:
        text = path.read_text(encoding='utf-8')
    except (UnicodeDecodeError, OSError):
        text = ''
    head = text.split('\n')[:8]
    if path.suffix == '.py':
        try:
            doc = ast.get_docstring(ast.parse(text))
        except SyntaxError:
            doc = None
        if doc:
            return clean(doc.strip().split('\n')[0])
        return first_comment([h for h in head if 'coding' not in h and not h.startswith('#!')], r'#+\s*(.+)$') or 'Python 模块'
    if path.suffix in ('.ts', '.tsx', '.js', '.mjs'):
        return first_comment(head, r'\s*(?://|/\*+|\*)\s*(.+?)\s*(?:\*/)?$') or '前端模块'
    if path.suffix == '.sh':
        return first_comment(head[1:], r'#+\s*(.+)$') or 'shell 脚本'
    if path.suffix == '.md':
        return first_comment(text.split('\n'), r'#+\s*(.+)$') or '说明'
    return KIND.get(path.suffix, '文件')


def files(root, skip):
    for path in sorted(root.rglob('*')):
        parts = path.relative_to(SKILL).parts
        if path.is_file() and path not in skip and path.suffix != '.pyc' \
                and not any(p in NOISE or p.startswith('.') for p in parts):
            yield path


def listing(root, page):
    return ['- `%s`: %s' % (p.relative_to(root).as_posix(), describe(p)) for p in files(root, {page})]


def whole_page(root, page, title, intro):
    page.write_text('\n'.join(['# ' + title, '', intro, ''] + listing(root, page)) + '\n', encoding='utf-8')


def group_section(root):
    page = root / 'index.md'
    text = page.read_text(encoding='utf-8')
    head = text.split(MARK)[0].rstrip()
    body = [MARK, '', '每个文件一行, 由 `scripts/skilldoc/gen_index.py` 生成, 不要手改', ''] + listing(root, page)
    page.write_text(head + '\n\n' + '\n'.join(body) + '\n', encoding='utf-8')


# Agent Notes: hx-anime-karaoke-ass 按 hx-make-skill 2.2 归位
# .agents/notes/implemented/process/2026-12-01-karaoke-skill-make-skill-v22.md
def main():
    intro = '本目录每个文件一行, 说明取自文件头. 由 `scripts/skilldoc/gen_index.py` 生成, 不要手改'
    for sub in sorted((SKILL / 'scripts').iterdir()):
        if sub.is_dir() and sub.name not in NOISE and not sub.name.startswith('.') \
                and any(p.name != 'index.md' for p in files(sub, set())):
            whole_page(sub, sub / 'index.md', 'scripts/%s 文件索引' % sub.name, intro)
    for sub in sorted((SKILL / 'assets').iterdir()):
        if sub.is_dir():
            whole_page(sub, SKILL / 'assets' / (sub.name + '.md'), 'assets/%s 文件索引' % sub.name,
                       intro + '. 页面放在目录外, 因为目录可能是指向别的仓库的软链')
    for group in sorted((SKILL / 'steps').iterdir()):
        if (group / 'index.md').is_file():
            group_section(group)


if __name__ == '__main__':
    main()
