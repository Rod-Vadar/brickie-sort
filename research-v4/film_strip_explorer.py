"""Interactive odd-number film strips. Run with: python film_strip_explorer.py.

Only the visible window is generated. All mathematical positions and square
tests use integers; the viewport uses exact rational coordinates so that even
very large positions remain navigable without losing precision.
"""

import math
import tkinter as tk
from fractions import Fraction
from tkinter import ttk


PALETTE = ('#f5a7a9', '#ffd2a0', '#f6ee9b', '#bce6b6', '#a9e5e7',
           '#aecded', '#cbb9ec', '#efbadb')
ZOOMS = (Fraction(1, 4), Fraction(1, 2), Fraction(1), Fraction(2),
         Fraction(4), Fraction(8), Fraction(16), Fraction(32), Fraction(64))
DEFAULT_ZOOM = Fraction(8)


def block_at(position, offset=0):
    """Return (index, width, absolute start, absolute end), or None before origin.

    Blocks are half-open: a square boundary belongs to the block on its right.
    """
    relative = position - offset
    if relative < 0:
        return None
    index = math.isqrt(relative) + 1
    return index, 2 * index - 1, offset + (index - 1) ** 2, offset + index ** 2


def square_indices(start, end, offset):
    """Square indices whose translated boundaries lie in inclusive [start, end]."""
    if end < offset or end < start:
        return range(0)
    lo = max(0, start - offset)
    first = math.isqrt(lo)
    if first * first < lo:
        first += 1
    return range(first, math.isqrt(end - offset) + 1)


def visible_alignments(start, end, offset_a, offset_b):
    """Yield (position, a, b) for visible boundaries, without searching elsewhere."""
    a_indices = square_indices(start, end, offset_b)
    b_indices = square_indices(start, end, offset_a)
    # Check whichever strip has fewer visible boundaries. Python range length can
    # overflow Py_ssize_t for absurdly large spans, so compare endpoints instead.
    if b_indices.stop - b_indices.start <= a_indices.stop - a_indices.start:
        for b in b_indices:
            pos = b * b + offset_a
            other = pos - offset_b
            if other >= 0:
                a = math.isqrt(other)
                if a * a == other:
                    yield pos, a, b
    else:
        for a in a_indices:
            pos = a * a + offset_b
            other = pos - offset_a
            if other >= 0:
                b = math.isqrt(other)
                if b * b == other:
                    yield pos, a, b


class Explorer(tk.Tk):
    LABEL = 110
    ROWS = (70, 140, 210)
    HEIGHT = 44

    def __init__(self):
        super().__init__()
        self.title('Brickie Sort — Film Strip Explorer')
        self.geometry('1200x720')
        self.minsize(700, 480)
        self.offset_a = tk.StringVar(value='0')
        self.offset_b = tk.StringVar(value='0')
        self.position = tk.StringVar(value='0')
        self.info = tk.StringVar()
        self.inspection = tk.StringVar(value='Hover over an odd strip to inspect a block.')
        self.detail = tk.StringVar(value='Select an alignment for its arithmetic.')
        self.origin = Fraction(0)
        self.zoom = DEFAULT_ZOOM
        self.drag_x = None
        self.alignments = []
        self.selected = None
        self._build()
        self.offset_a.trace_add('write', self._changed)
        self.offset_b.trace_add('write', self._changed)
        self.after_idle(self.redraw)

    def _build(self):
        bar = ttk.Frame(self, padding=8)
        bar.pack(fill='x')
        for label, var in (('Odd Strip A offset', self.offset_a), ('Odd Strip B offset', self.offset_b)):
            frame = ttk.Frame(bar)
            frame.pack(side='left', padx=(0, 12), fill='x', expand=True)
            ttk.Label(frame, text=label).pack(anchor='w')
            row = ttk.Frame(frame)
            row.pack(fill='x')
            ttk.Entry(row, textvariable=var, width=22).pack(side='left', fill='x', expand=True)
            ttk.Button(row, text='−', width=3, command=lambda v=var: self.adjust(v, -1)).pack(side='left')
            ttk.Button(row, text='+', width=3, command=lambda v=var: self.adjust(v, 1)).pack(side='left')
        ttk.Button(bar, text='Reset offsets', command=self.reset_offsets).pack(side='left', padx=3)
        ttk.Button(bar, text='Swap', command=self.swap_offsets).pack(side='left')

        nav = ttk.Frame(self, padding=(8, 0, 8, 8))
        nav.pack(fill='x')
        ttk.Label(nav, text='Go to position').pack(side='left')
        entry = ttk.Entry(nav, textvariable=self.position, width=30)
        entry.pack(side='left', padx=6)
        entry.bind('<Return>', lambda e: self.go())
        ttk.Button(nav, text='Go', command=self.go).pack(side='left')
        ttk.Button(nav, text='Origin', command=lambda: self.go_to(0)).pack(side='left', padx=4)
        ttk.Button(nav, text='Zoom −', command=lambda: self.zoom_by(-1)).pack(side='left')
        ttk.Button(nav, text='Zoom +', command=lambda: self.zoom_by(1)).pack(side='left', padx=4)
        ttk.Button(nav, text='Reset zoom', command=self.reset_zoom).pack(side='left')
        ttk.Label(nav, text='Drag to pan · Wheel to zoom').pack(side='right')

        self.canvas = tk.Canvas(self, bg='#20252c', highlightthickness=0, height=280)
        self.canvas.pack(fill='both', expand=True, padx=8)
        self.canvas.bind('<Configure>', lambda e: self.redraw())
        self.canvas.bind('<ButtonPress-1>', self.press)
        self.canvas.bind('<B1-Motion>', self.drag)
        self.canvas.bind('<ButtonRelease-1>', self.release)
        self.canvas.bind('<Motion>', self.hover)
        self.canvas.bind('<MouseWheel>', self.wheel)
        self.canvas.bind('<Button-4>', lambda e: self.zoom_by(1, e.x))
        self.canvas.bind('<Button-5>', lambda e: self.zoom_by(-1, e.x))

        footer = ttk.Frame(self, padding=8)
        footer.pack(fill='x')
        ttk.Label(footer, textvariable=self.info, wraplength=1100).pack(anchor='w')
        ttk.Label(footer, textvariable=self.inspection, wraplength=1100).pack(anchor='w', pady=4)
        ttk.Label(footer, text='Visible alignments (select one):').pack(anchor='w')
        list_frame = ttk.Frame(footer)
        list_frame.pack(fill='x')
        self.listbox = tk.Listbox(list_frame, height=4, exportselection=False)
        self.listbox.pack(side='left', fill='x', expand=True)
        scroll = ttk.Scrollbar(list_frame, orient='vertical', command=self.listbox.yview)
        scroll.pack(side='right', fill='y')
        self.listbox.configure(yscrollcommand=scroll.set)
        self.listbox.bind('<<ListboxSelect>>', self.select_alignment)
        ttk.Label(footer, textvariable=self.detail, wraplength=1100).pack(anchor='w', pady=4)

    def offsets(self):
        try:
            return int(self.offset_a.get()), int(self.offset_b.get())
        except ValueError:
            return None

    def _changed(self, *_):
        self.selected = None
        self.redraw()

    def adjust(self, var, delta):
        try:
            var.set(str(int(var.get()) + delta))
        except ValueError:
            self.info.set('Enter integer offsets.')

    def reset_offsets(self):
        self.offset_a.set('0')
        self.offset_b.set('0')

    def swap_offsets(self):
        a, b = self.offset_a.get(), self.offset_b.get()
        self.offset_a.set(b)
        self.offset_b.set(a)

    def go(self):
        try:
            self.go_to(int(self.position.get()))
        except ValueError:
            self.info.set('Enter an integer position.')

    def go_to(self, position):
        self.origin = Fraction(position)
        self.redraw()

    def screen_x(self, position):
        # The difference is viewport-relative before conversion to float.
        return self.LABEL + float((position - self.origin) * self.zoom)

    def coord(self, x):
        return self.origin + Fraction(x - self.LABEL, 1) / self.zoom

    def zoom_by(self, direction, x=None):
        x = x if x is not None else max(self.LABEL, self.canvas.winfo_width() // 2)
        before = self.coord(x)
        i = max(0, min(len(ZOOMS) - 1, ZOOMS.index(self.zoom) + direction))
        self.zoom = ZOOMS[i]
        self.origin = before - Fraction(x - self.LABEL, 1) / self.zoom
        self.redraw()

    def reset_zoom(self):
        x = max(self.LABEL, self.canvas.winfo_width() // 2)
        before = self.coord(x)
        self.zoom = DEFAULT_ZOOM
        self.origin = before - Fraction(x - self.LABEL, 1) / self.zoom
        self.redraw()

    def press(self, event):
        self.drag_x = event.x
        self.press_x = event.x

    def drag(self, event):
        if self.drag_x is not None:
            self.origin -= Fraction(event.x - self.drag_x, 1) / self.zoom
            self.drag_x = event.x
            self.redraw()

    def release(self, event):
        if self.drag_x is not None and abs(event.x - self.press_x) < 4 and event.x >= self.LABEL:
            if self.alignments:
                closest = min(enumerate(self.alignments), key=lambda item: abs(self.screen_x(item[1][0]) - event.x))
                if abs(self.screen_x(closest[1][0]) - event.x) <= 6:
                    self.listbox.selection_clear(0, 'end')
                    self.listbox.selection_set(closest[0])
                    self.select_alignment()
        self.drag_x = None

    def wheel(self, event):
        if event.delta:
            self.zoom_by(1 if event.delta > 0 else -1, event.x)

    def hover(self, event):
        offsets = self.offsets()
        if offsets is None or event.x < self.LABEL:
            return
        pos = math.floor(self.coord(event.x))
        for name, y, offset in (('A', self.ROWS[1], offsets[0]), ('B', self.ROWS[2], offsets[1])):
            if y <= event.y <= y + self.HEIGHT:
                if pos < offset:
                    self.inspection.set(f'Strip {name}: position {pos}; before strip origin {offset}.')
                    return
                block = block_at(pos, offset)
                index, width, start, end = block
                self.inspection.set(f'Strip {name}: absolute {pos}; relative {pos-offset}; block {index}; width {width}; '
                                    f'[{start}, {end}); from previous boundary {pos-start}; to next {end-pos}.')
                return

    def select_alignment(self, _event=None):
        selection = self.listbox.curselection()
        if not selection:
            return
        self.selected = self.alignments[selection[0]][0]
        pos, a, b = self.alignments[selection[0]]
        offset_a, offset_b = self.offsets()
        n = offset_b - offset_a
        if n == 0:
            self.detail.set(f'Position {pos}: matching square boundary a = b = {a}. Equal offsets; not a factorisation.')
        else:
            p, q = b - a, b + a
            trivial = ' — trivial solution (p = 1)' if n > 0 and n % 2 and p == 1 else ''
            self.detail.set(f'Position {pos}: N = {n} = {b}² − {a}²; p = {p}, q = {q}; N = {p} × {q}{trivial}')

    def redraw(self):
        if not hasattr(self, 'canvas'):
            return
        offsets = self.offsets()
        if offsets is None:
            self.info.set('Enter integer offsets.')
            return
        self.canvas.delete('all')
        width = self.canvas.winfo_width()
        if width <= self.LABEL:
            return
        start = math.floor(self.origin)
        end = math.ceil(self.coord(width))
        a_offset, b_offset = offsets
        c = self.canvas
        for label, y in zip(('Unit strip', 'Odd strip A', 'Odd strip B'), self.ROWS):
            c.create_text(10, y + self.HEIGHT / 2, anchor='w', text=label, fill='white')
        c.create_rectangle(self.LABEL, self.ROWS[0], width, self.ROWS[0]+self.HEIGHT, fill='#dfe6ed', outline='')
        # At low zoom, choose legible ruler labels and omit sub-pixel cell lines.
        step = max(1, math.ceil(55 / float(self.zoom)))
        for pos in range((start // step) * step, end + 1, step):
            x = self.screen_x(pos)
            if self.LABEL <= x <= width:
                c.create_text(x, self.ROWS[0]-9, text=str(pos), fill='white', font=('TkDefaultFont', 8))
        if self.zoom >= 4:
            for pos in range(start, end + 1):
                x = self.screen_x(pos)
                if self.LABEL <= x <= width:
                    c.create_line(x, self.ROWS[0], x, self.ROWS[0]+self.HEIGHT, fill='#aab6c3')
        self.draw_strip(self.ROWS[1], a_offset, start, end, width)
        self.draw_strip(self.ROWS[2], b_offset, start, end, width)
        self.alignments = [item for item in visible_alignments(start, end, a_offset, b_offset)
                           if self.origin <= item[0] <= self.coord(width)]
        self.listbox.delete(0, 'end')
        selected_index = None
        for i, (pos, a, b) in enumerate(self.alignments):
            x = self.screen_x(pos)
            c.create_line(x, self.ROWS[0]-4, x, self.ROWS[2]+self.HEIGHT+5, fill='#39e67d', width=2, dash=(4, 2))
            self.listbox.insert('end', f'{pos}: a={a}, b={b}; difference={b-a}, sum={b+a}, product={(b-a)*(b+a)}')
            if pos == self.selected:
                selected_index = i
        if selected_index is not None:
            self.listbox.selection_set(selected_index)
        else:
            self.selected = None
            self.detail.set('Select an alignment for its arithmetic.')
        special = '  |  Equal offsets: matching boundaries, not a factorisation.' if a_offset == b_offset else ''
        self.info.set(f'Offset A: {a_offset}  |  Offset B: {b_offset}  |  Relative offset: {b_offset-a_offset}  |  '
                      f'Viewport: {math.floor(self.origin)}  |  Zoom: {float(self.zoom):g} px/unit  |  '
                      f'Visible alignments: {len(self.alignments)}{special}')

    def draw_strip(self, y, offset, start, end, width):
        if end < offset:
            return
        first = max(start, offset)
        index = math.isqrt(first - offset) + 1
        while True:
            left = offset + (index - 1) ** 2
            right = offset + index ** 2
            if left > end:
                break
            # Clamp before converting: block endpoints may be astronomically far
            # from the viewport even when a small part of the block is visible.
            x1 = self.screen_x(max(left, start))
            x2 = self.screen_x(min(right, end))
            x1, x2 = max(self.LABEL, x1), min(width, x2)
            self.canvas.create_rectangle(x1, y, x2, y+self.HEIGHT, fill=PALETTE[(index-1) % len(PALETTE)], outline='')
            if start <= left <= end and self.LABEL <= self.screen_x(left) <= width:
                x = self.screen_x(left)
                self.canvas.create_line(x, y, x, y+self.HEIGHT, fill='#626c76', width=2)
            # Show an index only if its actual midpoint is visible and it fits.
            midpoint = Fraction(left + right, 2)
            if self.origin <= midpoint <= self.coord(width):
                text = str(index)
                if float(min(right-left, end-start+2) * self.zoom) >= len(text)*7+8:
                    self.canvas.create_text(self.screen_x(midpoint), y+self.HEIGHT/2, text=text, fill='#344450')
            index += 1
        if self.zoom >= 4:
            for pos in range(first, end + 1):
                x = self.screen_x(pos)
                if self.LABEL <= x <= width:
                    self.canvas.create_line(x, y, x, y+self.HEIGHT, fill='#8295a0')
            # Redraw true boundaries on top of the fine unit divisions.
            for k in square_indices(first, end, offset):
                x = self.screen_x(offset + k*k)
                if self.LABEL <= x <= width:
                    self.canvas.create_line(x, y, x, y+self.HEIGHT, fill='#53616b', width=2)


if __name__ == '__main__':
    Explorer().mainloop()
