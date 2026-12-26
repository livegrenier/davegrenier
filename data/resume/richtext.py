"""Turns rich text, however it was typed in the editor, into clean semantic HTML.

The text often comes from Word or a PDF, with bullets typed as "•" characters and
indentation made of spaces. It is read as a flat list of lines, each with a depth,
and written back as real headings, paragraphs and nested lists.
"""

import re
from dataclasses import dataclass
from html import escape
from html.parser import HTMLParser

from django.utils.safestring import mark_safe

BLOCKS = {"p", "div", "br", "li", "ul", "ol", "h1", "h2", "h3", "h4", "tr"}
LISTS = {"ul", "ol"}
INLINE = {"strong": "strong", "b": "strong", "u": "strong", "em": "em", "i": "em"}
SAFE_LINK = re.compile(r"(https?:|mailto:|/)")


@dataclass
class Line:
    depth: int  # 0 for plain text, more for each level of bullets
    html: str
    text: str
    is_bold: bool  # the whole line is bold


class LineParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.lines = []
        self.list_level = 0
        self.open_tags = []
        self._reset_line()

    def _reset_line(self):
        self.html = "".join(f"<{tag}>" for tag in self.open_tags if tag != "a")
        self.text = ""
        self.bold_chars = 0
        self.all_chars = 0

    def _end_line(self):
        text = self.text.replace("\xa0", " ")
        bullet = re.match(r"(\s*)•", text)
        plain = " ".join(text.replace("•", "", 1).split() if bullet else text.split())
        if plain:
            closing = "".join(f"</{tag}>" for tag in reversed(self.open_tags))
            html = re.sub(r"\s+", " ", self.html.replace("\xa0", " ") + closing)
            if bullet:
                html = html.replace("•", "", 1)
            html = re.sub(r"<(strong|em)>\s*</\1>", "", html).strip()
            depth = 1 + len(bullet[1]) if bullet else 100 * self.list_level
            self.lines.append(Line(depth, html, plain, self.bold_chars >= self.all_chars * 0.9))
        self._reset_line()

    def handle_starttag(self, tag, attrs):
        if tag in BLOCKS:
            self._end_line()
            self.list_level += tag in LISTS
        elif tag in INLINE:
            self.open_tags.append(INLINE[tag])
            self.html += f"<{INLINE[tag]}>"
        elif tag == "a":
            href = dict(attrs).get("href") or ""
            if SAFE_LINK.match(href):
                self.open_tags.append("a")
                self.html += f'<a href="{escape(href)}">'

    def handle_endtag(self, tag):
        if tag in BLOCKS:
            self._end_line()
            self.list_level -= tag in LISTS
            return
        tag = INLINE.get(tag, tag)
        if self.open_tags and self.open_tags[-1] == tag:
            self.open_tags.pop()
            self.html += f"</{tag}>"

    def handle_data(self, data):
        # a line break in the source is only a space, a non-breaking space is indentation
        data = re.sub(r"[ \t\r\n]+", " ", data)
        if not self.text:
            data = data.lstrip(" ")
        self.text += data
        self.html += escape(data, quote=False)
        letters = len(re.sub(r"[\s•:]", "", data))
        self.all_chars += letters
        self.bold_chars += letters if "strong" in self.open_tags else 0

    def close(self):
        super().close()
        self._end_line()


def parse_lines(html):
    parser = LineParser()
    parser.feed(html or "")
    parser.close()
    return parser.lines


def _has_children(lines, index):
    return index + 1 < len(lines) and lines[index + 1].depth > lines[index].depth


def render(lines):
    """Lines as headings, paragraphs and nested lists."""
    out = []
    open_lists = []  # depth of each list that is still open

    def close_lists(deeper_than=-1):
        while open_lists and open_lists[-1] > deeper_than:
            open_lists.pop()
            out.append("</li></ul>")

    for index, line in enumerate(lines):
        is_label = line.is_bold and line.text.endswith(":")
        if line.depth <= 1 and (_has_children(lines, index) or is_label):
            close_lists()
            heading = re.sub(r"</?strong>", "", line.html).strip().rstrip(" :")
            out.append(f"<h4>{heading}</h4>")
        elif line.depth == 0:
            close_lists()
            out.append(f"<p>{line.html}</p>")
        else:
            close_lists(deeper_than=line.depth)
            if open_lists and open_lists[-1] == line.depth:
                out.append("</li>")
            else:
                open_lists.append(line.depth)
                out.append("<ul>")
            out.append(f"<li>{line.html}")
    close_lists()
    return mark_safe("".join(out))  # noqa: S308 - only escaped text and our own tags


def clean(html):
    return render(parse_lines(html))


def group_items(lines, name=""):
    """Items typed as "a • b • c", under the heading above them: [{"name", "items"}]."""
    groups = [{"name": name, "items": []}]
    top = min((line.depth for line in lines), default=0)
    for index, line in enumerate(lines):
        if line.depth == top and _has_children(lines, index):
            groups.append({"name": line.text.rstrip(" :"), "items": []})
        else:
            items = (item.strip(" .") for item in line.text.split("•"))
            groups[-1]["items"] += [item for item in items if item]
    return [group for group in groups if group["items"]]
