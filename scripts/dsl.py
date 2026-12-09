INK = (29, 43, 79)
RED = (214, 69, 65)
BLUE = (47, 111, 208)
GREEN = (46, 158, 91)
ORANGE = (232, 131, 58)
GRAY = (120, 125, 140)
PURPLE = (126, 72, 180)


def T(text, color=INK):
    return dict(k="title", text=text, color=color)


def W(text, id=None, x=None, y=None, size=54, color=INK, font="hand", align="left", at=None, speed=1.0):
    return dict(k="write", text=text, id=id, x=x, y=y, size=size, color=color, font=font, align=align, at=at, speed=speed)


def U(tgt, color=RED, double=False, at=None):
    return dict(k="underline", tgt=tgt, color=color, double=double, at=at)


def C(tgt, color=RED, at=None, pad=14):
    return dict(k="circle", tgt=tgt, color=color, at=at, pad=pad)


def BX(tgt, color=RED, at=None, pad=12):
    return dict(k="box", tgt=tgt, color=color, at=at, pad=pad)


def X(tgt, color=RED, at=None):
    return dict(k="strike", tgt=tgt, color=color, at=at)


def HL(tgt, at=None):
    return dict(k="highlight", tgt=tgt, at=at)


def K(tgt, color=GREEN, at=None):
    return dict(k="check", tgt=tgt, color=color, at=at)


def A(p1, p2, color=RED, at=None, curve=0.0):
    return dict(k="arrow", p1=p1, p2=p2, color=color, at=at, curve=curve)


def L(points, color=INK, width=5, at=None, id=None):
    return dict(k="lines", points=points, color=color, width=width, at=at, id=id)


def P(sec):
    return dict(k="pause", sec=sec)


def M(id, x0, y0, cw, ch, rl, cl, cells, p1, p2, c1=RED, c2=BLUE, style="pair", fs=50, ty=0.5, at=None):
    return dict(k="matrix", id=id, x0=x0, y0=y0, cw=cw, ch=ch, rl=rl, cl=cl, cells=cells,
                p1=p1, p2=p2, c1=c1, c2=c2, style=style, fs=fs, ty=ty, at=at)


def TB(id, x, y, colw, rowh, rows, size=42, at=None, head=BLUE):
    return dict(k="table", id=id, x=x, y=y, colw=colw, rowh=rowh, rows=rows, size=size, at=at, head=head)


def S(say, *acts, cap=None):
    """One beat. `cap` = optional subtitle text if it should differ from the spoken text."""
    return dict(say=say, acts=list(acts), cap=cap)
