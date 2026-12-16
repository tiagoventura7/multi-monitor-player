#!/usr/bin/env python3
"""
Multi-Monitor Player — Qt6 interface (PySide6), phase 1.

Runs beside the Tk interface (player.py), on the same engine and the same show files (.mmp). Each output has ONE mpv player
that renders ONCE (mpv render API) into an OpenGL texture; the monitor inside the window and the full-screen window on the
output's screen both show that same texture - no copies through the CPU, no foreign windows glued into the interface.

    python player_qt.py [show.mmp]

Phase 1: the show (open / save / new), the item list (thumbnails, output, loop, import, drag & drop), the outputs (monitor,
screen, volume, position, transport), what happens at the end of a file, Identify Screens, PT/EN, dark/light theme, resources.
The rest of the app moves here in the next phases; until then player.py stays the complete one.
"""
import json
import locale
import os
import queue
import sys
import threading
import time

from PySide6.QtCore import Qt, Signal, QObject, QTimer, QRectF, QRect, QSize, QPointF
from PySide6.QtGui import (QMatrix4x4, QAction, QColor, QGuiApplication, QIcon, QKeySequence, QOffscreenSurface, QOpenGLContext, QPainter,
                           QPixmap, QShortcut, QImage, QPen, QFont)
from PySide6.QtWidgets import (QLayout, QAbstractItemView, QDialog, QDoubleSpinBox, QTabWidget, QApplication, QCheckBox, QComboBox, QFileDialog, QFrame, QGridLayout,
                               QHBoxLayout, QInputDialog, QLabel, QLineEdit, QListView, QSpinBox, QListWidget,
                               QListWidgetItem, QMainWindow, QMenu, QMessageBox, QPushButton, QStackedWidget,
                               QScrollArea, QSlider, QSplitter, QTableWidget, QTableWidgetItem,
                               QVBoxLayout, QWidget)
from PySide6.QtOpenGLWidgets import QOpenGLWidget
from PySide6.QtOpenGL import QOpenGLFramebufferObject, QOpenGLTexture, QOpenGLTextureBlitter

QApplication.setAttribute(Qt.AA_ShareOpenGLContexts)        # every OpenGL surface of the app in one share group

import player as P                                           # the engine: mpv helpers, show format, thumbnails, strings…

QS = {
    "pt": {
        "title": "Multi-Monitor Player (Qt)", "new": "Novo show", "open": "Abrir…", "save": "Guardar", "save_as": "Guardar como…",
        "import": "Importar", "add_out": "Adicionar Output", "identify": "Identificar Ecrãs", "theme": "Tema claro",
        "theme_dark": "Tema escuro", "lang": "English", "col_n": "#", "col_thumb": "", "col_file": "Ficheiro",
        "col_out": "Output", "col_loop": "Loop", "col_next": "Seguinte", "next_none": "Parar", "next_next": "Seguinte",
        "next_first": "Primeiro", "monitor": "Monitor de saída", "screen_none": "Sem ecrã (só monitor)",
        "screen_n": "Ecrã {n} · {w}×{h}", "on": "Ligar", "off": "Desligar", "mute": "Mudo", "vol": "Vol",
        "remove_out": "Remover output", "st_ready": "Pronto", "st_opened": "Show aberto: {f}", "st_saved": "Show guardado: {f}",
        "st_added": "{n} itens importados", "st_playing": "{out}: {name}", "st_no_out": "Este item não tem output: adiciona um",
        "ask_save": "Guardar as alterações ao show?", "media": "Ficheiros multimédia", "shows": "Shows",
        "res": "CPU {cpu}% · RAM {ram}%", "delete": "Remover da lista", "play": "Reproduzir", "stop": "Parar",
        "prev": "Anterior", "next": "Seguinte", "pause": "Pausa", "phase": "Interface Qt6 — fase 3: entradas ao vivo, controlo pelo Companion.",
        "view": "Vista", "view_details": "Detalhes", "view_icons": "Ícones", "view_pvpg": "Preview / Program",
        "take": "Program", "preview": "Preview", "add_cd": "Countdown", "cd_minutes": "Duração (minutos):",
        "cd_name": "Nome:", "cd_default_name": "Intervalo", "cd_toggle": "Iniciar / pausar countdown",
        "cd_reset": "Reiniciar countdown", "cd_set": "Alterar duração…", "rename": "Mudar o nome", "fade_in": "Fade in",
        "fade_out": "Fade out", "fade_secs": "Segundos (0 = sem fade):",
        "cap_classic": "Esta captura ainda só abre na interface clássica (nesta fase: câmaras diretas no Windows)",
        "add": "Adicionar ▾", "add_cam": "Câmara / dispositivo de vídeo…", "add_screen": "Captura de ecrã…",
        "add_window": "Captura de janela…", "add_isf_file": "Abrir ficheiro ISF…", "add_stream": "Stream (endereço)…",
        "add_bad": "Não foi possível adicionar esta entrada", "no_ffmpeg": "O ffmpeg não foi encontrado",
        "no_cams": "Nenhuma câmara encontrada", "pick_cam": "Câmara:", "pick_mic": "Áudio da câmara:", "none": "Nenhum",
        "pick_screen": "Ecrã:", "screen_all": "Todos os ecrãs", "pick_window": "Janela:", "no_ndi": "O runtime NDI não está disponível",
        "ndi_none": "Nenhuma fonte NDI encontrada na rede", "pick_ndi": "Fonte NDI:", "ndi_lowlat": "Low latency",
        "ndi_lowbw": "Largura de banda reduzida", "feed_wait": "A aguardar sinal…", "feed_none": "Entrada indisponível",
        "feed_error": "Erro na entrada", "pv_device": "Dispositivo direto: visível no output",
        "blackout": "Blackout", "mute_all": "Mudo geral", "todo": "Ainda não disponível na interface Qt6 (próxima fase)",
        "view_classic": "Esta vista ainda só existe na interface clássica (próxima fase)",
        "classic_only": "Este tipo de item (slideshow / YouTube) ainda só toca na interface clássica",
        "missing": "Ficheiro em falta", "split_of": "Split Output {n}", "drop": "Larga aqui ficheiros para os importar",
    },
    "en": {
        "title": "Multi-Monitor Player (Qt)", "new": "New show", "open": "Open…", "save": "Save", "save_as": "Save as…",
        "import": "Import", "add_out": "Add Output", "identify": "Identify Screens", "theme": "Light theme",
        "theme_dark": "Dark theme", "lang": "Português", "col_n": "#", "col_thumb": "", "col_file": "File",
        "col_out": "Output", "col_loop": "Loop", "col_next": "Next", "next_none": "Stop", "next_next": "Next",
        "next_first": "First", "monitor": "Output monitor", "screen_none": "No screen (monitor only)",
        "screen_n": "Screen {n} · {w}×{h}", "on": "Turn On", "off": "Turn Off", "mute": "Mute", "vol": "Vol",
        "remove_out": "Remove output", "st_ready": "Ready", "st_opened": "Show opened: {f}", "st_saved": "Show saved: {f}",
        "st_added": "{n} items imported", "st_playing": "{out}: {name}", "st_no_out": "This item has no output: add one",
        "ask_save": "Save the changes to the show?", "media": "Media files", "shows": "Shows",
        "res": "CPU {cpu}% · RAM {ram}%", "delete": "Remove from list", "play": "Play", "stop": "Stop",
        "prev": "Previous", "next": "Next", "pause": "Pause", "phase": "Qt6 interface — phase 3: live inputs, Companion control.",
        "view": "View", "view_details": "Details", "view_icons": "Icons", "view_pvpg": "Preview / Program",
        "take": "Program", "preview": "Preview", "add_cd": "Countdown", "cd_minutes": "Duration (minutes):",
        "cd_name": "Name:", "cd_default_name": "Break", "cd_toggle": "Start / pause countdown",
        "cd_reset": "Restart countdown", "cd_set": "Change duration…", "rename": "Rename", "fade_in": "Fade in",
        "fade_out": "Fade out", "fade_secs": "Seconds (0 = no fade):",
        "cap_classic": "This capture still opens only in the classic interface (in this phase: direct cameras on Windows)",
        "add": "Add ▾", "add_cam": "Camera / video device…", "add_screen": "Screen capture…",
        "add_window": "Window capture…", "add_isf_file": "Open ISF file…", "add_stream": "Stream (address)…",
        "add_bad": "This input could not be added", "no_ffmpeg": "ffmpeg was not found",
        "no_cams": "No camera found", "pick_cam": "Camera:", "pick_mic": "Camera audio:", "none": "None",
        "pick_screen": "Screen:", "screen_all": "All screens", "pick_window": "Window:", "no_ndi": "The NDI runtime is not available",
        "ndi_none": "No NDI source found on the network", "pick_ndi": "NDI source:", "ndi_lowlat": "Low latency",
        "ndi_lowbw": "Low bandwidth", "feed_wait": "Waiting for signal…", "feed_none": "Input not available",
        "feed_error": "Input error", "pv_device": "Direct device: seen on its output",
        "blackout": "Blackout", "mute_all": "Mute all", "todo": "Not available in the Qt6 interface yet (next phase)",
        "view_classic": "This view still exists only in the classic interface (next phase)",
        "classic_only": "This kind of item (slideshow / YouTube) still plays only in the classic interface",
        "missing": "Missing file", "split_of": "Split Output {n}", "drop": "Drop files here to import them",
    },
}
NEXT_KEYS = ["none", "next", "first"]
VIEWS = ["details", "thumbs", "icons", "pp", "presets", "layers"]
DOW = {"pt": ["Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"], "en": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]}
DOW_LONG = {"pt": ["Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo"],
            "en": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]}
TCOLS = P.COLUMNS
THUMB_W, THUMB_H = 96, 54


def fmt_t(sec):
    sec = max(0.0, float(sec or 0))
    h, r = divmod(int(sec), 3600)
    m, s = divmod(r, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"


def load_cfg():
    try:
        with open(P.CONFIG_PATH, encoding="utf-8") as fh:
            d = json.load(fh)
            return d if isinstance(d, dict) else {}
    except Exception:
        return {}


def save_cfg(upd):
    """Merged into the shared settings file (the Tk interface's keys stay as they are)."""
    d = load_cfg()
    d.update(upd)
    try:
        tmp = P.CONFIG_PATH + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(d, fh, indent=2, ensure_ascii=False)
        os.replace(tmp, P.CONFIG_PATH)
    except Exception as exc:
        P.diag_log(f"qt: settings not saved ({exc})")


# ---------------------------------------------------------------------------------------------------------------- UI kit
# The look of the classic interface (ttk «clam» with the app's styles): the same texts (STR), the same Material icons in
# the same colours, the same paddings and fonts.
_MI = {}


def mat_icon(name, color, size=16):
    key = (name, color, size)
    ic = _MI.get(key)
    if ic is None:
        ic = QIcon()
        b64 = P.ICON_PNG.get(name)
        if b64:
            import base64
            mask = QImage.fromData(base64.b64decode(b64)).convertToFormat(QImage.Format_Grayscale8)
            img = QImage(mask.size(), QImage.Format_ARGB32)
            img.fill(QColor(color))
            img.setAlphaChannel(mask)
            for s in (size, size * 2):
                ic.addPixmap(QPixmap.fromImage(img.scaled(s, s, Qt.KeepAspectRatio, Qt.SmoothTransformation)))
        _MI[key] = ic
    return ic


class FlowLayout(QLayout):
    """Buttons at their own width, a new line when the row is narrow (the classic interface's _flow)."""

    def __init__(self, parent=None, hspace=4, vspace=4, center=False):
        super().__init__(parent)
        self._items, self.hs, self.vs, self.center = [], hspace, vspace, center
        self.setContentsMargins(0, 0, 0, 0)

    def addItem(self, item):
        self._items.append(item)

    def count(self):
        return len(self._items)

    def itemAt(self, i):
        return self._items[i] if 0 <= i < len(self._items) else None

    def takeAt(self, i):
        return self._items.pop(i) if 0 <= i < len(self._items) else None

    def expandingDirections(self):
        return Qt.Orientations(0)

    def hasHeightForWidth(self):
        return True

    def heightForWidth(self, w):
        return self._do(QRect(0, 0, w, 0), True)

    def setGeometry(self, r):
        super().setGeometry(r)
        self._do(r, False)

    def sizeHint(self):
        return self.minimumSize()

    def minimumSize(self):
        s = QSize()
        for it in self._items:
            s = s.expandedTo(it.minimumSize())
        m = self.contentsMargins()
        return s + QSize(m.left() + m.right(), m.top() + m.bottom())

    def _do(self, rect, test):
        x, y, lh = rect.x(), rect.y(), 0
        rows, row = [], []
        for it in self._items:
            if it.widget() is not None and not it.widget().isVisible() and not test:
                continue
            sz = it.sizeHint()
            if row and x + sz.width() > rect.right() + 1:
                rows.append((row, lh))
                x, y, lh, row = rect.x(), y + lh + self.vs, 0, []
            row.append((it, sz))
            x += sz.width() + self.hs
            lh = max(lh, sz.height())
        if row:
            rows.append((row, lh))
        if not test:
            yy = rect.y()
            for row, lh in rows:
                tw = sum(sz.width() for _i, sz in row) + self.hs * (len(row) - 1)
                xx = rect.x() + (max(0, (rect.width() - tw) // 2) if self.center else 0)
                for it, sz in row:
                    it.setGeometry(QRect(xx, yy + (lh - sz.height()) // 2, sz.width(), sz.height()))
                    xx += sz.width() + self.hs
                yy += lh + self.vs
        return (y + lh - rect.y()) if row or rows else 0


def vsep():
    f = QFrame()
    f.setObjectName("vsep")
    f.setFixedWidth(1)
    return f


class Timeline(QWidget):
    """The progress bar of the classic interface: a thin track, the played part, the play head with its knob."""
    seek = Signal(float)

    def __init__(self, ruler=False):
        super().__init__()
        self.dur, self.pos, self.ruler = 0.0, 0.0, ruler
        self.setFixedHeight(48 + (16 if ruler else 0))
        self.setCursor(Qt.PointingHandCursor)
        self.theme = P.THEMES["dark"]

    def set(self, pos=None, dur=None):
        if dur is not None:
            self.dur = float(dur or 0)
        if pos is not None:
            self.pos = float(pos or 0)
        self.update()

    def _x(self, t):
        w = self.width() - 24
        return 12 + (w * t / self.dur if self.dur > 0 else 0)

    def paintEvent(self, _e):
        th = self.theme
        p = QPainter(self)
        p.fillRect(self.rect(), QColor(th["PANEL"]))
        ty = 24
        p.fillRect(QRectF(12, ty - 3, self.width() - 24, 6), QColor(th["LINE"]))
        if self.dur > 0:
            xp = self._x(min(self.pos, self.dur))
            p.fillRect(QRectF(12, ty - 3, xp - 12, 6), QColor(th["ACCENT_DIM"]))
            p.setRenderHint(QPainter.Antialiasing)
            p.setPen(QPen(QColor(th["FG"]), 2))
            p.drawLine(int(xp), 4, int(xp), 44)
            p.setBrush(QColor(th["FG"]))
            p.setPen(Qt.NoPen)
            p.drawEllipse(QRectF(xp - 5, 3, 10, 10))
        if self.ruler and self.dur > 0:
            p.setPen(QColor(th["MUTED"]))
            f = p.font()
            f.setPointSize(7)
            p.setFont(f)
            n = 5
            for k in range(n + 1):
                t = self.dur * k / n
                x = self._x(t)
                p.drawLine(int(x), 50, int(x), 54)
                p.drawText(QRectF(x - 30, 52, 60, 12), Qt.AlignCenter, fmt_t(t))
        p.end()

    def mousePressEvent(self, e):
        if self.dur > 0:
            t = max(0.0, min(self.dur, (e.position().x() - 12) / max(1, self.width() - 24) * self.dur))
            self.pos = t
            self.update()
            self.seek.emit(t)

    mouseMoveEvent = mousePressEvent


def qss(th):
    f = P.UI_FONT
    return f"""
    QWidget {{ background:{th['BG']}; color:{th['FG']}; font-family:'{f}'; font-size:9pt; }}
    QFrame#panel, QWidget#panel, QScrollArea#panel > QWidget > QWidget {{ background:{th['PANEL']}; }}
    QFrame#vsep {{ background:{th['LINE']}; margin:2px 8px; }}
    QPushButton {{ background:{th['PANEL']}; color:{th['FG']}; border:0; padding:4px 8px; }}
    QPushButton:hover {{ background:{th['PICKER_ACTIVE']}; }}
    QPushButton:pressed {{ background:{th['ACCENT']}; }}
    QPushButton[kind="accent"] {{ background:{th['ACCENT']}; color:white; padding:6px 12px; }}
    QPushButton[kind="accent"]:hover {{ background:#6aa0ff; }}
    QPushButton[kind="green"] {{ background:{th['GREEN']}; color:white; padding:6px 12px; }}
    QPushButton[kind="green"]:hover {{ background:#5edda0; }}
    QPushButton[kind="red"] {{ background:{th['RED']}; color:white; padding:6px 12px; }}
    QPushButton[kind="red"]:hover {{ background:#f07068; }}
    QPushButton[kind="small"] {{ font-size:11pt; padding:4px 8px; min-width:22px; }}
    QPushButton[kind="smalltext"] {{ padding:2px 2px; text-align:left; background:{th['PANEL']}; }}
    QPushButton[kind="icon"] {{ padding:2px 4px; background:{th['PANEL']}; }}
    QPushButton[kind="danger"] {{ padding:2px 4px; background:{th['PANEL']}; color:{th['RED']}; }}
    QPushButton[kind="danger"]:hover {{ background:{th['RED']}; color:white; }}
    QPushButton[kind="cut"] {{ background:{th['RED']}; color:white; font-weight:bold; padding:4px 14px; border:1px solid white; }}
    QPushButton[kind="tab"] {{ background:{th['ACCENT']}; color:white; font-weight:bold; padding:3px 12px; }}
    QWidget#panel QPushButton {{ background:{th['PANEL']}; }}
    QWidget#panel QPushButton:hover {{ background:{th['PICKER_ACTIVE']}; }}
    QWidget#panel QPushButton[kind="accent"] {{ background:{th['ACCENT']}; }}
    QWidget#panel QPushButton[kind="green"] {{ background:{th['GREEN']}; }}
    QWidget#panel QPushButton[kind="red"] {{ background:{th['RED']}; }}
    QWidget#panel QLabel, QWidget#panel QCheckBox {{ background:{th['PANEL']}; }}
    QLabel[kind="hint"] {{ color:{th['MUTED']}; font-size:8pt; }}
    QLabel[kind="time"] {{ font-size:11pt; font-weight:bold; }}
    QLabel[kind="rem"] {{ color:{th['ORANGE']}; font-size:11pt; font-weight:bold; }}
    QLabel[kind="mono"] {{ font-family:'{P.MONO_FONT}'; font-size:10pt; font-weight:bold; }}
    QLabel[kind="info"] {{ font-size:9pt; }}
    QLabel[kind="trecho"] {{ color:{th['GREEN']}; font-size:8pt; font-weight:bold; }}
    QLabel[kind="devbox"] {{ background:{th['BG']}; border:1px solid {th['MUTED']}; font-size:8pt; padding:1px 6px; }}
    QLabel[kind="status"] {{ color:{th['MUTED']}; }}
    QLabel[kind="mon"] {{ background:black; color:{th['MUTED']}; font-size:8pt; }}
    QLineEdit, QSpinBox, QComboBox {{ background:{th['ENTRY_BG']}; color:{th['FG']}; border:1px solid {th['LINE']};
                                     padding:2px 3px; selection-background-color:{th['ACCENT']}; }}
    QLineEdit:focus, QSpinBox:focus, QComboBox:focus {{ border:1px solid {th['ACCENT']}; }}
    QComboBox::drop-down {{ background:{th['PICKER_BG']}; width:14px; border:0; }}
    QComboBox QAbstractItemView {{ background:{th['ENTRY_BG']}; selection-background-color:{th['ACCENT']}; }}
    QPushButton[kind="picker"] {{ background:{th['PICKER_BG']}; padding:5px 8px; text-align:left; }}
    QPushButton[kind="picker"]:hover {{ background:{th['PICKER_ACTIVE']}; }}
    QCheckBox {{ spacing:5px; }}
    QCheckBox::indicator {{ width:11px; height:11px; border:1px solid {th['MUTED']}; background:{th['ENTRY_BG']}; }}
    QCheckBox::indicator:checked {{ background:{th['ACCENT']}; image:none; }}
    QTableWidget {{ background:{th['TREE_BG']}; border:0; font-size:11pt; selection-background-color:{th['ROW_SELECTED']};
                    selection-color:{th['FG']}; outline:0; }}
    QHeaderView::section {{ background:{th['TREE_HEAD']}; color:{th['MUTED']}; border:0; padding:6px; font-weight:bold; font-size:9pt; }}
    QListWidget {{ background:{th['TREE_BG']}; border:0; outline:0; }}
    QScrollBar:vertical {{ background:{th['SCROLL_BG']}; width:12px; margin:0; }}
    QScrollBar::handle:vertical {{ background:{th['SCROLL_THUMB']}; min-height:20px; }}
    QScrollBar:horizontal {{ background:{th['SCROLL_BG']}; height:12px; margin:0; }}
    QScrollBar::handle:horizontal {{ background:{th['SCROLL_THUMB']}; min-width:20px; }}
    QScrollBar::handle:hover {{ background:{th['MUTED']}; }}
    QScrollBar::add-line, QScrollBar::sub-line {{ width:0; height:0; }}
    QSplitter::handle {{ background:{th['LINE']}; }}
    QSlider::groove:horizontal {{ height:4px; background:{th['PICKER_BG']}; }}
    QSlider::sub-page:horizontal {{ background:{th['ACCENT']}; }}
    QSlider::handle:horizontal {{ background:{th['ACCENT']}; width:8px; margin:-6px 0; border:1px solid {th['LINE']}; }}
    QStatusBar {{ background:{th['BG']}; color:{th['MUTED']}; }}
    QMenu {{ background:{th['PANEL']}; color:{th['FG']}; border:1px solid {th['LINE']}; }}
    QMenu::item:selected {{ background:{th['ACCENT']}; color:white; }}
    QToolTip {{ background:{th['PANEL']}; color:{th['FG']}; border:1px solid {th['LINE']}; }}
    """


# ---------------------------------------------------------------------------------------------------------------- engine
class OutputEngine(QObject):
    """One output's picture, made ONCE into an OpenGL texture that every view of the output shows: an mpv player (mpv render
    API into a framebuffer) or, for the items the app draws itself (countdown…), a picture painted by Qt. It also does the
    fades: the views draw the texture with self.opacity (over black) and the volume follows it."""
    frame = Signal()
    timepos = Signal(float, float)                    # position, duration
    state = Signal(bool, bool)                        # paused, idle
    ended = Signal()                                  # a file reached its end (not a Stop)

    def __init__(self, muted=False):
        super().__init__()
        self.surf = QOffscreenSurface()               # each output's renderer: its own OpenGL context, in the app's share group
        self.surf.create()
        self.ctx = QOpenGLContext()
        self.ctx.setShareContext(QOpenGLContext.globalShareContext())
        self.ctx.create()
        self.ctx.makeCurrent(self.surf)
        import mpv
        self.m = P.new_mpv(vo="libmpv", keep_open="no", idle="yes", osc="no", input_default_bindings="no")
        self._gpa = mpv.MpvGlGetProcAddressFn(lambda _c, name: int(self.ctx.getProcAddress(name) or 0))
        self.rc = mpv.MpvRenderContext(self.m, "opengl", opengl_init_params={"get_proc_address": self._gpa})
        self.ctx.doneCurrent()
        if muted:
            self.m.mute = True
        self.fbo = None
        self.stex = None                              # the painted picture (QOpenGLTexture) while self.synth draws
        self.synth = None                             # () -> QImage: the item the app draws itself
        self._synth_t = QTimer(self)
        self._synth_t.timeout.connect(self._synth_tick)
        self.views = []
        self.user_stop = False
        self.cur = None                               # the item on air (dict) or None
        self._was_playing = False
        self.opacity, self.vol = 1.0, 80
        self.live_gen = -1
        self.blackout = False
        self.pips = {}                                # PiP layers over the picture: n -> {"eng", "rect" (x, y, w, h), "item"}
        self.xf = None                                # Output Transform (screen + monitors)
        self.testpat = None                           # QImage while the test pattern is on
        self.stats = False
        self.item_alpha = 1.0                         # the item's own opacity (list column «Opacity»)
        self.aspect = "fit"                           # the item's aspect: fit / fill / stretch / orig / a169 / a43
        self.tr = None                                # transition: {"kind", "t0", "dur", "fbo" (the outgoing picture)}
        self._tr_t = QTimer(self)
        self._tr_t.setInterval(16)
        self._tr_t.timeout.connect(self._tr_tick)
        self._snap_bl = None
        self._fade = None                             # (t0, secs, from, to, then)
        self._fade_t = QTimer(self)
        self._fade_t.setInterval(30)
        self._fade_t.timeout.connect(self._fade_tick)
        self.frame.connect(self._render)
        self.rc.update_cb = self.frame.emit           # (mpv's thread -> queued to the GUI thread)
        self._pos = [0.0, 0.0]
        for name in ("time-pos", "duration"):
            self.m.observe_property(name, self._on_time)
        for name in ("pause", "idle-active"):
            self.m.observe_property(name, self._on_state)

    # ---- what the views draw
    def texture(self):
        """(texture id, width, height) of the current picture, or None."""
        if self.synth is not None:
            t = self.stex
            return (t.textureId(), t.width(), t.height()) if t is not None else None
        f = self.fbo
        return (f.texture(), f.width(), f.height()) if f is not None else None

    def _refresh(self):
        for v in self.views:
            v.update()

    def _on_time(self, name, value):
        if name == "time-pos":
            self._pos[0] = float(value or 0)
        else:
            self._pos[1] = float(value or 0)
        if self.synth is None:
            self.timepos.emit(self._pos[0], self._pos[1])

    def _on_state(self, name, value):
        try:
            paused, idle = bool(self.m.pause), bool(self.m.idle_active)
        except Exception:
            return
        if name == "idle-active":
            if value and self._was_playing and not self.user_stop:
                self.ended.emit()
            self._was_playing = not value
        if self.synth is None:
            self.state.emit(paused, idle)

    def _render(self):
        if self.synth is not None:
            self.rc.update()
            return
        try:
            if not self.rc.update():
                return
            self.ctx.makeCurrent(self.surf)
            w, h = int(self.m.dwidth or 0), int(self.m.dheight or 0)
            if w < 2 or h < 2:
                self.ctx.doneCurrent()
                return
            if self.fbo is None or (self.fbo.width(), self.fbo.height()) != (w, h):
                self.fbo = QOpenGLFramebufferObject(w, h)
            self.rc.render(opengl_fbo={"fbo": self.fbo.handle(), "w": w, "h": h}, flip_y=False)
            self.ctx.functions().glFlush()
            self.ctx.doneCurrent()                    # (left current, the next output's picture came out black)
        except Exception as exc:
            P.diag_log(f"qt render: {exc}")
            return
        self._refresh()

    # ---- painted items
    def start_synth(self, fn, fps=10):
        self._mpv_stop()
        self.synth = fn
        self._synth_t.start(int(1000 / fps))
        self._synth_tick()
        self.state.emit(False, False)

    def _synth_tick(self):
        if self.synth is None:
            return
        try:
            img = self.synth()
            self.ctx.makeCurrent(self.surf)
            old, self.stex = self.stex, QOpenGLTexture(img.convertToFormat(QImage.Format_RGBA8888))
            self.stex.setMinMagFilters(QOpenGLTexture.Linear, QOpenGLTexture.Linear)
            if old is not None:
                old.destroy()
            self.ctx.functions().glFlush()
            self.ctx.doneCurrent()
        except Exception as exc:
            P.diag_log(f"qt synth: {exc}")
            self.synth = None
            self._synth_t.stop()
        self._refresh()

    def _end_synth(self):
        if self.synth is None and self.stex is None:
            return
        self.synth = None
        self._synth_t.stop()
        if self.stex is not None:
            self.ctx.makeCurrent(self.surf)
            self.stex.destroy()
            self.ctx.doneCurrent()
            self.stex = None

    # ---- playback
    def _mpv_stop(self):
        self.user_stop = True
        try:
            self.m.command("stop")
        except Exception:
            pass
        self.fbo = None

    def play(self, path, loop=False, opts="", keep=False, paused=False):
        self._end_synth()
        self.user_stop = False
        self.m.loop_file = loop if isinstance(loop, int) and not isinstance(loop, bool) else ("inf" if loop else "no")
        try:
            self.m.keep_open = "yes" if keep else "no"
        except Exception:
            pass
        self.m.pause = bool(paused)
        if opts:
            try:
                self.m.command("loadfile", path, "replace", -1, opts)
            except Exception:
                self.m.command("loadfile", path, "replace", opts)      # (mpv before 0.38: no index argument)
        else:
            self.m.play(path)

    def toggle_pause(self):
        if self.synth is None:
            self.m.pause = not bool(self.m.pause)

    def stop(self):
        self._end_synth()
        self._mpv_stop()
        self.cur = None
        self._fade = None
        self._fade_t.stop()
        self.opacity = 1.0
        self._apply_vol()
        self._refresh()
        self.state.emit(False, True)

    def seek(self, sec):
        try:
            self.m.command("seek", float(sec), "absolute+exact")
        except Exception:
            pass

    # ---- fades (to and from black; the sound follows)
    def set_volume(self, v):
        self.vol = int(v)
        self._apply_vol()
        for pp in self.pips.values():
            pp["eng"].set_volume(v)

    def pip_engine(self, n):
        pp = self.pips.get(n)
        if pp is None:
            pe = OutputEngine()
            pe.views = self.views                     # (a PiP's new frame redraws the output's views)
            pe.set_volume(self.vol)
            pp = self.pips[n] = {"eng": pe, "rect": tuple(P.pip_rect(P.pip_default()[(n - 1) % 4])), "item": None}
        return pp

    def begin_transition(self, kind, ms):
        """Keeps the picture on air (a copy) and starts `kind` (crossfade, black, wipes, slides) for `ms` ms over the new item."""
        tex = self.texture()
        if tex is None or ms <= 0 or kind in (None, "none"):
            return False
        try:
            self.ctx.makeCurrent(self.surf)
            fbo = QOpenGLFramebufferObject(tex[1], tex[2])
            if self._snap_bl is None:
                self._snap_bl = QOpenGLTextureBlitter()
                self._snap_bl.create()
            f = self.ctx.functions()
            fbo.bind()
            f.glViewport(0, 0, tex[1], tex[2])
            self._snap_bl.bind()
            self._snap_bl.blit(tex[0], QOpenGLTextureBlitter.targetTransform(QRectF(0, 0, tex[1], tex[2]), QRect(0, 0, tex[1], tex[2])),
                               QOpenGLTextureBlitter.OriginTopLeft)
            self._snap_bl.release()
            fbo.release()
            f.glFlush()
            self.ctx.doneCurrent()
        except Exception as exc:
            P.diag_log(f"qt transition: {exc}")
            return False
        self.tr = {"kind": kind, "t0": time.monotonic(), "dur": ms / 1000.0, "fbo": fbo, "alpha": self.item_alpha}
        self._tr_t.start()
        return True

    def tr_progress(self):
        if self.tr is None:
            return None
        return max(0.0, min(1.0, (time.monotonic() - self.tr["t0"]) / max(0.001, self.tr["dur"])))

    def _tr_tick(self):
        if self.tr is not None and self.tr_progress() >= 1.0:
            self.tr = None
            self._tr_t.stop()
        self._refresh()

    def pip_stop(self, n):
        pp = self.pips.get(n)
        if pp is not None:
            pp["item"] = None
            pp["eng"].stop()
            self._refresh()

    def pip_items(self):
        return {n: pp["item"] for n, pp in self.pips.items() if pp["item"] is not None}

    def _apply_vol(self):
        try:
            self.m.volume = self.vol * max(0.0, min(1.0, self.opacity))
        except Exception:
            pass

    def fade(self, secs, to, then=None):
        if secs <= 0:
            self.opacity = to
            self._apply_vol()
            self._refresh()
            if then:
                then()
            return
        self._fade = (time.monotonic(), float(secs), self.opacity, float(to), then)
        self._fade_t.start()

    def fading_out(self):
        return self._fade is not None and self._fade[3] < self._fade[2]

    def _fade_tick(self):
        if self._fade is None:
            self._fade_t.stop()
            return
        t0, secs, a, b, then = self._fade
        k = min(1.0, (time.monotonic() - t0) / secs)
        self.opacity = a + (b - a) * k
        self._apply_vol()
        self._refresh()
        if k >= 1.0:
            self._fade = None
            self._fade_t.stop()
            if then:
                then()

    def close(self):
        for pp in self.pips.values():
            pp["eng"].close()
        self.pips = {}
        self._end_synth()
        try:
            self.ctx.makeCurrent(self.surf)
            self.rc.free()
            self.fbo = None
            self.ctx.doneCurrent()
        except Exception:
            pass
        try:
            self.m.terminate()
        except Exception:
            pass


# ---------------------------------------------------------------------------------------------------------------- countdown
def draw_countdown(it, W=1280, H=720):
    """The countdown's picture (the classic look: ring, counter, name, end text, wall clock), painted by Qt."""
    cd = it.get("cd") or {}
    now = time.monotonic()
    left, done = P.cd_value(cd, now)
    total = max(1.0, float(cd.get("total") or 1))
    img = QImage(W, H, QImage.Format_RGB32)
    img.fill(QColor(cd.get("bg_color") or "#000000"))
    p = QPainter(img)
    p.setRenderHint(QPainter.Antialiasing)
    k = H / 1080.0 * float(cd.get("scale") or 100) / 100.0
    cx, cy = W / 2 + float(cd.get("dx") or 0) * W / 100, H / 2 + float(cd.get("dy") or 0) * H / 100
    warn = float(cd.get("warn") or 0)
    col = QColor(cd.get("counter_color") or "#FFFFFF")
    if done and cd.get("zero_red", True):
        col = QColor("#e5534b")
    elif cd.get("mode") == "down" and warn > 0 and 0 < left <= warn:
        col = QColor("#f0a030")
    if cd.get("ring"):
        r = 400 * k * float(cd.get("ring_size") or 100) / 100
        rw = float(cd.get("ring_width") or 38) * k
        rect = QRectF(cx - r, cy - r, 2 * r, 2 * r)
        pen = QPen(QColor(cd.get("ring_track") or "#3C3C3C"), rw)
        pen.setCapStyle(Qt.FlatCap)
        p.setPen(pen)
        p.drawEllipse(rect)
        frac = max(0.0, min(1.0, (left / total) if cd.get("mode") == "down" else (P.cd_elapsed(cd, now) / total)))
        rc = col if (done or (warn and left <= warn and cd.get("mode") == "down")) else QColor(cd.get("ring_color") or "#50C878")
        pen.setColor(rc)
        p.setPen(pen)
        span = int(-360 * 16 * frac) if cd.get("ring_dir", "cw") == "cw" else int(360 * 16 * frac)
        p.drawArc(rect, 90 * 16, span)
    txt = P.cd_fmt(left, total)
    f = QFont(cd.get("counter_font") or P.UI_FONT)
    f.setPixelSize(max(8, int(float(cd.get("counter_size") or 150) * 1.2 * k)))
    f.setBold(True)
    p.setFont(f)
    p.setPen(col)
    p.drawText(QRectF(0, cy - 200 * k, W, 400 * k).translated(cx - W / 2, 0), Qt.AlignCenter, txt)
    f2 = QFont(cd.get("text_font") or P.UI_FONT)
    f2.setPixelSize(max(8, int(float(cd.get("text_size") or 34) * 1.6 * k)))
    p.setFont(f2)
    p.setPen(QColor(cd.get("text_color") or "#B4B4B4"))
    if cd.get("show_name", True) and it.get("name"):
        p.drawText(QRectF(0, cy - 150 * k - 120 * k, W, 100 * k).translated(cx - W / 2, 0), Qt.AlignCenter, it["name"])
    lines = []
    if done and cd.get("end_text"):
        lines.append(P.cda_year_text(cd["end_text"], left) if hasattr(P, "cda_year_text") else cd["end_text"])
    if cd.get("show_hour"):
        lines.append(time.strftime("%I:%M %p" if cd.get("hour12") else "%H:%M"))
    if lines:
        p.drawText(QRectF(0, cy + 150 * k + 20 * k, W, 100 * k * len(lines)).translated(cx - W / 2, 0), Qt.AlignHCenter | Qt.AlignTop,
                   "\n".join(lines))
    p.end()
    return img


class VideoView(QOpenGLWidget):
    """Draws its output's texture, fitted (black bars), with the output's fade; a note when nothing plays."""

    def __init__(self, eng, note="", use_xf=True):
        super().__init__()
        self.eng, self.note, self.use_xf = eng, note, use_xf
        eng.views.append(self)
        self.bl = QOpenGLTextureBlitter()
        self._xfbo = None

    def initializeGL(self):
        self.bl.create()

    def hasHeightForWidth(self):
        return self.note != ""                          # (monitors keep 16:9; the full-screen view fills its screen)

    def heightForWidth(self, w):
        return int(w * 9 / 16)

    def paintGL(self):
        f = self.context().functions()
        f.glClearColor(0, 0, 0, 1)
        f.glClear(0x4000)
        if self.eng.blackout:
            return                                      # (blackout: the whole output goes black, its monitors too)
        if self.eng.testpat is not None:
            return                                      # (drawn by paintEvent)
        xf = self.eng.xf if (self.eng.xf and not P.xf_is_default(self.eng.xf) and self.use_xf) else None
        dpr = self.devicePixelRatio()
        W, H = self.width() * dpr, self.height() * dpr
        if xf is None:
            self._compose(f, W, H, self.defaultFramebufferObject())
            return
        # the finished picture into a framebuffer, then turned / scaled / mirrored / cut onto the view
        tex = self.eng.texture()
        tw, th = (tex[1], tex[2]) if tex is not None else (16, 9)
        rot = xf["rot"]
        fw, fh = (th, tw) if rot in (90, 270) else (tw, th)
        sc = min(W / fw, H / fh)
        cw, ch = int(tw * sc), int(th * sc)
        if cw < 2 or ch < 2:
            return
        if self._xfbo is None or (self._xfbo.width(), self._xfbo.height()) != (cw, ch):
            self._xfbo = QOpenGLFramebufferObject(cw, ch)
        self._xfbo.bind()
        f.glViewport(0, 0, cw, ch)
        f.glClearColor(0, 0, 0, 1)
        f.glClear(0x4000)
        self._compose(f, cw, ch, self._xfbo.handle())
        self._xfbo.release()
        f.glBindFramebuffer(0x8D40, self.defaultFramebufferObject())
        f.glViewport(0, 0, int(W), int(H))
        m = QMatrix4x4()
        m.translate(-1.0, 1.0)
        m.scale(2.0 / W, -2.0 / H)
        m.translate(W / 2, H / 2)
        m.rotate(rot, 0, 0, 1)
        m.scale(cw / 2 * xf["sx"] / 100 * (-1 if xf["fh"] else 1), ch / 2 * xf["sy"] / 100 * (-1 if xf["fv"] else 1))
        self.bl.bind()
        self.bl.setOpacity(1.0)
        self.bl.blit(self._xfbo.texture(), m, QOpenGLTextureBlitter.OriginBottomLeft)
        self.bl.release()
        f.glEnable(0x0C11)                              # GL_SCISSOR_TEST: the edge cut (black)
        for x0, y0, x1, y1 in ((0, 0, xf["l"], 100), (100 - xf["r"], 0, 100, 100), (0, 0, 100, xf["t"]), (0, 100 - xf["b"], 100, 100)):
            if x1 > x0 and y1 > y0:
                f.glScissor(int(W * x0 / 100), int(H - H * y1 / 100), int(W * (x1 - x0) / 100) + 1, int(H * (y1 - y0) / 100) + 1)
                f.glClear(0x4000)
        f.glDisable(0x0C11)

    def _compose(self, f, W, H, fbo):
        """The output's picture and its PiP layers, fitted into W x H (the bound framebuffer), with the item's aspect."""
        tex = self.eng.texture()
        tw, th = (tex[1], tex[2]) if tex is not None else (16, 9)
        asp = self.eng.aspect if tex is not None else "fit"
        if asp == "a169":
            tw, th = th * 16 / 9, th
        elif asp == "a43":
            tw, th = th * 4 / 3, th
        if asp == "stretch":
            w, h = W, H
        elif asp == "fill":
            sc = max(W / tw, H / th)
            w, h = tw * sc, th * sc
        elif asp == "orig" and self.note == "":
            w, h = tw, th                               # (1:1 pixels on the screen)
        else:
            sc = min(W / tw, H / th)
            w, h = tw * sc, th * sc
        canvas = QRectF((W - w) / 2, (H - h) / 2, w, h)
        full = QRect(0, 0, int(W), int(H))
        f.glEnable(0x0BE2)                              # GL_BLEND: the fade goes over the black
        f.glBlendFunc(0x0302, 0x0303)                   # SRC_ALPHA, ONE_MINUS_SRC_ALPHA
        self.bl.bind()
        p = self.eng.tr_progress()
        if p is not None:                               # a transition: the classic drawing (layers new / old)
            old = self.eng.tr["fbo"]
            ow, oh = old.width(), old.height()
            ok_ = min(W / ow, H / oh)
            ocanvas = QRectF((W - ow * ok_) / 2, (H - oh * ok_) / 2, ow * ok_, oh * ok_)
            for layer, alpha, bright, xs, sc_ in P.comp_transition_draw(self.eng.tr["kind"], p):
                t_ = tex if layer == "new" else (old.texture(), ow, oh)
                if t_ is None:
                    continue
                cv = canvas if layer == "new" else ocanvas
                cv = cv.translated(xs * cv.width(), 0)
                a_ = max(0.0, min(1.0, alpha * bright * (self.eng.opacity * self.eng.item_alpha if layer == "new" else self.eng.tr["alpha"])))
                x0, y0, x1, y1 = sc_
                clip = (x0, y0, x1, y1) != (0.0, 0.0, 1.0, 1.0)
                if clip:
                    f.glEnable(0x0C11)
                    base = canvas
                    f.glScissor(int(base.x() + x0 * base.width()), int((H - base.bottom()) + y0 * base.height()),
                                int((x1 - x0) * base.width()) + 1, int((y1 - y0) * base.height()) + 1)
                self.bl.setOpacity(a_)
                self.bl.blit(t_[0], QOpenGLTextureBlitter.targetTransform(cv, full),
                             QOpenGLTextureBlitter.OriginTopLeft if layer == "new" else QOpenGLTextureBlitter.OriginBottomLeft)
                if clip:
                    f.glDisable(0x0C11)
        elif tex is not None and self.eng.opacity > 0.001:
            self.bl.setOpacity(max(0.0, min(1.0, self.eng.opacity * self.eng.item_alpha)))
            self.bl.blit(tex[0], QOpenGLTextureBlitter.targetTransform(canvas, full), QOpenGLTextureBlitter.OriginTopLeft)
        for n in sorted(self.eng.pips):                 # the PiP layers, over the picture, in their places
            pp = self.eng.pips[n]
            pt = pp["eng"].texture() if pp["item"] is not None else None
            if pt is None or pp["eng"].opacity <= 0.001:
                continue
            x, y, rw, rh = pp["rect"]
            box = QRectF(canvas.x() + x * canvas.width(), canvas.y() + y * canvas.height(), rw * canvas.width(), rh * canvas.height())
            k = min(box.width() / pt[1], box.height() / pt[2])
            r = QRectF(box.center().x() - pt[1] * k / 2, box.center().y() - pt[2] * k / 2, pt[1] * k, pt[2] * k)
            self.bl.setOpacity(max(0.0, min(1.0, pp["eng"].opacity)))
            self.bl.blit(pt[0], QOpenGLTextureBlitter.targetTransform(r, full), QOpenGLTextureBlitter.OriginTopLeft)
        self.bl.release()
        f.glDisable(0x0BE2)

    def set_engine(self, eng):
        if self in self.eng.views:
            self.eng.views.remove(self)
        self.eng = eng
        eng.views.append(self)
        self.update()

    def paintEvent(self, e):
        super().paintEvent(e)
        if self.eng.testpat is not None and not self.eng.blackout:
            p = QPainter(self)
            p.fillRect(self.rect(), QColor("black"))
            img = self.eng.testpat
            sc = min(self.width() / img.width(), self.height() / img.height())
            w, h = img.width() * sc, img.height() * sc
            p.drawImage(QRectF((self.width() - w) / 2, (self.height() - h) / 2, w, h), img)
            p.end()
        elif self.eng.stats and self.note == "":
            p = QPainter(self)
            e_ = self.eng
            t = e_.texture()
            lines = [f"{t[1]}×{t[2]}" if t else "—"]
            try:
                lines.append(f"{float(e_.m.estimated_vf_fps or e_.m.container_fps or 0):.2f} fps · "
                             f"{e_.m.video_codec or ''}".strip(" ·"))
                lines.append(f"{fmt_t(e_._pos[0])} / {fmt_t(e_._pos[1])} · drop {int(e_.m.frame_drop_count or 0)}")
            except Exception:
                pass
            if e_.cur is not None:
                lines.insert(0, str(e_.cur.get("name") or os.path.basename(e_.cur.get("path") or "")))
            f = QFont(P.MONO_FONT)
            f.setPixelSize(max(12, self.height() // 50))
            p.setFont(f)
            fm = p.fontMetrics()
            bw = max(fm.horizontalAdvance(l_) for l_ in lines) + 20
            bh = fm.height() * len(lines) + 12
            p.fillRect(QRectF(16, 16, bw, bh), QColor(0, 0, 0, 170))
            p.setPen(QColor("#e8eaed"))
            for k, l_ in enumerate(lines):
                p.drawText(26, 22 + fm.ascent() + k * fm.height(), l_)
            p.end()
        if self.eng.texture() is None and not self.eng.pip_items() and self.note and self.eng.testpat is None:
            p = QPainter(self)
            p.setPen(QColor("#8b919c"))
            p.drawText(self.rect(), Qt.AlignCenter, self.note)
            p.end()


# ---------------------------------------------------------------------------------------------------------------- screens
def qt_screen_geo(sc):
    """A Qt screen's place in device pixels (the classic interface stores screens that way: x, y, w, h)."""
    g, r = sc.geometry(), sc.devicePixelRatio()
    return [int(round(g.x() * r)), int(round(g.y() * r)), int(round(g.width() * r)), int(round(g.height() * r))]


def screen_index_from_geo(g):
    if isinstance(g, int) and not isinstance(g, bool):
        return g                                       # (shows saved by the first Qt versions: an index)
    if not (isinstance(g, list) and len(g) == 4):
        return None
    best, bd = None, None
    for i, sc in enumerate(QGuiApplication.screens()):
        q = qt_screen_geo(sc)
        d = sum(abs(a - b) for a, b in zip(q, g))
        if bd is None or d < bd:
            best, bd = i, d
    return best if bd is not None and bd <= 8 else None


def test_pattern(name, w=1920, h=1080):
    """SMPTE-like bars with the output's name and its size (Test pattern)."""
    img = QImage(w, h, QImage.Format_RGB32)
    p = QPainter(img)
    top = ["#c0c0c0", "#c0c000", "#00c0c0", "#00c000", "#c000c0", "#c00000", "#0000c0"]
    bw = w / 7
    for k, c in enumerate(top):
        p.fillRect(QRectF(k * bw, 0, bw + 1, h * 0.67), QColor(c))
    mid = ["#0000c0", "#131313", "#c000c0", "#131313", "#00c0c0", "#131313", "#c0c0c0"]
    for k, c in enumerate(mid):
        p.fillRect(QRectF(k * bw, h * 0.67, bw + 1, h * 0.08), QColor(c))
    for k, c in enumerate(["#00214c", "#ffffff", "#32006a", "#131313", "#090909", "#131313", "#1d1d1d", "#131313"]):
        p.fillRect(QRectF(k * w / 8, h * 0.75, w / 8 + 1, h * 0.25), QColor(c))
    p.setRenderHint(QPainter.Antialiasing)
    p.setPen(QPen(QColor("white"), max(2, h // 360)))
    p.setBrush(Qt.NoBrush)
    r = h * 0.28
    p.drawEllipse(QRectF(w / 2 - r, h * 0.37 - r, 2 * r, 2 * r))
    p.drawLine(int(w / 2), 0, int(w / 2), int(h * 0.67))
    p.drawLine(0, int(h * 0.37), w, int(h * 0.37))
    f = QFont(P.UI_FONT)
    f.setPixelSize(max(12, h // 14))
    f.setBold(True)
    p.setFont(f)
    box = QRectF(w / 2 - w * 0.22, h * 0.37 - h * 0.08, w * 0.44, h * 0.16)
    p.fillRect(box, QColor(0, 0, 0, 200))
    p.drawText(box, Qt.AlignCenter, f"{name}\n{w}×{h}")
    p.end()
    return img


class MultiviewWindow(QWidget):
    """Multiview: every output's picture in one window (a grid), with its name in its colour."""

    def __init__(self, win):
        super().__init__(None, Qt.Window)
        self.win = win
        self.setWindowTitle(P._ico_split(win.T("btn_multiview"))[1])
        self.setStyleSheet("background:black;")
        self.grid = QGridLayout(self)
        self.grid.setContentsMargins(4, 4, 4, 4)
        self.grid.setSpacing(4)
        self.views = []
        self.rebuild()
        self.resize(1280, 760)

    def rebuild(self):
        for v in self.views:
            if v in v.eng.views:
                v.eng.views.remove(v)
        while self.grid.count():
            w = self.grid.takeAt(0).widget()
            if w is not None:
                w.setParent(None)
                w.deleteLater()
        self.views = []
        outs = [o for o in self.win.outs if o.src is None]
        cols = 1 if len(outs) <= 1 else (2 if len(outs) <= 4 else 3)
        for k, o in enumerate(outs):
            box = QWidget()
            bl = QVBoxLayout(box)
            bl.setContentsMargins(0, 0, 0, 0)
            bl.setSpacing(0)
            lb = QLabel(f"{o.num}  {o.name.text()}")
            lb.setStyleSheet(f"background:{o.color}; color:white; font-weight:bold; padding:2px 8px;")
            bl.addWidget(lb)
            v = VideoView(o.eng, "")
            bl.addWidget(v, 1)
            self.views.append(v)
            self.grid.addWidget(box, k // cols, k % cols)

    def closeEvent(self, e):
        for v in self.views:
            if v in v.eng.views:
                v.eng.views.remove(v)
        self.win.mv = None
        e.accept()


class TransformDialog(QDialog):
    """Output Transform: rotation, horizontal / vertical scale, edge cut and mirror of the output's finished picture."""

    def __init__(self, card):
        super().__init__(card)
        self.card, win = card, card.win
        self.setWindowTitle(f"{P._ico_split(win.T('xf_title'))[1]} — {card.name.text()}")
        xf = dict(card.xf)
        g = QGridLayout(self)
        self.w = {}
        r = 0
        g.addWidget(QLabel("Rotação / Rotation"), r, 0)
        rot = QComboBox()
        rot.addItems(["0°", "90°", "180°", "270°"])
        rot.setCurrentIndex([0, 90, 180, 270].index(xf["rot"]))
        g.addWidget(rot, r, 1)
        self.w["rot"] = rot
        for key, label, lo, hi in (("sx", "Escala H / Scale H (%)", 10, 400), ("sy", "Escala V / Scale V (%)", 10, 400),
                                   ("l", "Corte esquerda / Cut left (%)", 0, 100), ("r", "Corte direita / Cut right (%)", 0, 100),
                                   ("t", "Corte cima / Cut top (%)", 0, 100), ("b", "Corte baixo / Cut bottom (%)", 0, 100)):
            r += 1
            g.addWidget(QLabel(label), r, 0)
            sb = QDoubleSpinBox()
            sb.setRange(lo, hi)
            sb.setDecimals(1)
            sb.setValue(float(xf[key]))
            g.addWidget(sb, r, 1)
            self.w[key] = sb
        for key, label in (("fh", "Espelhar na horizontal / Mirror horizontally"), ("fv", "Espelhar na vertical / Mirror vertically")):
            r += 1
            c = QCheckBox(label)
            c.setChecked(bool(xf[key]))
            g.addWidget(c, r, 0, 1, 2)
            self.w[key] = c
        for wd in self.w.values():
            sig = getattr(wd, "valueChanged", None) or getattr(wd, "toggled", None)
            if isinstance(wd, QComboBox):
                sig = wd.currentIndexChanged
            sig.connect(self._apply)
        r += 1
        row = QHBoxLayout()
        rs = QPushButton("Repor / Reset")
        rs.clicked.connect(self._reset)
        row.addWidget(rs)
        row.addStretch(1)
        ok = QPushButton("OK")
        ok.clicked.connect(self.accept)
        row.addWidget(ok)
        g.addLayout(row, r, 0, 1, 2)

    def _apply(self, *_a):
        xf = {"rot": [0, 90, 180, 270][self.w["rot"].currentIndex()], "fh": self.w["fh"].isChecked(), "fv": self.w["fv"].isChecked()}
        for k in ("sx", "sy", "l", "r", "t", "b"):
            xf[k] = self.w[k].value()
        self.card.set_xf(P.xf_clean(xf))

    def _reset(self):
        d = P.xf_default()
        for k, wd in self.w.items():
            wd.blockSignals(True)
            if k == "rot":
                wd.setCurrentIndex(0)
            elif k in ("fh", "fv"):
                wd.setChecked(False)
            else:
                wd.setValue(float(d[k]))
            wd.blockSignals(False)
        self._apply()


class PipDialog(QDialog):
    """PiP settings of an output's 4 layers: place (9 positions or custom), size, margin, opacity, sound."""

    def __init__(self, win, card):
        super().__init__(win)
        self.win, self.card = win, card
        self.setWindowTitle(f"{P._ico_split(win.T('btn_pip'))[1]} — {card.name.text()}")
        v = QVBoxLayout(self)
        tabs = QTabWidget()
        v.addWidget(tabs)
        self.ws = []
        for n in range(1, 5):
            c = card.pip_cfg[n - 1]
            page = QWidget()
            g = QGridLayout(page)
            w = {}
            g.addWidget(QLabel("Posição / Position"), 0, 0)
            al = QComboBox()
            aligns = ["tl", "top", "tr", "left", "center", "right", "bl", "bottom", "br", "custom"]
            al.addItems(["↖", "↑", "↗", "←", "•", "→", "↙", "↓", "↘", "✎ custom"])
            al.setCurrentIndex(aligns.index(c.get("align")) if c.get("align") in aligns else 2)
            g.addWidget(al, 0, 1)
            w["align"] = (al, aligns)
            full = QCheckBox("Ecrã inteiro / Full screen")
            full.setChecked(c.get("mode") == "full")
            g.addWidget(full, 1, 0, 1, 2)
            w["full"] = full
            for r, (key, label, lo, hi, k) in enumerate((("w", "Largura / Width (%)", 2, 100, 100), ("h", "Altura / Height (%)", 2, 100, 100),
                                                         ("x", "X (%)", 0, 100, 100), ("y", "Y (%)", 0, 100, 100),
                                                         ("margin", "Margem / Margin (%)", 0, 20, 100),
                                                         ("opacity", "Opacidade / Opacity (%)", 0, 100, 100)), start=2):
                g.addWidget(QLabel(label), r, 0)
                sb = QDoubleSpinBox()
                sb.setRange(lo, hi)
                sb.setDecimals(1)
                sb.setValue(float(c.get(key, 0)) * k)
                g.addWidget(sb, r, 1)
                w[key] = sb
            mu = QCheckBox(P._ico_split(win.T("out_mute_lbl"))[1])
            mu.setChecked(bool(c.get("mute")))
            g.addWidget(mu, 8, 0, 1, 2)
            w["mute"] = mu
            for key, wd in w.items():
                if key == "align":
                    wd[0].currentIndexChanged.connect(self._apply)
                elif isinstance(wd, QCheckBox):
                    wd.toggled.connect(self._apply)
                else:
                    wd.valueChanged.connect(self._apply)
            tabs.addTab(page, f"PiP {n}")
            self.ws.append(w)
        ok = QPushButton("OK")
        ok.clicked.connect(self.accept)
        v.addWidget(ok, 0, Qt.AlignRight)

    def _apply(self, *_a):
        cfg = []
        for n, w in enumerate(self.ws, start=1):
            c = dict(self.card.pip_cfg[n - 1])
            al, aligns = w["align"]
            c["align"] = aligns[al.currentIndex()]
            c["mode"] = "full" if w["full"].isChecked() else "manual"
            for key in ("w", "h", "x", "y", "margin", "opacity"):
                c[key] = w[key].value() / 100.0
            c["mute"] = w["mute"].isChecked()
            cfg.append(c)
        self.card.pip_cfg = P.pip_clean(cfg)
        self.card.apply_pip_cfg()
        self.win.mark_dirty()


class ScreenWindow(QWidget):
    """An output's full-screen window on its screen."""

    def __init__(self, eng, screen):
        super().__init__(None, Qt.FramelessWindowHint | Qt.Tool | Qt.WindowStaysOnTopHint)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.setStyleSheet("background:black")
        self.windowed = False
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        self.view = VideoView(eng)
        lay.addWidget(self.view)
        self.place(screen)

    def place(self, screen):
        self.setGeometry(screen.geometry())
        self.show()
        if self.windowHandle() is not None:
            self.windowHandle().setScreen(screen)
        self.setGeometry(screen.geometry())

    def close_(self):
        try:
            self.view.eng.views.remove(self.view)
        except ValueError:
            pass
        self.close()
        self.deleteLater()


# ---------------------------------------------------------------------------------------------------------------- outputs
class OutputCard(QFrame):
    """An output's card, laid out like the classic interface's: title row (collapse, colour, name, screen, Turn On, ✕), tools,
    volume, [format | Audio Out + monitor + transition + item name | NDI / camera / … ], progress bar, times, transport."""

    def __init__(self, win, num, name, color, screen_idx=None, src=None):
        super().__init__()
        self.win, self.num, self.color = win, num, color
        self.src = src                                  # split: this output shows another output's picture
        self.eng = src.eng if src is not None else OutputEngine()
        self.screen_win = None
        self.screen_idx = screen_idx
        self.collapsed = False
        self.xfade_ms = 0
        self.setObjectName("panel")
        self.setStyleSheet(f"QFrame#panel {{ border:2px solid {color}; }}")
        T, th = win.T, P.THEMES[win.theme]
        lay = QVBoxLayout(self)
        lay.setContentsMargins(5, 5, 5, 5)
        lay.setSpacing(4)
        # title row: centred, the ✕ at the right edge
        sel = QHBoxLayout()
        sel.setSpacing(0)
        sel.addStretch(1)
        self.arrow = win.ibtn("keyboard_arrow_down", "icon", self.toggle_collapse)
        sel.addWidget(self.arrow)
        sel.addSpacing(4)
        self.swatch = QLabel()
        self.swatch.setFixedSize(20, 22)
        self.swatch.setStyleSheet(f"background:{color};")
        sel.addWidget(self.swatch)
        sel.addSpacing(6)
        self.name = QLineEdit(name)
        self.name.setAlignment(Qt.AlignCenter)
        self.name.setFixedWidth(112)
        self.name.editingFinished.connect(self._renamed)
        sel.addWidget(self.name)
        sel.addSpacing(6)
        self.sel_x = QWidget()
        self.sel_x.setObjectName("panel")
        sx = QHBoxLayout(self.sel_x)
        sx.setContentsMargins(0, 0, 0, 0)
        sx.setSpacing(0)
        self.screen = QPushButton()
        self.screen.setProperty("kind", "picker")
        self.screen.setFixedWidth(150)
        self.screen.setIcon(QIcon())
        self.screen.clicked.connect(self._screen_menu)
        sx.addWidget(self.screen)
        sx.addSpacing(6)
        self.on_btn = win.kbtn("out_on", None, "accent")
        self.on_btn.setCheckable(True)
        self.on_btn.toggled.connect(self._toggle_screen)
        sx.addWidget(self.on_btn)
        sx.addSpacing(6)
        self.dot = QLabel("●")
        self.dot.setStyleSheet(f"color:{th['GREEN']}; font-size:12pt;")
        sx.addWidget(self.dot)
        sel.addWidget(self.sel_x)
        sel.addStretch(1)
        sel.addWidget(win.ibtn("close", "danger", lambda: win.remove_output(self)))
        lay.addLayout(sel)
        # tools: Output Transform · DMX · Test pattern
        self.tools = QWidget()
        self.tools.setObjectName("panel")
        tl = QHBoxLayout(self.tools)
        tl.setContentsMargins(0, 0, 0, 0)
        tl.setSpacing(4)
        tl.addStretch(1)
        tl.addWidget(win.ibtn("transform", "icon", lambda: TransformDialog(self).exec(), P._ico_split(T("xf_title"))[1]))
        tl.addWidget(win.ibtn("palette", "icon", win.todo, "DMX"))
        self.tp_btn = win.kbtn("btn_testpat", self.toggle_testpat, "icon")
        tl.addWidget(self.tp_btn)
        tl.addStretch(1)
        lay.addWidget(self.tools)
        # volume (a compact slider, centred) + its box + Mute
        vr = QHBoxLayout()
        vr.addStretch(1)
        vl = win.lbl("out_vol_lbl", "hint")
        vr.addWidget(vl)
        vr.addSpacing(6)
        self.vol = QSlider(Qt.Horizontal)
        self.vol.setRange(0, 100)
        self.vol.setValue(80)
        self.vol.setFixedWidth(180)
        vr.addWidget(self.vol)
        self.vol_ent = QLineEdit("80")
        self.vol_ent.setFixedWidth(40)
        self.vol_ent.setAlignment(Qt.AlignRight)
        self.vol_ent.editingFinished.connect(lambda: self.vol.setValue(max(0, min(100, int(self.vol_ent.text() or 0)
                                                                                   if self.vol_ent.text().isdigit() else 80))))
        self.vol.valueChanged.connect(lambda v: self.vol_ent.setText(str(v)))
        vr.addSpacing(4)
        vr.addWidget(self.vol_ent)
        vr.addSpacing(10)
        self.mute = QCheckBox(T("out_mute_lbl"))
        vr.addWidget(self.mute)
        vr.addStretch(1)
        lay.addLayout(vr)
        # [format] [Audio Out · monitor · transition · name] [outputs of the output]
        row = QHBoxLayout()
        row.setSpacing(6)
        row.addStretch(1)
        self.fmt = QWidget()
        self.fmt.setObjectName("panel")
        fl = QVBoxLayout(self.fmt)
        fl.setContentsMargins(0, 0, 0, 0)
        fl.setSpacing(0)
        self.combos = {}
        for key, vals, ed in (("res_label", [T("opt_original")] + list(P.RES_OPTIONS[1:]), True),
                              ("depth_label", [T("depth_8"), T("depth_10")], False),
                              ("rs_label", [T("rs_" + k) for k, _s, _d in P.OUT_SCALERS], False),
                              ("fps_label", [T("opt_original")] + list(P.FPS_OPTIONS[1:]), True)):
            fl.addWidget(win.lbl(key, "hint"))
            cb = QComboBox()
            cb.setEditable(ed)
            cb.addItems([str(v) for v in vals])
            cb.setFixedWidth(108 if key != "depth_label" else 134)
            cb.activated.connect(lambda _i: self.win.todo())
            fl.addWidget(cb)
            fl.addSpacing(3)
            self.combos[key] = cb
        fl.addWidget(win.lbl("adelay_label", "hint"))
        self.adelay = QSpinBox()
        self.adelay.setRange(-2000, 2000)
        self.adelay.setSingleStep(10)
        self.adelay.setFixedWidth(104)
        fl.addWidget(self.adelay)
        fl.addStretch(1)
        row.addWidget(self.fmt, 0, Qt.AlignTop)
        mid = QVBoxLayout()
        mid.setSpacing(0)
        self.arow = QWidget()
        self.arow.setObjectName("panel")
        al = QVBoxLayout(self.arow)
        al.setContentsMargins(0, 0, 0, 4)
        al.setSpacing(1)
        al.addWidget(win.lbl("audio_out_lbl", "hint"), 0, Qt.AlignHCenter)
        self.audio_lbl = QLabel(T("ar_default_dev") + " · 1←L  2←R")
        self.audio_lbl.setProperty("kind", "devbox")
        self.audio_lbl.setAlignment(Qt.AlignCenter)
        self.audio_lbl.setWordWrap(True)
        self.audio_lbl.setFixedWidth(160)
        al.addWidget(self.audio_lbl, 0, Qt.AlignHCenter)
        mid.addWidget(self.arow)
        self.view = VideoView(self.eng, T("mon_title"))
        self.view.setFixedSize(200, 112)
        mid.addWidget(self.view, 0, Qt.AlignHCenter)
        self.xrow = QWidget()
        self.xrow.setObjectName("panel")
        xl = QHBoxLayout(self.xrow)
        xl.setContentsMargins(0, 4, 0, 0)
        xl.setSpacing(4)
        xl.addWidget(win.lbl("xfade_word", "hint"))
        self.xtype = QComboBox()
        self.xtype.addItems([T("xt_" + c) for c in P.XT_TYPES])
        self.xtype.setFixedWidth(110)
        xl.addWidget(self.xtype)
        self.xms = QSpinBox()
        self.xms.setRange(0, 10000)
        self.xms.setSingleStep(100)
        self.xms.setFixedWidth(66)
        xl.addWidget(self.xms)
        xl.addWidget(QLabel("ms"))
        mid.addWidget(self.xrow, 0, Qt.AlignHCenter)
        self.title = QLabel("")
        self.title.setAlignment(Qt.AlignCenter)
        self.title.setWordWrap(True)
        self.title.setFixedSize(200, 34)
        self.title.setStyleSheet("font-weight:bold;")
        mid.addWidget(self.title, 0, Qt.AlignHCenter)
        mid.addStretch(1)
        row.addLayout(mid)
        self.chk = QWidget()
        self.chk.setObjectName("panel")
        cl = QVBoxLayout(self.chk)
        cl.setContentsMargins(0, 0, 0, 0)
        cl.setSpacing(4)
        self.chks = []
        vname = "MMP - Virtual Camera" + ("" if num == 1 else f" {num}")
        for kind, text, edit in (("chk", T("btn_ndi_opts"), False), ("chk", "◙ " + vname, True),
                                 ("chk", "🎤 " + f"MMP - Output {num} Audio", True), ("chk", T("btn_tc"), True),
                                 ("chk", "📊 " + T("stats_btn"), False), ("chk", "🖱 " + T("show_mouse"), False),
                                 ("btn", T("btn_rtmp_out"), False), ("chk", T("btn_rec"), False)):
            h = QHBoxLayout()
            h.setSpacing(2)
            if kind == "chk":
                c = QCheckBox()
                self.chks.append(c)
                h.addWidget(c)
            else:
                h.addSpacing(14)
            ic, rest = P._ico_split(text)
            b = QPushButton(rest if ic else text)
            b.setProperty("kind", "smalltext")
            if ic:
                b.setIcon(mat_icon(ic, P.ICON_COLOR.get(ic, th["FG"])))
            b.clicked.connect(win.todo)
            h.addWidget(b)
            if edit:
                h.addWidget(win.ibtn("edit", "icon", win.todo))
            h.addStretch(1)
            cl.addLayout(h)
        cl.addStretch(1)
        row.addWidget(self.chk, 0, Qt.AlignTop)
        row.addStretch(1)
        lay.addLayout(row)
        # progress bar with its ruler, the times, the transport buttons
        self.seek = Timeline(ruler=True)
        self.seek.theme = th
        self.seek.seek.connect(lambda t: self.eng.seek(t))
        lay.addWidget(self.seek)
        tr = QHBoxLayout()
        tr.addStretch(1)
        self.time = QLabel("00:00 / 00:00")
        self.time.setProperty("kind", "time")
        tr.addWidget(self.time)
        tr.addSpacing(8)
        self.rem = QLabel("−00:00")
        self.rem.setProperty("kind", "rem")
        tr.addWidget(self.rem)
        tr.addSpacing(10)
        self.tot = QLabel("Σ 00:00")
        self.tot.setProperty("kind", "time")
        tr.addWidget(self.tot)
        tr.addStretch(1)
        lay.addLayout(tr)
        br = QHBoxLayout()
        br.setSpacing(2)
        br.addStretch(1)
        self.btns = {}
        for key, ic, fn in (("prev", "skip_previous", lambda: win.step(self, -1)), ("play", "play_arrow", self._play_pause),
                            ("stop", "stop", self._stop), ("next", "skip_next", lambda: win.step(self, 1))):
            b = win.ibtn(ic, "small", fn)
            br.addWidget(b)
            self.btns[key] = b
        br.addSpacing(5)
        br.addWidget(win.ibtn(None, "small", lambda: self._to_mark("in"), "⇤◆"))
        br.addWidget(win.ibtn(None, "small", lambda: self._to_mark("out"), "◆⇥"))
        br.addSpacing(8)
        br.addWidget(win.ibtn("fullscreen", "small", self.toggle_fullscreen))
        br.addStretch(1)
        lay.addLayout(br)
        self.ctl_widgets = [self.seek, self.time, self.rem, self.tot] + list(self.btns.values())
        if src is not None:
            for w in self.ctl_widgets:
                w.hide()
            self.title.setText(win.t("split_of", n=src.num))
        else:
            self.vol.valueChanged.connect(self.eng.set_volume)
            self.mute.toggled.connect(self._mute)
            self.eng.set_volume(80)
            self.eng.timepos.connect(self._on_time)
            self.eng.state.connect(self._on_state)
            self.eng.ended.connect(lambda: win.on_ended(self))
        self.xtype.currentIndexChanged.connect(self._xfade)
        self.xms.valueChanged.connect(self._xfade)
        # what works in Qt: statistics and mouse on the screen, the rest says it comes later
        for k, c in enumerate(self.chks):
            if k == 4:
                c.toggled.connect(self._stats)
            elif k == 5:
                c.toggled.connect(self._mouse)
            else:
                c.toggled.connect(lambda v, c=c: (c.blockSignals(True), c.setChecked(False), c.blockSignals(False), self.win.todo())
                                  if v else None)
        self.xf = P.xf_default()
        self.pip_cfg = P.pip_default()
        self.audio_dev = "auto"
        self.scaler = "auto"
        self.adelay.valueChanged.connect(self._adelay)
        self.combos["rs_label"].activated.disconnect()
        self.combos["rs_label"].activated.connect(self._scaler)
        self.audio_lbl.mousePressEvent = lambda _e: self._audio_menu()
        self.audio_lbl.setCursor(Qt.PointingHandCursor)
        self.retranslate()

    # ---- the output's settings (saved in the show like the classic interface)
    def load_spec(self, spec):
        if isinstance(spec.get("volume"), (int, float)) and not isinstance(spec.get("volume"), bool):
            self.vol.setValue(int(max(0, min(100, spec["volume"]))))
        self.set_xf(P.xf_clean(spec.get("transform")))
        self.pip_cfg = P.pip_clean(spec.get("pips"))
        xt = spec.get("transition")
        if xt in P.XT_TYPES:
            self.xtype.setCurrentIndex(list(P.XT_TYPES).index(xt))
        if isinstance(spec.get("crossfade"), int) and not isinstance(spec.get("crossfade"), bool):
            self.xms.setValue(max(0, min(10000, spec["crossfade"])))
        if isinstance(spec.get("audio_delay"), int) and not isinstance(spec.get("audio_delay"), bool):
            self.adelay.setValue(max(-2000, min(2000, spec["audio_delay"])))
        rs = spec.get("resize_filter")
        keys = [k for k, _s, _d in P.OUT_SCALERS]
        if rs in keys:
            self.combos["rs_label"].setCurrentIndex(keys.index(rs))
            self._scaler(keys.index(rs))
        for key, cb in (("resolution", self.combos["res_label"]), ("fps", self.combos["fps_label"])):
            v = spec.get(key)
            if isinstance(v, str) and v:
                cb.setEditText(v) if cb.isEditable() else None
        ar = spec.get("audio") if isinstance(spec.get("audio"), dict) else {}
        if isinstance(ar.get("dev"), str) and ar["dev"]:
            self._set_audio(ar["dev"], ar.get("dev_label") or "")
        if spec.get("show_mouse") is True:
            self.chks[5].setChecked(True)
        if spec.get("collapsed") is True and not self.collapsed:
            self.toggle_collapse()

    def spec_out(self):
        spec = dict(getattr(self, "spec", {}) or {})          # (options the Qt interface does not handle yet stay as they were)
        spec.update({"num": self.num, "name": self.name.text().strip() or f"Output {self.num}", "color": self.color,
                     "volume": self.vol.value(), "transform": dict(self.xf), "pips": self.pip_cfg,
                     "transition": P.XT_TYPES[self.xtype.currentIndex()], "crossfade": self.xms.value(),
                     "audio_delay": self.adelay.value(), "resize_filter": self.scaler, "collapsed": self.collapsed,
                     "show_mouse": self.chks[5].isChecked()})
        ar = dict(spec.get("audio") if isinstance(spec.get("audio"), dict) else P.ar_default())
        ar["dev"], ar["dev_label"] = self.audio_dev, getattr(self, "audio_dev_label", "") or ""
        spec["audio"] = ar
        spec["split"] = self.src.num if self.src is not None else None
        scs = QGuiApplication.screens()
        spec["screen"] = qt_screen_geo(scs[self.screen_idx]) if self.screen_idx is not None and 0 <= self.screen_idx < len(scs) else None
        return spec

    def set_xf(self, xf):
        self.xf = xf
        self.eng.xf = None if P.xf_is_default(xf) else xf
        self.eng._refresh()
        self.win.mark_dirty() if hasattr(self, "spec") else None

    def apply_pip_cfg(self):
        for n, pp in self.eng.pips.items():
            c = self.pip_cfg[n - 1]
            pp["rect"] = tuple(P.pip_rect(c))
            pp["eng"].item_alpha = float(c.get("opacity", 1.0))
            try:
                pp["eng"].m.mute = bool(c.get("mute") or self.mute.isChecked())
            except Exception:
                pass
        self.eng._refresh()

    def toggle_testpat(self):
        self.eng.testpat = None if self.eng.testpat is not None else test_pattern(self.name.text())
        th = P.THEMES[self.win.theme]
        self.tp_btn.setStyleSheet(f"background:{th['ACCENT']}; color:white;" if self.eng.testpat is not None else "")
        self.eng._refresh()

    def _stats(self, v):
        self.eng.stats = bool(v)
        self.eng._refresh()

    def _mouse(self, v):
        if self.screen_win is not None:
            self.screen_win.setCursor(Qt.ArrowCursor if v else Qt.BlankCursor)
        self.win.mark_dirty()

    def _adelay(self, v):
        for e in [self.eng] + [pp["eng"] for pp in self.eng.pips.values()]:
            try:
                e.m.audio_delay = v / 1000.0
            except Exception:
                pass

    def _scaler(self, k):
        key, sc, deint = P.OUT_SCALERS[k]
        self.scaler = key
        try:
            self.eng.m.scale = sc or "spline36"
            self.eng.m.vf = f"lavfi=[{deint}]" if deint else ""
        except Exception:
            pass

    def _audio_menu(self):
        m = QMenu(self)
        try:
            devs = [d for d in (self.eng.m.audio_device_list or []) if isinstance(d, dict) and d.get("name")]
        except Exception:
            devs = []
        for d in devs:
            name, desc = d["name"], d.get("description") or d["name"]
            a = m.addAction(desc if name != "auto" else self.win.T("ar_default_dev"), lambda n=name, ds=desc: self._set_audio(n, ds))
            a.setCheckable(True)
            a.setChecked(name == self.audio_dev)
        m.exec(self.audio_lbl.mapToGlobal(self.audio_lbl.rect().bottomLeft()))

    def _set_audio(self, name, label=""):
        self.audio_dev, self.audio_dev_label = name, label
        for e in [self.eng] + [pp["eng"] for pp in self.eng.pips.values()]:
            try:
                e.m.audio_device = name
            except Exception:
                pass
        txt = self.win.T("ar_default_dev") if name == "auto" else (label or name)
        self.audio_lbl.setText(f"{txt} · 1←L  2←R")
        self.win.mark_dirty()

    def _to_mark(self, which):
        it = self.eng.cur
        if it is None:
            return
        if which == "in":
            self.eng.seek(float(it.get("in") or 0))
        else:
            t = it.get("out")
            self.eng.seek(float(t) if t else max(0.0, self.eng._pos[1] - 0.05))

    def toggle_fullscreen(self):
        """⛶: the output's window between full screen on its screen and a normal window (as the classic interface)."""
        sw = self.screen_win
        if sw is None:
            if self.screen_idx is None:
                self._big_monitor()
            return
        if sw.windowed:
            sw.windowed = False
            sw.setWindowFlags(Qt.FramelessWindowHint | Qt.Tool | Qt.WindowStaysOnTopHint)
            scs = QGuiApplication.screens()
            sw.place(scs[self.screen_idx] if self.screen_idx is not None and self.screen_idx < len(scs) else scs[0])
        else:
            sw.windowed = True
            g = sw.geometry()
            sw.setWindowFlags(Qt.Window)
            sw.setGeometry(g.x() + g.width() // 6, g.y() + g.height() // 6, g.width() * 2 // 3, g.height() * 2 // 3)
            sw.show()

    def _big_monitor(self):
        w = QWidget(None, Qt.Window)
        w.setWindowTitle(self.name.text())
        lay = QVBoxLayout(w)
        lay.setContentsMargins(0, 0, 0, 0)
        v = VideoView(self.eng, "")
        lay.addWidget(v)
        w.resize(960, 540)
        w.closeEvent = lambda e: (self.eng.views.remove(v) if v in self.eng.views else None, e.accept())
        w.show()
        self._big = w

    def _mute(self, v):
        for e in [self.eng] + [pp["eng"] for pp in self.eng.pips.values()]:
            try:
                e.m.mute = bool(v)
            except Exception:
                pass

    def _xfade(self, *_a):
        self.xfade_ms = self.xms.value() if self.xtype.currentIndex() > 0 else 0

    def _renamed(self):
        self.win.mark_dirty()
        self.win.refresh_rows()

    def toggle_collapse(self):
        self.collapsed = not self.collapsed
        for w in (self.sel_x, self.tools, self.arow, self.fmt, self.chk, self.xrow):
            w.setVisible(not self.collapsed)
        self.arrow.setIcon(mat_icon("keyboard_arrow_right" if self.collapsed else "keyboard_arrow_down",
                                    P.THEMES[self.win.theme]["FG"]))
        self.win._layout_outs()

    def retranslate(self):
        T = self.win.T
        self.view.note = T("mon_title")
        self.arrow.setIcon(mat_icon("keyboard_arrow_right" if self.collapsed else "keyboard_arrow_down",
                                    P.THEMES[self.win.theme]["FG"]))
        self.on_btn.setText(P._ico_split(T("out_off" if self.on_btn.isChecked() else "out_on"))[1])
        self.fill_screens()

    def fill_screens(self):
        scs = QGuiApplication.screens()
        if self.screen_idx is not None and 0 <= self.screen_idx < len(scs):
            g = scs[self.screen_idx].geometry()
            self.screen.setText(self.win.t("screen_n", n=self.screen_idx + 1, w=g.width(), h=g.height()) + "  ▾")
        else:
            self.screen.setText(self.win.T("screen_none") + "  ▾")

    def _screen_menu(self):
        m = QMenu(self)
        a = m.addAction(self.win.T("screen_none"), lambda: self._pick_screen(None))
        a.setCheckable(True)
        a.setChecked(self.screen_idx is None)
        for i, sc in enumerate(QGuiApplication.screens()):
            g = sc.geometry()
            a = m.addAction(self.win.t("screen_n", n=i + 1, w=g.width(), h=g.height()), lambda i=i: self._pick_screen(i))
            a.setCheckable(True)
            a.setChecked(self.screen_idx == i)
        m.exec(self.screen.mapToGlobal(self.screen.rect().bottomLeft()))

    def _pick_screen(self, i):
        self.screen_idx = i
        self.fill_screens()
        self.win.mark_dirty()
        if self.on_btn.isChecked():
            self._toggle_screen(True)

    def _toggle_screen(self, on):
        th = P.THEMES[self.win.theme]
        self.on_btn.setText(P._ico_split(self.win.T("out_off" if on else "out_on"))[1])
        if self.screen_win is not None:
            self.screen_win.close_()
            self.screen_win = None
        scs = QGuiApplication.screens()
        if on and self.screen_idx is not None and 0 <= self.screen_idx < len(scs):
            self.screen_win = ScreenWindow(self.eng, scs[self.screen_idx])
            self.screen_win.setCursor(Qt.ArrowCursor if self.chks[5].isChecked() else Qt.BlankCursor)
        self.dot.setStyleSheet(f"color:{th['RED'] if on else th['GREEN']}; font-size:12pt;")

    def _play_pause(self):
        cur = self.eng.cur
        if cur is None:
            self.win.play_selected_on(self)
        elif cur.get("is_countdown"):
            self.win.cd_toggle(cur)
        else:
            self.eng.toggle_pause()

    def _stop(self):
        self.win.stop_output(self)

    def stopped(self):
        self.title.setText("")
        self.seek.set(0.0, 0.0)
        self.time.setText("00:00 / 00:00")
        self.rem.setText("−00:00")

    def _on_time(self, pos, dur):
        self.seek.set(pos, dur)
        self.time.setText(f"{fmt_t(pos)} / {fmt_t(dur)}")
        self.rem.setText("−" + fmt_t(max(0.0, dur - pos)))
        cur = self.eng.cur                              # the fade out before the end of the file
        if (cur and cur.get("fade_out_on") and not cur.get("repeat") and dur > 0 and not self.eng.fading_out()
                and self.eng.opacity > 0.01):
            fo = float(cur.get("fade_out") or 0) / 1000.0
            if 0 < dur - pos <= fo:
                self.eng.fade(dur - pos, 0.0)

    def _on_state(self, paused, idle):
        th = P.THEMES[self.win.theme]
        n = "play_arrow" if (paused or idle) else "pause"
        self.btns["play"].setIcon(mat_icon(n, P.ICON_COLOR.get(n, th["FG"]), 18))

    def close_(self):
        if self.screen_win is not None:
            self.screen_win.close_()
        try:
            self.eng.views.remove(self.view)
        except ValueError:
            pass
        if self.src is None:
            self.eng.close()


# ---------------------------------------------------------------------------------------------------------------- list
class ItemTable(QTableWidget):
    files_dropped = Signal(list)

    def __init__(self):
        super().__init__(0, len(TCOLS) + 1)
        self.setAcceptDrops(True)
        self.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.setSelectionMode(QAbstractItemView.ExtendedSelection)
        self.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.verticalHeader().setVisible(False)
        self.verticalHeader().setDefaultSectionSize(32)
        self.setIconSize(QSize(22, 22))
        h = self.horizontalHeader()
        h.setStretchLastSection(False)
        h.setHighlightSections(False)
        self.setColumnWidth(0, 58)
        for c, (_cid, w) in enumerate(TCOLS, start=1):
            self.setColumnWidth(c, w)
        self.setShowGrid(False)
        self.setWordWrap(False)
        self.setHorizontalScrollMode(QAbstractItemView.ScrollPerPixel)

    def dragEnterEvent(self, e):
        if e.mimeData().hasUrls():
            e.acceptProposedAction()
        else:
            super().dragEnterEvent(e)

    dragMoveEvent = dragEnterEvent

    def dropEvent(self, e):
        if e.mimeData().hasUrls():
            paths = [u.toLocalFile() for u in e.mimeData().urls() if u.isLocalFile()]
            self.files_dropped.emit(paths)
            e.acceptProposedAction()
        else:
            super().dropEvent(e)


class IconList(QListWidget):
    """The Icons view (and the compact list of Preview / Program)."""
    files_dropped = Signal(list)

    def __init__(self, compact=False):
        super().__init__()
        self.setViewMode(QListView.IconMode)
        self.setMovement(QListView.Static)
        self.setResizeMode(QListView.Adjust)
        self.setWrapping(True)
        self.setUniformItemSizes(True)
        self.setSelectionMode(QAbstractItemView.ExtendedSelection)
        self.setAcceptDrops(True)
        self.setWordWrap(True)
        if compact:                                     # Preview / Program: picture 180x101 in a 196x170 tile
            self.setIconSize(QSize(180, 101))
            self.setGridSize(QSize(200, 160))
            self.setWordWrap(True)
        else:                                           # Icons: picture 128x72 in a 150x128 tile
            self.setIconSize(QSize(128, 72))
            self.setGridSize(QSize(154, 128))
        self.setSpacing(4)

    def dragEnterEvent(self, e):
        if e.mimeData().hasUrls():
            e.acceptProposedAction()

    dragMoveEvent = dragEnterEvent

    def dropEvent(self, e):
        if e.mimeData().hasUrls():
            self.files_dropped.emit([u.toLocalFile() for u in e.mimeData().urls() if u.isLocalFile()])
            e.acceptProposedAction()


class ThumbWorker(QObject):
    ready = Signal(str, str)                          # media path, png path

    def __init__(self):
        super().__init__()
        self.q = queue.Queue()
        self.ff = ""
        exe = "ffmpeg.exe" if sys.platform == "win32" else "ffmpeg"
        for d in P._tool_dirs():
            c = os.path.join(d, exe)
            if os.path.isfile(c):
                self.ff = c
                break
        if not self.ff:
            import shutil
            self.ff = shutil.which("ffmpeg") or ""
        self.cdir = os.path.join(P.app_data_dir(), "player_cache")
        threading.Thread(target=self._run, daemon=True, name="qt-thumbs").start()

    def want(self, path):
        self.q.put(path)

    def _run(self):
        while True:
            path = self.q.get()
            res = None
            try:
                if self.ff and os.path.isfile(path):
                    res = P.ss_thumb(self.ff, path, self.cdir, size=(256, 144))
            except Exception as exc:
                P.diag_log(f"qt thumb {path}: {exc}")
            if res:
                self.ready.emit(path, res)


# ---------------------------------------------------------------------------------------------------------------- show file
NEXT_WORDS = ("none", "prev", "next", "first", "last", "ytnext")
_INTERNAL = {"id", "is_capture", "cap", "is_countdown", "cd", "is_ndi", "is_rtmp", "is_group", "is_slideshow", "ss", "f1", "fl", "wn",
             "sched", "sched_on", "sched_dow", "dur"}


def _num(v, d, lo=None, hi=None):
    if isinstance(v, bool) or not isinstance(v, (int, float)) or v != v:
        return d
    if lo is not None:
        v = max(lo, v)
    if hi is not None:
        v = min(hi, v)
    return v


def item_from_raw(raw, it):
    """An item of a .mmp file (the classic interface's keys) -> the item in memory. Keys the Qt interface does not use stay,
    so a show saved from here keeps them."""
    if not raw.get("path"):
        return None
    cap = raw.get("capture")
    if isinstance(cap, dict) and cap.get("kind") == "output":
        return None
    iid = it["id"]
    it.update({k: v for k, v in raw.items() if k not in ("capture", "countdown", "slideshow")})
    it["id"] = iid
    if raw.get("group_header") is True:
        it["is_group"] = True
    if raw.get("rtmp") is True:
        it["is_rtmp"] = True
    if raw.get("ndi") is True and isinstance(raw.get("ndi_source"), str) and raw["ndi_source"].strip():
        it["is_ndi"] = True
        it["name"] = it.get("name") or raw["ndi_source"]
    c = P.cap_clean(cap)
    if c is not None:
        it["is_capture"], it["cap"] = True, c
    if isinstance(raw.get("countdown"), dict):
        it["is_countdown"], it["cd"] = True, P.cd_clean(raw["countdown"])
        it["cd"]["running"] = False
    if isinstance(raw.get("slideshow"), dict):
        it["is_slideshow"], it["ss"] = True, raw["slideshow"]
    o = raw.get("output")
    it["output"] = o if isinstance(o, int) and not isinstance(o, bool) and o >= 1 else 1
    it["repeat"] = raw.get("repeat") is True
    it["rep_n"] = int(_num(raw.get("rep_n"), 0, 0, 999))
    nx = raw.get("next", "none")
    it["next"] = nx if (nx in NEXT_WORDS or (isinstance(nx, int) and not isinstance(nx, bool))) else "none"
    it["f1"] = raw.get("freeze_first") is True
    it["fl"] = raw.get("freeze_last") is True
    it["wn"] = raw.get("with_next") is True
    it["ms"] = int(_num(raw.get("ms"), 0, 0, 600000))
    it["in"] = float(_num(raw.get("in"), 0.0, 0.0))
    it["out"] = float(_num(raw.get("out"), it["in"] + 0.1, it["in"] + 0.1)) if raw.get("out") is not None else None
    it["aspect"] = raw.get("aspect") if raw.get("aspect") in P.ASPECTS else "fit"
    it["opacity"] = int(_num(raw.get("opacity"), 100, 0, 100))
    it["mute"] = raw.get("mute") is True
    it["sched"] = raw.get("schedule") if isinstance(raw.get("schedule"), str) else "00:00:00"
    it["sched_on"] = raw.get("schedule_on") is True
    it["sched_dow"] = [d for d in (raw.get("schedule_days") or []) if isinstance(d, int) and 0 <= d <= 6]
    it["dur"] = float(_num(raw.get("duration"), 0.0, 0.0, 86400.0))
    if it["repeat"]:                                # (the same rules as the classic interface when a show is opened)
        it["fl"], it["ms"] = False, 0
        if not P.loop_finite(it):
            it["next"] = "none"
    elif it["fl"]:
        it["next"], it["ms"] = "none", 0
    elif it["ms"] > 0 and it["next"] == "none":
        it["next"] = "next"
    elif it["next"] == "none":
        it["ms"] = 0
    return it


def item_to_raw(it, pos):
    raw = {k: v for k, v in it.items() if k not in _INTERNAL and not k.startswith("_")}
    raw["capture"] = it.get("cap") if it.get("is_capture") else None
    raw["countdown"] = ({k: v for k, v in it["cd"].items() if k not in ("running", "acc", "t0") and not k.startswith("_")}
                        if it.get("is_countdown") and it.get("cd") else None)
    raw["slideshow"] = it.get("ss") if it.get("is_slideshow") else None
    raw["ndi"] = bool(it.get("is_ndi"))
    raw["rtmp"] = bool(it.get("is_rtmp"))
    raw["group_header"] = bool(it.get("is_group"))
    nx = it.get("next", "none")
    raw["next"] = nx if nx in NEXT_WORDS else pos.get(nx, "next")
    sm = it.get("sim", "none")
    raw["sim"] = pos.get(sm, "none") if sm not in (None, "none") else "none"
    raw["gid"] = it["id"] if it.get("is_group") else None
    raw["group"] = it.get("group")
    raw["collapsed"] = bool(it.get("collapsed"))
    raw.update({"freeze_first": bool(it.get("f1")), "freeze_last": bool(it.get("fl")), "with_next": bool(it.get("wn")),
                "ms": int(it.get("ms") or 0), "rep_n": int(it.get("rep_n") or 0), "in": float(it.get("in") or 0.0),
                "out": it.get("out"), "aspect": it.get("aspect") or "fit", "opacity": int(it.get("opacity", 100)),
                "mute": bool(it.get("mute")), "schedule": it.get("sched") or "00:00:00", "schedule_on": bool(it.get("sched_on")),
                "schedule_days": list(it.get("sched_dow") or []), "duration": float(it.get("dur") or 0.0)})
    return raw


# ---------------------------------------------------------------------------------------------------------------- Layers / Presets
MIME_ITEM = "application/x-mmp-item"
LY_ROWS = ("main", 1, 2, 3, 4)
LY_COLS = 8
PS_MAX_LAYERS = 4


class SourceList(QListWidget):
    """The inputs on the left of Layers / Presets: one column of 16:9 pictures with the name over the bottom; dragged onto
    the slots."""

    def __init__(self, win):
        super().__init__()
        self.win = win
        self.setViewMode(QListView.IconMode)
        self.setFlow(QListView.TopToBottom)
        self.setWrapping(False)
        self.setMovement(QListView.Static)
        self.setResizeMode(QListView.Adjust)
        self.setDragEnabled(True)
        self.setSelectionMode(QAbstractItemView.SingleSelection)
        self.setSpacing(4)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

    def fill(self, items, picture):
        self.clear()
        w = max(120, self.viewport().width() - 16)
        h = int(w * 9 / 16)
        self.setIconSize(QSize(w, h))
        for k, it in enumerate(items):
            if it.get("is_group"):
                continue
            pm = picture(it, w, h)
            p = QPainter(pm)
            p.fillRect(QRectF(0, h - 16, w, 16), QColor(0, 0, 0, 150))
            p.setPen(QColor("white"))
            f = QFont(P.UI_FONT)
            f.setPointSize(8)
            p.setFont(f)
            p.drawText(QRectF(4, h - 16, w - 8, 16), Qt.AlignLeft | Qt.AlignVCenter, self.win.item_name(it)[:40])
            p.end()
            wi = QListWidgetItem(QIcon(pm), "")
            wi.setData(Qt.UserRole, k)
            wi.setSizeHint(QSize(w + 4, h + 6))
            self.addItem(wi)

    def resizeEvent(self, e):
        super().resizeEvent(e)
        QTimer.singleShot(0, self.win._src_fill)

    def mimeData(self, items):
        from PySide6.QtCore import QMimeData
        md = QMimeData()
        if items:
            md.setData(MIME_ITEM, str(items[0].data(Qt.UserRole)).encode())
        return md

    def mimeTypes(self):
        return [MIME_ITEM]


def dropped_index(e):
    md = e.mimeData()
    if md.hasFormat(MIME_ITEM):
        try:
            return int(bytes(md.data(MIME_ITEM)).decode())
        except ValueError:
            return None
    return None


class LayerGrid(QWidget):
    """One output in the Layers view: the header (number, name, state, Stop all, − Column, + Column) over a grid of clip
    slots: rows Main / PiP 1-4, columns 1..n; ▶ on a column plays the whole column; ■ on a row stops that layer."""
    CW, CH, LW, HH = 132, 84, 86, 26

    def __init__(self, win, o):
        super().__init__()
        self.win, self.o = win, o
        self.setAcceptDrops(True)
        self.setMouseTracking(True)
        v = QVBoxLayout(self)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(0)
        self.head = QFrame()
        self.head.setStyleSheet(f"QFrame {{ border:2px solid {o.color}; }} QLabel, QPushButton {{ border:0; }}")
        hl = QHBoxLayout(self.head)
        hl.setContentsMargins(8, 2, 4, 2)
        self.title = QLabel()
        self.title.setStyleSheet("font-weight:bold; font-size:11pt;")
        hl.addWidget(self.title)
        hl.addStretch(1)
        hl.addWidget(win.kbtn("ly_stop_all", lambda: win.ly_stop_all(o), "smalltext"))
        hl.addWidget(win.ibtn("remove", "smalltext", lambda: win.ly_cols(o, -1), win.T("ly_col")))
        hl.addWidget(win.ibtn("add", "smalltext", lambda: win.ly_cols(o, 1), win.T("ly_col")))
        v.addWidget(self.head)
        self.canvas = QWidget()
        self.canvas.paintEvent = self._paint
        self.canvas.mousePressEvent = self._press
        self.canvas.contextMenuEvent = self._menu
        v.addWidget(self.canvas)
        self.sync()

    def st(self):
        return self.win.ly(self.o)

    def sync(self):
        cols = self.st()["cols"]
        self.canvas.setFixedSize(self.LW + cols * self.CW, self.HH + len(LY_ROWS) * self.CH)
        self.setFixedWidth(self.LW + cols * self.CW)
        vw = self.win.ly_scroll.viewport().width() - 4   # (the header spans what is visible, its buttons at its right end)
        self.head.setFixedWidth(max(300, min(self.LW + cols * self.CW, vw)))
        on = self.o.on_btn.isChecked() or self.o.eng.cur is not None
        self.title.setText(f"{self.o.num}   {self.o.name.text()}" + ("" if on else f"   ({self.win.T('ly_off')})"))
        self.canvas.update()

    def _cell(self, x, y):
        if y < self.HH:
            return ("col", None, (x - self.LW) // self.CW) if x >= self.LW else (None, None, None)
        r = (y - self.HH) // self.CH
        if not (0 <= r < len(LY_ROWS)):
            return (None, None, None)
        if x < self.LW:
            return ("row", r, None)
        return ("cell", r, (x - self.LW) // self.CW)

    def _paint(self, _e):
        win, th = self.win, P.THEMES[self.win.theme]
        p = QPainter(self.canvas)
        p.fillRect(self.canvas.rect(), QColor(th["PANEL"]))
        st = self.st()
        f = QFont(P.UI_FONT)
        f.setPointSize(9)
        f.setBold(True)
        p.setFont(f)
        for c in range(st["cols"]):
            x = self.LW + c * self.CW
            p.fillRect(QRectF(x + 1, 1, self.CW - 2, self.HH - 2), QColor(th["PICKER_BG"]))
            p.setPen(QColor(th["FG"]))
            p.drawText(QRectF(x, 0, self.CW, self.HH), Qt.AlignCenter, f"▶  {c + 1}")
        playing = {"main": self.o.eng.cur}
        playing.update(self.o.eng.pip_items())
        for r, row in enumerate(LY_ROWS):
            y = self.HH + r * self.CH
            p.fillRect(QRectF(1, y + 1, self.LW - 2, self.CH - 2), QColor(th["BG"]))
            p.setPen(QColor(th["FG"]))
            p.drawText(QRectF(10, y + 8, self.LW - 12, 20), Qt.AlignLeft | Qt.AlignVCenter,
                       "Main" if row == "main" else f"PiP {row}")
            p.fillRect(QRectF(10, y + self.CH - 26, 40, 18), QColor(th["PICKER_BG"]))
            p.fillRect(QRectF(26, y + self.CH - 21, 8, 8), QColor(th["FG"]))
            cur = playing.get(row)
            for c in range(st["cols"]):
                x = self.LW + c * self.CW
                cell = QRectF(x + 1, y + 1, self.CW - 2, self.CH - 2)
                p.fillRect(cell, QColor(th["BG"]))
                iid = st["cells"].get(f"{r},{c}")
                it = win.item_by_id(iid)
                if it is not None:
                    pm = win.picture(it, self.CW - 8, self.CH - 24)
                    p.drawPixmap(int(x + 4), int(y + 4), pm)
                    f2 = QFont(P.UI_FONT)
                    f2.setPointSize(8)
                    p.setFont(f2)
                    p.setPen(QColor(th["FG"]))
                    p.drawText(QRectF(x + 4, y + self.CH - 20, self.CW - 8, 16), Qt.AlignLeft | Qt.AlignVCenter,
                               win.item_name(it)[:22])
                    p.setFont(f)
                    if cur is it:
                        p.setPen(QPen(QColor(self.o.color), 3))
                        p.setBrush(Qt.NoBrush)
                        p.drawRect(cell.adjusted(1, 1, -1, -1))
                else:
                    pen = QPen(QColor(th["LINE"]), 1, Qt.DashLine)
                    p.setPen(pen)
                    p.setBrush(Qt.NoBrush)
                    p.drawRect(cell)
                    p.setPen(QColor(th["MUTED"]))
                    f3 = QFont(P.UI_FONT)
                    f3.setPointSize(14)
                    p.setFont(f3)
                    p.drawText(cell, Qt.AlignCenter, "+")
                    p.setFont(f)
        p.end()

    def _press(self, e):
        if e.button() != Qt.LeftButton:
            return
        kind, r, c = self._cell(int(e.position().x()), int(e.position().y()))
        st = self.st()
        if kind == "col" and c is not None and c < st["cols"]:
            self.win.ly_play_col(self.o, c)
        elif kind == "row":
            y = int(e.position().y()) - self.HH - r * self.CH
            if y >= self.CH - 28:
                self.win.ly_stop(self.o, LY_ROWS[r])
        elif kind == "cell" and c < st["cols"]:
            iid = st["cells"].get(f"{r},{c}")
            if iid:
                self.win.ly_play(self.o, LY_ROWS[r], iid)

    def _menu(self, e):
        kind, r, c = self._cell(e.pos().x(), e.pos().y())
        if kind != "cell":
            return
        st = self.st()
        key = f"{r},{c}"
        if key in st["cells"]:
            m = QMenu(self)
            m.addAction("▶  " + self.win.t("play"), lambda: self.win.ly_play(self.o, LY_ROWS[r], st["cells"][key]))
            m.addAction("✕  " + self.win.t("delete"), lambda: (st["cells"].pop(key, None), self.win.mark_dirty(), self.canvas.update()))
            m.exec(e.globalPos())

    def dragEnterEvent(self, e):
        if e.mimeData().hasFormat(MIME_ITEM):
            e.acceptProposedAction()

    def dragMoveEvent(self, e):
        e.acceptProposedAction()

    def dropEvent(self, e):
        k = dropped_index(e)
        pos = self.canvas.mapFrom(self, e.position().toPoint())
        kind, r, c = self._cell(pos.x(), pos.y())
        if k is None or kind != "cell" or not (0 <= k < len(self.win.items)) or c >= self.st()["cols"]:
            return
        self.st()["cells"][f"{r},{c}"] = self.win.items[k]["id"]
        self.win.mark_dirty()
        self.canvas.update()
        e.acceptProposedAction()


class PsBox(QWidget):
    """An output in the Presets view: the header (✓, number, name, ✎) over its PROGRAM (the output itself) or its
    PREVIEW (the state that ENVIAR sends: a picture and up to 4 PiP layers, dragged in, moved and resized here)."""

    def __init__(self, win, o, preview):
        super().__init__()
        self.win, self.o, self.preview = win, o, preview
        self.setAcceptDrops(preview)
        v = QVBoxLayout(self)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(2)
        h = QHBoxLayout()
        h.setSpacing(6)
        self.chk = QCheckBox()
        self.chk.setChecked(win.ps_checked.get(o.num, True))
        self.chk.toggled.connect(lambda v_: win.ps_checked.__setitem__(o.num, bool(v_)))
        h.addWidget(self.chk)
        lb = QLabel(f"{o.num}   {o.name.text()}")
        lb.setStyleSheet(f"color:{o.color}; font-weight:bold; font-size:10pt;")
        h.addWidget(lb)
        ed = win.ibtn("edit", "icon", lambda: o.name.setFocus(), "")
        h.addWidget(ed)
        h.addStretch(1)
        v.addLayout(h)
        self.frame = QFrame()
        self.frame.setStyleSheet(f"QFrame {{ border:2px solid {o.color}; background:black; }}")
        fl = QVBoxLayout(self.frame)
        fl.setContentsMargins(2, 2, 2, 2)
        if preview:
            self.pane = QWidget()
            self.pane.setStyleSheet("background:black; border:0;")
            self.pane.paintEvent = self._paint
            self.pane.mousePressEvent = self._press
            self.pane.mouseMoveEvent = self._move
            self.pane.mouseReleaseEvent = lambda _e: setattr(self, "_drag", None)
            self.pane.contextMenuEvent = self._menu
            self.pane.setMouseTracking(True)
            fl.addWidget(self.pane)
        else:
            self.pane = VideoView(o.eng, win.T("ps_drop_here"))
            fl.addWidget(self.pane)
        self.pane.setMinimumSize(200, 113)
        v.addWidget(self.frame, 1)
        self._drag = None

    def close_(self):
        if isinstance(self.pane, VideoView) and self.pane in self.pane.eng.views:
            self.pane.eng.views.remove(self.pane)

    def state(self):
        return self.win.ps_pv.setdefault(str(self.o.num), {"main": None, "layers": []})

    def _canvas(self):
        W, H = self.pane.width(), self.pane.height()
        w = min(W, H * 16 / 9)
        h = w * 9 / 16
        return QRectF((W - w) / 2, (H - h) / 2, w, h)

    def _lrect(self, l_):
        c = self._canvas()
        x, y, w, h = l_["rect"]
        return QRectF(c.x() + x * c.width(), c.y() + y * c.height(), w * c.width(), h * c.height())

    def _paint(self, _e):
        th = P.THEMES[self.win.theme]
        p = QPainter(self.pane)
        p.fillRect(self.pane.rect(), QColor("black"))
        st = self.state()
        c = self._canvas()
        main = self.win.item_by_id(st.get("main"))
        if main is not None:
            p.drawPixmap(c.toRect(), self.win.picture(main, int(c.width()), int(c.height())))
        for n, l_ in enumerate(st.get("layers") or [], start=1):
            it = self.win.item_by_id(l_["item"])
            if it is None:
                continue
            r = self._lrect(l_)
            p.drawPixmap(r.toRect(), self.win.picture(it, max(8, int(r.width())), max(8, int(r.height()))))
            p.setPen(QPen(QColor(th["ACCENT"]), 1))
            p.setBrush(Qt.NoBrush)
            p.drawRect(r)
            p.fillRect(QRectF(r.right() - 7, r.bottom() - 7, 7, 7), QColor(th["ACCENT"]))
            p.setPen(QColor("white"))
            p.drawText(r.adjusted(4, 2, 0, 0), Qt.AlignLeft | Qt.AlignTop, f"PiP {n}")
        if main is None and not st.get("layers"):
            p.setPen(QColor(th["MUTED"]))
            p.drawText(self.pane.rect(), Qt.AlignCenter, self.win.T("ps_drop_here"))
        p.end()

    def _hit(self, pos):
        st = self.state()
        for k in range(len(st.get("layers") or []) - 1, -1, -1):
            r = self._lrect(st["layers"][k])
            if r.contains(pos):
                corner = pos.x() > r.right() - 10 and pos.y() > r.bottom() - 10
                return k, corner
        return None, False

    def _press(self, e):
        k, corner = self._hit(e.position())
        if k is not None:
            self._drag = (k, corner, e.position(), tuple(self.state()["layers"][k]["rect"]))

    def _move(self, e):
        if self._drag is None:
            k, corner = self._hit(e.position())
            self.pane.setCursor(Qt.SizeFDiagCursor if corner else (Qt.SizeAllCursor if k is not None else Qt.ArrowCursor))
            return
        k, corner, p0, r0 = self._drag
        c = self._canvas()
        dx, dy = (e.position().x() - p0.x()) / c.width(), (e.position().y() - p0.y()) / c.height()
        x, y, w, h = r0
        if corner:
            if e.modifiers() & Qt.ShiftModifier:
                s_ = max(dx / max(w, 1e-3), dy / max(h, 1e-3))
                w, h = w * (1 + s_), h * (1 + s_)
            else:
                w, h = w + dx, h + dy
            w, h = max(0.05, min(1.0 - x, w)), max(0.05, min(1.0 - y, h))
        else:
            x, y = max(0.0, min(1.0 - w, x + dx)), max(0.0, min(1.0 - h, y + dy))
        self.state()["layers"][k]["rect"] = [x, y, w, h]
        self.pane.update()

    def _menu(self, e):
        k, _c = self._hit(e.pos())
        st = self.state()
        m = QMenu(self)
        if k is not None:
            m.addAction("✕  " + self.win.t("delete") + f" (PiP {k + 1})", lambda: (st["layers"].pop(k), self.pane.update()))
        if st.get("main"):
            m.addAction("✕  " + self.win.t("delete") + " (Main)", lambda: (st.__setitem__("main", None), self.pane.update()))
        m.addAction(self.win.T("vc_lay_clear"), lambda: (st.__setitem__("main", None), st.__setitem__("layers", []), self.pane.update()))
        m.exec(e.globalPos())

    def dragEnterEvent(self, e):
        if e.mimeData().hasFormat(MIME_ITEM):
            e.acceptProposedAction()

    def dragMoveEvent(self, e):
        e.acceptProposedAction()

    def dropEvent(self, e):
        k = dropped_index(e)
        if k is None or not (0 <= k < len(self.win.items)):
            return
        iid = self.win.items[k]["id"]
        st = self.state()
        pos = self.pane.mapFrom(self, e.position().toPoint())
        hit, _c = self._hit(QPointF(pos))
        if e.buttons() & Qt.RightButton and hit is not None:
            st["layers"][hit]["item"] = iid             # (right button over an item: replaces it, same place and size)
        elif not st.get("main"):
            st["main"] = iid
        elif len(st.setdefault("layers", [])) < PS_MAX_LAYERS:
            n = len(st["layers"])
            st["layers"].append({"item": iid, "rect": list(P.pip_rect(P.pip_default()[n % 4]))})
        self.pane.update()
        e.acceptProposedAction()


def ps_to_file(presets, pos):
    res = []
    for p in presets:
        outs = {}
        for num, st in (p.get("outs") or {}).items():
            outs[str(num)] = {"main": pos.get(st.get("main")),
                              "layers": [{"item": pos[l_["item"]], "rect": [round(float(v), 5) for v in l_["rect"]]}
                                         for l_ in st.get("layers") or [] if l_["item"] in pos]}
        res.append({"name": p.get("name") or "", "outs": outs})
    return res


def ps_from_file(raw, items):
    res = []
    if not isinstance(raw, list):
        return res

    def ref(v):
        return items[v - 1]["id"] if isinstance(v, int) and not isinstance(v, bool) and 1 <= v <= len(items) else None
    for p in raw:
        if not isinstance(p, dict):
            continue
        outs = {}
        for num, st in (p.get("outs") or {}).items():
            if not isinstance(st, dict):
                continue
            lay = []
            for l_ in st.get("layers") or []:
                try:
                    r = [max(0.0, min(1.0, float(v))) for v in l_["rect"]][:4]
                except (TypeError, ValueError, KeyError):
                    continue
                if len(r) == 4 and ref(l_.get("item")):
                    lay.append({"item": ref(l_.get("item")), "rect": r})
            outs[str(num)] = {"main": ref(st.get("main")), "layers": lay[:PS_MAX_LAYERS]}
        res.append({"name": str(p.get("name") or "")[:60], "outs": outs})
    return res


def ly_to_file(data, pos):
    res = {}
    for num, st in (data or {}).items():
        cells = {k: pos[v] for k, v in (st.get("cells") or {}).items() if v in pos}
        res[str(num)] = {"cols": int(st.get("cols") or LY_COLS), "cells": cells}
    return res


def ly_from_file(raw, items):
    import re
    res = {}
    if not isinstance(raw, dict):
        return res
    for num, st in raw.items():
        if not isinstance(st, dict):
            continue
        cols = st.get("cols")
        cols = max(1, min(64, int(cols))) if isinstance(cols, int) and not isinstance(cols, bool) else LY_COLS
        cells = {}
        for k, v in (st.get("cells") or {}).items():
            if (isinstance(k, str) and re.fullmatch(r"[0-4],\d{1,2}", k) and isinstance(v, int) and not isinstance(v, bool)
                    and 1 <= v <= len(items)):
                cells[k] = items[v - 1]["id"]
        res[str(num)] = {"cols": cols, "cells": cells}
    return res


# ---------------------------------------------------------------------------------------------------------------- live inputs
def find_ffmpeg():
    exe = "ffmpeg.exe" if sys.platform == "win32" else "ffmpeg"
    for d in P._tool_dirs():
        c = os.path.join(d, exe)
        if os.path.isfile(c):
            return c
    import shutil
    return shutil.which("ffmpeg") or ""


def is_live_item(it):
    return bool(it.get("is_capture") or it.get("is_ndi") or it.get("is_rtmp"))


class Feeds(QObject):
    """The live inputs (ISF, screen / window, cameras through ffmpeg, streams, NDI, RTMP): the engine's own readers (the same
    classes as the classic interface), started while something shows them; each output's player reads its local copy."""
    changed = Signal(str)                             # item id (from the readers' threads -> GUI thread)

    def __init__(self):
        super().__init__()
        self.ls = {}

    def start(self, it):
        iid = it["id"]
        if iid in self.ls:
            return self.ls[iid]
        ff = find_ffmpeg()
        notify = lambda _l, i=iid: self.changed.emit(i)
        listener = None
        try:
            if it.get("is_ndi"):
                if P.NDI.available and ff:
                    listener = P.NdiReceiver(ff, it["ndi_source"], it.get("ndi_low_bw"), P.free_udp_ports(P.UDP_PORTS), notify)
            elif it.get("is_rtmp"):
                if ff:
                    listener = P.RtmpListener(ff, it["name"], it["rtmp_port"], P.free_udp_ports(P.UDP_PORTS), notify)
            elif it.get("is_capture"):
                cap = P.cap_clean(it.get("cap"))
                if cap is None:
                    return None
                k = cap["kind"]
                if k == "isf":
                    listener = P.IsfSource(cap, notify)
                elif k in ("screen", "window") and P.IS_WIN and P.np is not None and not cap.get("ffmpeg"):
                    listener = P.ScreenGrabSource(cap, notify)
                elif k == "stream" and ff:
                    listener = P.StreamSource(ff, cap["url"], P.free_udp_ports(P.UDP_PORTS), notify)
                elif k in ("video", "audio", "screen", "window") and ff:
                    listener = P.CaptureSource(ff, cap, P.free_udp_ports(P.UDP_PORTS), notify)
        except Exception as exc:
            P.diag_log(f"qt feed {it.get('name')}: {exc}")
            listener = None
        if listener is None:
            return None
        self.ls[iid] = listener
        listener.start()
        return listener

    def live(self, it):
        ls = self.ls.get(it.get("id"))
        return ls is not None and ls.state == "live"

    def load(self, eng, it, slot=0, audio=True):
        """The input's local copy on a player (slot 0: output, 2: preview)."""
        ls = self.ls.get(it.get("id"))
        if ls is None or ls.state != "live":
            return False
        eng.live_gen = getattr(ls, "gen", 0)
        if getattr(ls, "mf", False):
            w_, h_ = (getattr(ls, "w", 0) or getattr(ls, "W", 1280)), (getattr(ls, "h", 0) or getattr(ls, "H", 720))
            port = ls.full_port
            opts = ["demuxer=rawvideo", f"demuxer-rawvideo-w={w_}", f"demuxer-rawvideo-h={h_}",
                    "demuxer-rawvideo-mp-format=yuv420p", f"demuxer-rawvideo-fps={float(getattr(ls, 'fps', 30) or 30):g}",
                    "untimed=yes", "cache=no", "demuxer-readahead-secs=0", "framedrop=no", "hwdec=no"]
            eng.play(f"tcp://127.0.0.1:{port}", opts=",".join(opts))
            return True
        port = ls.udp_ports[min(slot, len(ls.udp_ports) - 1)]
        url = f"udp://127.0.0.1:{port}?{P.udp_q(it)}"
        lo = []
        if it.get("is_ndi") and it.get("ndi_lowlat"):
            lo = ["cache=no", "demuxer-readahead-secs=0", "untimed=yes", "video-latency-hacks=yes", "vd-lavc-threads=1",
                  "demuxer-lavf-probesize=32768", "demuxer-lavf-analyzeduration=0", "demuxer-lavf-o=fflags=nobuffer",
                  "audio-buffer=0.05", "framedrop=no"]
        elif getattr(ls, "mjpeg", False):
            cap = it.get("cap") or {}
            lavf = f"framerate={int(cap.get('fps') or 30)}"
            lo = [f"demuxer-lavf-o=%{len(lavf)}%{lavf}", "untimed=yes", "cache=no", "demuxer-readahead-secs=0",
                  "vd-lavc-threads=1", "demuxer-lavf-probesize=32768", "demuxer-lavf-analyzeduration=0", "framedrop=no"]
        eng.play(url, opts=",".join(lo))
        return True

    def gc(self, keep_ids):
        for iid in [i for i in self.ls if i not in keep_ids]:
            try:
                self.ls.pop(iid).stop()
            except Exception:
                pass

    def stop_all(self):
        self.gc(set())


def waiting_picture(text, sub=""):
    img = QImage(1280, 720, QImage.Format_RGB32)
    img.fill(QColor("#101318"))
    p = QPainter(img)
    f = QFont(P.UI_FONT)
    f.setPixelSize(44)
    p.setFont(f)
    p.setPen(QColor("#e8eaed"))
    p.drawText(QRectF(0, 260, 1280, 80), Qt.AlignCenter, text)
    f.setPixelSize(26)
    p.setFont(f)
    p.setPen(QColor("#8b919c"))
    p.drawText(QRectF(40, 350, 1200, 120), Qt.AlignHCenter | Qt.AlignTop | Qt.TextWordWrap, sub)
    p.end()
    return img


# ---------------------------------------------------------------------------------------------------------------- window
class MainWindow(QMainWindow):
    api_kick = Signal()

    def __init__(self, show=None):
        super().__init__()
        self._api_q = queue.Queue()
        self._api_state = {}
        self.api_kick.connect(self._api_run, Qt.QueuedConnection)
        cfg = load_cfg()
        self.lang = cfg.get("lang") if cfg.get("lang") in QS else "pt"
        self.theme = cfg.get("theme") if cfg.get("theme") in P.THEMES else "dark"
        self.items, self.outs = [], []
        self.show_path, self.dirty = None, False
        self._id = 0
        self._thumbs = {}
        self.tw = ThumbWorker()
        self.tw.ready.connect(self._thumb_ready)
        self.feeds = Feeds()
        self.feeds.changed.connect(self._feed_changed)
        self.pv_item = None
        self.ly_data, self.presets, self.ps_pv, self.ps_checked = {}, [], {}, {}
        self.shuffle, self.kb_locked, self.mv = False, False, None
        self.shuffle_cfg, self.history, self.played = {}, [], set()
        self.resize(1320, 780)
        self.setMinimumSize(1200, 720)
        self._build()
        self.apply_theme()
        self.retranslate()
        start = show or cfg.get("qt_last_show") or ""
        if start and os.path.isfile(start):
            self.open_show(start)
        else:
            self.add_output()
        self.status(self.t("phase"))
        self._res = QTimer(self)
        self._res.timeout.connect(self._res_tick)
        self._res.start(1000)
        g = cfg.get("qt_geom")
        if isinstance(g, str) and g:
            try:
                from PySide6.QtCore import QByteArray
                self.restoreGeometry(QByteArray.fromHex(g.encode("ascii")))
            except Exception:
                pass
        self.start_api()
        self._snap = QTimer(self)
        self._snap.timeout.connect(self._api_snapshot)
        self._snap.start(250)

    # ---- text
    def t(self, key, **kw):
        s = QS.get(self.lang, QS["pt"]).get(key) or QS["pt"].get(key, key)
        return s.format(**kw) if kw else s

    def status(self, msg):
        """(The classic interface has no status bar: a short note over the bottom-left corner, gone after a few seconds.)"""
        lb = getattr(self, "_toast", None)
        if lb is None:
            lb = self._toast = QLabel(self)
            lb.setStyleSheet(f"background:{P.THEMES[self.theme]['PANEL']}; color:{P.THEMES[self.theme]['FG']};"
                             f" border:1px solid {P.THEMES[self.theme]['LINE']}; padding:4px 10px;")
            self._toast_t = QTimer(self)
            self._toast_t.setSingleShot(True)
            self._toast_t.timeout.connect(lb.hide)
        lb.setText(str(msg))
        lb.adjustSize()
        lb.move(12, self.height() - lb.height() - 12)
        lb.raise_()
        lb.show()
        self._toast_t.start(4000)

    # ---- the classic interface's texts and buttons
    def T(self, key):
        v = P.STR.get(self.lang, P.STR["pt"]).get(key) or P.STR["pt"].get(key) or key
        return v

    def _decorate(self, b, text, kind):
        th = P.THEMES[self.theme]
        ic, rest = P._ico_split(text)
        b.setText(rest if ic else text)
        if ic:
            col = "white" if kind in ("accent", "green", "red", "tab") else P.ICON_COLOR.get(ic, th["FG"])
            b.setIcon(mat_icon(ic, col, 18 if kind == "small" else 16))
        return b

    def kbtn(self, key, slot, kind="", tip=None):
        """A button with the classic interface's text for `key` (its icon from the leading symbol / the key)."""
        b = QPushButton()
        if kind:
            b.setProperty("kind", kind)
        self._decorate(b, self.T(key), kind)
        self._tx.append((b, key, kind))
        if kind in ("", "accent", "green", "red"):         # (ttk buttons are at least 11 characters wide)
            fm = b.fontMetrics()
            b.setMinimumWidth(fm.horizontalAdvance("0") * 11 + (20 if not b.icon().isNull() else 0) +
                              (24 if kind in ("accent", "green", "red") else 16))
        if slot:
            b.clicked.connect(slot)
        if tip:
            b.setToolTip(self.T(tip))
        b.setFocusPolicy(Qt.NoFocus)
        return b

    def ibtn(self, icon, kind, slot, text=None):
        th = P.THEMES[self.theme]
        b = QPushButton(text or "")
        b.setProperty("kind", kind)
        if icon:
            col = "white" if kind in ("accent", "green", "red") else P.ICON_COLOR.get(icon, th["FG"])
            b.setIcon(mat_icon(icon, col, 18 if kind == "small" else 16))
        if slot:
            b.clicked.connect(slot)
        b.setFocusPolicy(Qt.NoFocus)
        return b

    def lbl(self, key, kind=""):
        lb = QLabel(self.T(key))
        if kind:
            lb.setProperty("kind", kind)
        self._tx.append((lb, key, None))
        return lb

    def todo(self, *_a):
        self.status(self.t("todo"))

    def _flag(self, lang):
        pm = QPixmap(20, 14)
        p = QPainter(pm)
        if lang == "pt":
            p.fillRect(0, 0, 8, 14, QColor("#046a38"))
            p.fillRect(8, 0, 12, 14, QColor("#da291c"))
            p.setBrush(QColor("#ffe900"))
            p.setPen(Qt.NoPen)
            p.drawEllipse(QRectF(4.5, 3.5, 7, 7))
        else:
            p.fillRect(0, 0, 20, 14, QColor("#012169"))
            p.setPen(QPen(QColor("white"), 3))
            p.drawLine(0, 0, 20, 14)
            p.drawLine(20, 0, 0, 14)
            p.setPen(QPen(QColor("#c8102e"), 1))
            p.drawLine(0, 0, 20, 14)
            p.drawLine(20, 0, 0, 14)
            p.fillRect(8, 0, 4, 14, QColor("white"))
            p.fillRect(0, 5, 20, 4, QColor("white"))
            p.fillRect(9, 0, 2, 14, QColor("#c8102e"))
            p.fillRect(0, 6, 20, 2, QColor("#c8102e"))
        p.end()
        return QIcon(pm)

    # ---- build: the same areas, in the same places, as the classic interface
    def _build(self):
        self._tx = []
        self.acts = {}
        for key, fn, sc in (("new", self.new_show, "Ctrl+N"), ("open", self.ask_open, "Ctrl+O"), ("save", self.save_show, "Ctrl+S"),
                            ("save_as", self.ask_save_as, "Ctrl+Shift+S"), ("import", self.ask_import, "Ctrl+I"),
                            ("blackout", self.blackout, "Ctrl+B"), ("mute_all", self.mute_all, "Ctrl+M")):
            a = QAction(self)
            if key in ("blackout", "mute_all"):
                a.setCheckable(True)
                a.toggled.connect(fn)
            else:
                a.triggered.connect(fn)
            self.addAction(a)
            self.acts[key] = a
        root = QWidget()
        rl = QVBoxLayout(root)
        rl.setContentsMargins(0, 0, 0, 0)
        rl.setSpacing(0)
        self.setCentralWidget(root)
        # top bar: Sync · Accounts | … Open · Save ▾ | Shortcuts · Lock keyboard | theme · language · Web | Companion
        top = QWidget()
        top.setObjectName("panel")
        tl = QHBoxLayout(top)
        tl.setContentsMargins(10, 6, 10, 6)
        tl.setSpacing(4)
        tl.addWidget(self.kbtn("btn_sync", self.todo, "smalltext"))
        tl.addWidget(self.kbtn("btn_logins", self.todo, "smalltext"))
        tl.addWidget(vsep())
        tl.addStretch(1)
        tl.addWidget(self.kbtn("pl_open", self.ask_open))
        self.save_btn = self.kbtn("pl_save_menu", self._save_menu)
        tl.addWidget(self.save_btn)
        tl.addWidget(vsep())
        tl.addWidget(self.kbtn("btn_shortcuts", self.show_shortcuts))
        self.lock_btn = self.kbtn("btn_lock_kb", self.toggle_lock)
        tl.addWidget(self.lock_btn)
        tl.addWidget(vsep())
        self.theme_btn = QPushButton()
        self.theme_btn.clicked.connect(self.toggle_theme)
        tl.addWidget(self.theme_btn)
        self.lang_btn = QPushButton()
        self.lang_btn.clicked.connect(self._lang_menu)
        tl.addWidget(self.lang_btn)
        self.web_lbl = QLabel("○ Web")
        tl.addWidget(self.web_lbl)
        tl.addWidget(vsep())
        self.api_lbl = QLabel("○ Companion")
        tl.addWidget(self.api_lbl)
        rl.addWidget(top)
        # body: [list / preview] | outputs
        self.hsplit = QSplitter(Qt.Horizontal)
        self.hsplit.setHandleWidth(6)
        rl.addWidget(self.hsplit, 1)
        self.vsplit = QSplitter(Qt.Vertical)
        self.vsplit.setHandleWidth(6)
        self.hsplit.addWidget(self.vsplit)
        mid = QWidget()
        ml = QVBoxLayout(mid)
        ml.setContentsMargins(8, 6, 8, 0)
        ml.setSpacing(4)
        barw = QWidget()
        bar = FlowLayout(barw, 4, 4)
        self.import_btn = self.kbtn("btn_import", self._import_menu)
        self.view_btn = QPushButton()
        self.view_btn.clicked.connect(self._view_menu)
        self.pp_extra = [self.kbtn("add_output", lambda: self.add_output(), "green")]
        self.group_btn = self.kbtn("btn_group", self.add_group)
        self.up_btn = self.ibtn("arrow_upward", "", lambda: self.move_selected(-1), "   ")
        self.down_btn = self.ibtn("arrow_downward", "", lambda: self.move_selected(1), "   ")
        for w in [self.import_btn, self.group_btn, self.view_btn,
                  self.kbtn("btn_audio_routing", self.todo), self.kbtn("btn_pip", self.pip_settings), self.kbtn("btn_triggers", self.todo),
                  self.kbtn("btn_vcall_opts", self.todo), self.up_btn, self.down_btn, self.kbtn("btn_about", self._about)] \
                + self.pp_extra:
            bar.addWidget(w)
        ml.addWidget(barw)
        self.pp_bar2 = QWidget()
        b2 = FlowLayout(self.pp_bar2, 4, 4)
        for w in (self.kbtn("identify", self.identify, "accent"), self.kbtn("btn_multiview", self.multiview, "accent"),
                  self.kbtn("btn_composite", self.todo, "accent")):
            b2.addWidget(w)
        self.pp_decks = QCheckBox(self.T("opt_engine"))
        self.pp_decks.setChecked(True)
        b2.addWidget(self.pp_decks)
        ml.addWidget(self.pp_bar2)
        self.pp_hint = QLabel(self.T("pp_hint"))
        self.pp_hint.setProperty("kind", "hint")
        ml.addWidget(self.pp_hint)
        self.view_cb = QComboBox()                      # (the view, kept as a list: the «Vista ▾» button shows its menu)
        self.view_cb.hide()
        self.stack = QStackedWidget()
        self.table = ItemTable()
        self.table.files_dropped.connect(self.add_files)
        self.table.cellDoubleClicked.connect(lambda r, _c: self.play_row(r))
        self.table.cellClicked.connect(self._cell_clicked)
        self.table.currentCellChanged.connect(lambda r, *_a: self._select(r))
        self.stack.addWidget(self.table)
        self.icons = IconList()
        self.icons.files_dropped.connect(self.add_files)
        self.icons.itemDoubleClicked.connect(lambda w: self.play_row(self.icons.row(w)))
        self.icons.currentRowChanged.connect(self._select)
        self.stack.addWidget(self.icons)
        self.stack.addWidget(self._build_pp())
        self.stack.addWidget(self._ps_build_page())
        self.stack.addWidget(self._ly_build_page())
        ml.addWidget(self.stack, 1)
        self.vsplit.addWidget(mid)
        # under the list: Shuffle · Blackout, the selected item's preview, its progress bar and buttons
        self.lower = QWidget()
        lw = QVBoxLayout(self.lower)
        lw.setContentsMargins(8, 4, 8, 2)
        lw.setSpacing(2)
        r1 = QHBoxLayout()
        r1.setSpacing(12)
        self.shuffle_btn = self.kbtn("opt_shuffle", self.toggle_shuffle)
        r1.addWidget(self.shuffle_btn)
        self.black_cb = QCheckBox()
        self._decorate_check(self.black_cb, "opt_blackout")
        self.black_cb.toggled.connect(self.blackout)
        r1.addWidget(self.black_cb)
        r1.addStretch(1)
        lw.addLayout(r1)
        lw.addSpacing(10)
        pr = QHBoxLayout()
        pr.setSpacing(8)
        self.ip_eng = OutputEngine(muted=True)
        self.ip_view = VideoView(self.ip_eng, self.T("ip_placeholder"))
        self.ip_view.setFixedSize(200, 112)
        pr.addWidget(self.ip_view, 0, Qt.AlignTop)
        ic = QVBoxLayout()
        ic.setSpacing(2)
        self.trecho_lbl = QLabel("")
        self.trecho_lbl.setProperty("kind", "trecho")
        ic.addWidget(self.trecho_lbl)
        self.info_lbl = QLabel(self.T("info_select"))
        self.info_lbl.setProperty("kind", "info")
        self.info_lbl.setWordWrap(True)
        self._tx.append((self.info_lbl, "info_select", None))
        ic.addWidget(self.info_lbl)
        ic.addStretch(1)
        pr.addLayout(ic, 1)
        lw.addLayout(pr)
        self.ip_tl = Timeline()
        self.ip_tl.seek.connect(lambda t: self.ip_eng.seek(t))
        lw.addWidget(self.ip_tl)
        self.ip_time = QLabel("0:00.000 / 0:00.000")
        self.ip_time.setProperty("kind", "mono")
        self.ip_time.setAlignment(Qt.AlignCenter)
        lw.addWidget(self.ip_time)
        trw = QWidget()
        tr = FlowLayout(trw, 2, 2)
        self.ip_play_btn = self.ibtn("play_arrow", "small", self._ip_toggle)
        for w in (self.ibtn("keyboard_tab_rtl", "small", lambda: self.ip_eng.seek(float(self._ip_it().get("in") or 0))),
                  self.ibtn("chevron_left", "small", lambda: self._ip_cmd("frame-back-step")), self.ip_play_btn,
                  self.ibtn("stop", "small", self._ip_stop), self.ibtn("chevron_right", "small", lambda: self._ip_cmd("frame-step")),
                  self.ibtn("keyboard_tab", "small", lambda: self.ip_eng.seek(float(self._ip_it().get("out") or self.ip_eng._pos[1]))),
                  self.kbtn("btn_mark_in", self.mark_in, "small"), self.kbtn("btn_mark_out", self.mark_out, "small"),
                  self.kbtn("btn_marks_clear", self.clear_marks, "small"), self.kbtn("ipa_btn", self._ip_audio, "small")):
            tr.addWidget(w)
        lw.addWidget(trw)
        self.ip_eng.timepos.connect(self._ip_time_upd)
        self.ip_eng.state.connect(lambda paused, idle: self.ip_play_btn.setIcon(
            mat_icon("play_arrow" if (paused or idle) else "pause", P.ICON_COLOR["play_arrow" if (paused or idle) else "pause"], 18)))
        self.vsplit.addWidget(self.lower)
        self.vsplit.setStretchFactor(0, 1)
        self.vsplit.setStretchFactor(1, 0)
        # outputs: Add Output · Identify · Multiview · Composite · 2 decks, the resources, the cards, Play / Stop
        self.out_panel = QWidget()
        self.out_panel.setObjectName("panel")
        ol = self._ol = QVBoxLayout(self.out_panel)
        ol.setContentsMargins(8, 6, 8, 6)
        ol.setSpacing(6)
        hw = QWidget()
        hw.setObjectName("panel")
        hb = FlowLayout(hw, 4, 4)
        for w in (self.kbtn("add_output", lambda: self.add_output(), "green"), self.kbtn("identify", self.identify, "accent"),
                  self.kbtn("btn_multiview", self.multiview, "accent"), self.kbtn("btn_composite", self.todo, "accent")):
            hb.addWidget(w)
        self.decks = QCheckBox(self.T("opt_engine"))
        self.decks.setChecked(True)
        hb.addWidget(self.decks)
        ol.addWidget(hw)
        rw = QWidget()
        rw.setObjectName("panel")
        rb = FlowLayout(rw, 10, 2, center=True)
        self.res_lbls = {}
        for k in ("cpu", "gpu", "ram", "net", "disk"):
            lb = QLabel(self.T("res_" + k) + " —")
            lb.setProperty("kind", "hint")
            rb.addWidget(lb)
            self.res_lbls[k] = lb
        ol.addWidget(rw)
        self.res_lbl = QLabel()                         # (older code: the status bar's text)
        right = QScrollArea()
        right.setObjectName("panel")
        right.setWidgetResizable(True)
        right.viewport().installEventFilter(self)
        self.out_scroll = right
        self._cols = 0
        self.out_box = QWidget()
        self.out_box.setObjectName("panel")
        self.out_grid = QGridLayout(self.out_box)
        self.out_grid.setContentsMargins(0, 0, 0, 0)
        self.out_grid.setSpacing(6)
        right.setWidget(self.out_box)
        ol.addWidget(right, 1)
        ft = QHBoxLayout()
        ft.addStretch(1)
        ft.addWidget(self.kbtn("btn_play", self.play_all, "green"))
        ft.addSpacing(6)
        ft.addWidget(self.kbtn("btn_stop", self.stop_all, "red"))
        ft.addStretch(1)
        ol.addLayout(ft)
        self.hsplit.addWidget(self.out_panel)
        self.ps_right = self._ps_build_right()
        self.ps_right.setMinimumWidth(320)
        self.hsplit.addWidget(self.ps_right)
        self.ps_right.hide()
        self.hsplit.setStretchFactor(0, 1)
        self.hsplit.setStretchFactor(1, 0)
        self.hsplit.setStretchFactor(2, 0)
        self.hsplit.setSizes([970, 470])
        self.vsplit.setSizes([440, 305])
        self.hint = QLabel()                            # (older code)
        self.sel = -1
        for w in (self.table, self.icons, self.pv_list):
            w.setContextMenuPolicy(Qt.CustomContextMenu)
            w.customContextMenuRequested.connect(lambda pos, w=w: self._menu(w, pos))
        self._sc_objs = []
        self.bind_shortcuts()
        self.statusBar().hide()

    def _decorate_check(self, cb, key):
        th = P.THEMES[self.theme]
        ic, rest = P._ico_split(self.T(key))
        cb.setText(rest if ic else self.T(key))
        if ic:
            cb.setIcon(mat_icon(ic, P.ICON_COLOR.get(ic, th["FG"])))
        self._tx.append((cb, key, "check"))

    def _build_pp(self):
        """Preview / Program: PREVIEW | the PROGRAM output's controls | PROGRAM | the other outputs; the items as tiles."""
        th = P.THEMES[self.theme]
        page = QWidget()
        pl = QVBoxLayout(page)
        pl.setContentsMargins(0, 0, 0, 0)
        pl.setSpacing(6)
        row = QHBoxLayout()
        row.setSpacing(8)
        pv = QVBoxLayout()
        pv.setSpacing(0)
        h = QLabel("PREVIEW")
        h.setStyleSheet(f"background:#2a8a3a; color:white; font-weight:bold; font-size:10pt; padding:2px 8px;")
        pv.addWidget(h)
        self.pv_eng = OutputEngine(muted=True)
        self.pv_view = VideoView(self.pv_eng, "Preview")
        self.pv_view.setFixedSize(125, 70)
        pv.addSpacing(4)
        pv.addWidget(self.pv_view, 0, Qt.AlignHCenter)
        self.pv_tl = Timeline()
        self.pv_tl.seek.connect(lambda t: self.pv_eng.seek(t))
        self.pv_eng.timepos.connect(lambda p_, d_: self.pv_tl.set(p_, d_))
        pv.addSpacing(20)
        pv.addWidget(self.pv_tl)
        pb = QHBoxLayout()
        pb.addStretch(1)
        for ic, fn in (("chevron_left", lambda: self._pv_step(-1)), ("play_arrow", lambda: self.pv_eng.toggle_pause()),
                       ("stop", lambda: self.pv_eng.stop()), ("chevron_right", lambda: self._pv_step(1))):
            pb.addWidget(self.ibtn(ic, "small", fn))
        pb.addStretch(1)
        self.take_btn = QPushButton("CUT ▶")
        self.take_btn.setProperty("kind", "cut")
        self.take_btn.clicked.connect(self.take)
        pb.addWidget(self.take_btn)
        pv.addLayout(pb)
        self.pv_name = QLabel("")
        self.pv_name.setProperty("kind", "hint")
        pv.addWidget(self.pv_name)
        pv.addStretch(1)
        row.addLayout(pv, 3)
        # the PROGRAM output's controls
        cw = QWidget()
        cw.setObjectName("panel")
        cw.setFixedWidth(250)
        cl = QVBoxLayout(cw)
        cl.setContentsMargins(6, 6, 6, 6)
        cl.setSpacing(6)
        r0 = QHBoxLayout()
        r0.addWidget(self.lbl("pp_program_is", "hint"))
        self.pg_pick = QComboBox()
        self.pg_pick.currentIndexChanged.connect(self._pg_changed)
        r0.addWidget(self.pg_pick, 1)
        cl.addLayout(r0)
        r1 = QHBoxLayout()
        self.pg_swatch = QLabel()
        self.pg_swatch.setFixedSize(20, 22)
        r1.addWidget(self.pg_swatch)
        r1.addWidget(self.lbl("pp_on_lbl", "hint"))
        self.pg_on = self.kbtn("out_on", lambda: self._pg_card() and self._pg_card().on_btn.toggle(), "accent")
        r1.addWidget(self.pg_on)
        cl.addLayout(r1)
        self.pg_screen = QPushButton()
        self.pg_screen.setProperty("kind", "picker")
        self.pg_screen.clicked.connect(lambda: self._pg_card() and self._pg_card()._screen_menu())
        cl.addWidget(self.pg_screen)
        r2 = QHBoxLayout()
        r2.addWidget(self.ibtn("transform", "icon", self.todo, "Transform"))
        r2.addWidget(self.ibtn("palette", "icon", self.todo, "DMX"))
        r2.addWidget(self.ibtn("view_quilt", "icon", self.todo, "Test"))
        cl.addLayout(r2)
        cl.addWidget(self.lbl("out_vol_lbl", "hint"))
        r3 = QHBoxLayout()
        self.pg_vol = QSlider(Qt.Horizontal)
        self.pg_vol.setRange(0, 100)
        self.pg_vol.valueChanged.connect(lambda v: self._pg_card() and self._pg_card().vol.setValue(v))
        r3.addWidget(self.pg_vol, 1)
        self.pg_vol_lbl = QLabel("80")
        r3.addWidget(self.pg_vol_lbl)
        self.pg_vol.valueChanged.connect(lambda v: self.pg_vol_lbl.setText(str(v)))
        cl.addLayout(r3)
        r4 = QHBoxLayout()
        r4.addWidget(self.kbtn("btn_play", lambda: self._pg_card() and self._pg_card()._play_pause(), "green"))
        r4.addWidget(self.kbtn("btn_stop", lambda: self._pg_card() and self._pg_card()._stop(), "red"))
        cl.addLayout(r4)
        cl.addStretch(1)
        row.addWidget(cw, 0, Qt.AlignTop)
        # PROGRAM
        pg = QVBoxLayout()
        pg.setSpacing(0)
        hh = QHBoxLayout()
        hh.setSpacing(0)
        h2 = QLabel("PROGRAM")
        h2.setStyleSheet(f"background:{th['RED']}; color:white; font-weight:bold; font-size:10pt; padding:2px 8px;")
        hh.addWidget(h2, 1)
        self.pg_name = QLabel("")
        self.pg_name.setAlignment(Qt.AlignCenter)
        self.pg_name.setMinimumWidth(160)
        self.pg_name.setStyleSheet(f"background:{th['PANEL']}; border:2px solid {th['RED']}; padding:1px 6px;")
        hh.addWidget(self.pg_name)
        pg.addLayout(hh)
        self.pg_eng_dummy = None
        self.pg_view = VideoView(self.ip_eng if False else self.pv_eng, "")
        self.pv_eng.views.remove(self.pg_view)
        self.pg_view.setFixedSize(112, 63)
        pg.addSpacing(4)
        pg.addWidget(self.pg_view, 0, Qt.AlignHCenter)
        self.pg_tl = Timeline()
        self.pg_tl.seek.connect(lambda t: self._pg_card() and self._pg_card().eng.seek(t))
        pg.addSpacing(27)
        pg.addWidget(self.pg_tl)
        tt = QHBoxLayout()
        tt.addStretch(1)
        self.pg_time = QLabel("00:00 / 00:00")
        self.pg_time.setProperty("kind", "time")
        tt.addWidget(self.pg_time)
        tt.addSpacing(10)
        self.pg_rem = QLabel("−00:00")
        self.pg_rem.setProperty("kind", "rem")
        tt.addWidget(self.pg_rem)
        tt.addStretch(1)
        pg.addLayout(tt)
        gb = QHBoxLayout()
        gb.addStretch(1)
        for ic, fn in (("skip_previous", lambda: self._pg_card() and self.step(self._pg_card(), -1)),
                       ("play_arrow", lambda: self._pg_card() and self._pg_card()._play_pause()),
                       ("stop", lambda: self._pg_card() and self._pg_card()._stop()),
                       ("skip_next", lambda: self._pg_card() and self.step(self._pg_card(), 1)),
                       ("fullscreen", self.todo)):
            gb.addWidget(self.ibtn(ic, "small", fn))
        gb.addStretch(1)
        pg.addLayout(gb)
        pg.addStretch(1)
        row.addLayout(pg, 3)
        ot = QVBoxLayout()
        ot.addWidget(self.lbl("pp_outputs", "hint"))
        self.pg_others = QVBoxLayout()
        ot.addLayout(self.pg_others)
        ot.addStretch(1)
        ow = QWidget()
        ow.setFixedWidth(165)
        ow.setLayout(ot)
        row.addWidget(ow)
        pl.addLayout(row)
        tabs = QHBoxLayout()
        tabs.addWidget(self.kbtn("btn_group", self.todo))
        self.pp_all = QPushButton()
        self.pp_all.setProperty("kind", "tab")
        tabs.addWidget(self.pp_all)
        tabs.addStretch(1)
        pl.addLayout(tabs)
        self.pv_list = IconList(compact=True)
        self.pv_list.files_dropped.connect(self.add_files)
        self.pv_list.currentRowChanged.connect(self._select)
        self.pv_list.itemDoubleClicked.connect(lambda _w: self.take())
        pl.addWidget(self.pv_list, 1)
        bot = QWidget()
        bot.setObjectName("panel")
        bl = QHBoxLayout(bot)
        bl.setContentsMargins(8, 6, 8, 6)
        bl.addStretch(1)
        for text in (self.T("btn_ndi_out"), "◙ MMP - Virtual Camera", "🎤 MMP - Output 1 Audio", self.T("btn_tc"),
                     "📊 " + self.T("stats_btn")):
            c = QCheckBox()
            ic_, rest = P._ico_split(text)
            c.setText(rest if ic_ else text)
            if ic_:
                c.setIcon(mat_icon(ic_, P.ICON_COLOR.get(ic_, th["FG"])))
            c.toggled.connect(lambda _v: self.todo())
            bl.addWidget(c)
            bl.addSpacing(14)
        bl.addWidget(self.kbtn("btn_rtmp_out", self.todo, "smalltext"))
        bl.addWidget(self.kbtn("btn_rec", self.todo, "smalltext"))
        bl.addStretch(1)
        pl.addWidget(bot)
        return page

    def _pg_card(self):
        num = self.pg_pick.currentData()
        return self.out_by_num(num) if num else next((o for o in self.outs if o.src is None), None)

    def _pg_changed(self, *_a):
        o = self._pg_card()
        th = P.THEMES[self.theme]
        old = self.pg_view.eng
        if self.pg_view in old.views:
            old.views.remove(self.pg_view)
        if o is None:
            return
        self.pg_view.eng = o.eng
        o.eng.views.append(self.pg_view)
        self.pg_view.update()
        self.pg_name.setText(o.name.text())
        self.pg_swatch.setStyleSheet(f"background:{o.color};")
        self.pg_screen.setText(o.screen.text())
        self.pg_vol.blockSignals(True)
        self.pg_vol.setValue(o.vol.value())
        self.pg_vol_lbl.setText(str(o.vol.value()))
        self.pg_vol.blockSignals(False)
        self._decorate(self.pg_on, self.T("out_off" if o.on_btn.isChecked() else "out_on"), "accent")
        self.pg_name.setStyleSheet(f"background:{th['PANEL']}; border:2px solid {o.color}; padding:1px 6px;")
        self._pp_others()

    def _pp_others(self):
        while self.pg_others.count():
            w = self.pg_others.takeAt(0).widget()
            if w is not None:
                for v in w.findChildren(VideoView):
                    if v in v.eng.views:
                        v.eng.views.remove(v)
                w.setParent(None)
                w.deleteLater()
        cur = self._pg_card()
        for o in self.outs:
            if o is cur or o.src is not None:
                continue
            box = QWidget()
            bl = QVBoxLayout(box)
            bl.setContentsMargins(0, 0, 0, 4)
            bl.setSpacing(0)
            h = QLabel(f"{o.name.text()}")
            h.setStyleSheet(f"background:{o.color}; color:white; font-weight:bold; padding:1px 6px;")
            bl.addWidget(h)
            v = VideoView(o.eng, "")
            v.setFixedSize(160, 90)
            bl.addWidget(v)
            box.mouseDoubleClickEvent = lambda _e, n=o.num: self.pg_pick.setCurrentIndex(self.pg_pick.findData(n))
            self.pg_others.addWidget(box)

    def _pp_fill(self):
        cur = self.pg_pick.currentData()
        self.pg_pick.blockSignals(True)
        self.pg_pick.clear()
        for o in self.outs:
            if o.src is None:
                self.pg_pick.addItem(f"{o.num} — {o.name.text()}", o.num)
        k = self.pg_pick.findData(cur)
        self.pg_pick.setCurrentIndex(k if k >= 0 else 0)
        self.pg_pick.blockSignals(False)
        self._pg_changed()

    def _pv_step(self, d):
        if self.items:
            self.sel = max(0, min(len(self.items) - 1, self.sel + d))
            self.refresh_rows()
            self._preview(self.sel)

    # ---- pictures of items (thumbnails, painted countdowns, badges)
    def item_by_id(self, iid):
        if not iid:
            return None
        return next((it for it in self.items if it.get("id") == iid), None)

    def picture(self, it, w, h):
        w, h = max(8, int(w)), max(8, int(h))
        pm = QPixmap(w, h)
        pm.fill(QColor("black"))
        if it.get("is_countdown"):
            return QPixmap.fromImage(draw_countdown(it, w, h))
        icon = self._icon_for(it)
        src = icon.pixmap(QSize(256, 144)) if not icon.isNull() else QPixmap()
        if not src.isNull():
            p = QPainter(pm)
            sc = src.scaled(w, h, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            p.drawPixmap((w - sc.width()) // 2, (h - sc.height()) // 2, sc)
            p.end()
        return pm

    def _src_fill(self):
        for lst in (self.ly_src, self.ps_src):
            if lst.isVisible():
                lst.fill(self.items, self.picture)

    # ---- Layers
    def ly(self, o):
        st = self.ly_data.setdefault(str(o.num), {})
        st.setdefault("cols", LY_COLS)
        st.setdefault("cells", {})
        return st

    def ly_play(self, o, row, iid):
        it = self.item_by_id(iid)
        if it is None:
            return
        if row == "main":
            self.play_item(it, out=o)
        else:
            self.pip_play(o, it, row)
        QTimer.singleShot(300, self._ly_redraw)

    def ly_stop(self, o, row):
        if row == "main":
            self.stop_output(o)
        else:
            self.pip_stop(o, row)
        QTimer.singleShot(300, self._ly_redraw)

    def ly_stop_all(self, o):
        for n in list(o.eng.pip_items()):
            o.eng.pip_stop(n)
        self.stop_output(o)
        QTimer.singleShot(300, self._ly_redraw)

    def ly_cols(self, o, d):
        st = self.ly(o)
        st["cols"] = max(1, min(64, st["cols"] + d))
        st["cells"] = {k: v for k, v in st["cells"].items() if int(k.split(",")[1]) < st["cols"]}
        self.mark_dirty()
        self._ly_redraw()

    def ly_play_col(self, o, c):
        cells = self.ly(o)["cells"]
        for r, row in enumerate(LY_ROWS):
            iid = cells.get(f"{r},{c}")
            if iid:
                self.ly_play(o, row, iid)

    def _ly_build_page(self):
        page = QWidget()
        h = QHBoxLayout(page)
        h.setContentsMargins(0, 0, 0, 0)
        h.setSpacing(8)
        left = QVBoxLayout()
        left.addWidget(self.lbl("ps_inputs"))
        self.ly_src = SourceList(self)
        self.ly_src.setFixedWidth(175)
        left.addWidget(self.ly_src, 1)
        h.addLayout(left)
        sc = self.ly_scroll = QScrollArea()
        sc.setWidgetResizable(True)
        sc.viewport().installEventFilter(self)
        self.ly_box = QWidget()
        self.ly_lay = QVBoxLayout(self.ly_box)
        self.ly_lay.setContentsMargins(0, 0, 0, 0)
        self.ly_lay.setSpacing(12)
        sc.setWidget(self.ly_box)
        h.addWidget(sc, 1)
        self.ly_grids = []
        return page

    def _ly_rebuild(self):
        for g in self.ly_grids:
            g.setParent(None)
            g.deleteLater()
        self.ly_grids = []
        while self.ly_lay.count():
            self.ly_lay.takeAt(0)
        for o in self.outs:
            if o.src is None:
                g = LayerGrid(self, o)
                self.ly_lay.addWidget(g, 0, Qt.AlignLeft)
                self.ly_grids.append(g)
        self.ly_lay.addStretch(1)

    def _ly_redraw(self):
        if self.stack.currentIndex() != 4:
            return
        if [g.o for g in self.ly_grids] != [o for o in self.outs if o.src is None]:
            self._ly_rebuild()
        for g in self.ly_grids:
            g.sync()

    # ---- Presets
    def _ps_build_page(self):
        th = P.THEMES[self.theme]
        page = QWidget()
        h = QHBoxLayout(page)
        h.setContentsMargins(0, 0, 0, 0)
        h.setSpacing(8)
        left = QVBoxLayout()
        lt = QHBoxLayout()
        lt.setSpacing(0)
        b1 = self.kbtn("ps_inputs", None, "")
        b1.setStyleSheet(f"border:1px solid {th['LINE']}; border-bottom:0; background:{th['BG']};")
        b1.setMinimumWidth(0)
        lt.addWidget(b1)
        b2 = self.kbtn("ps_outputs", self.todo, "")
        b2.setMinimumWidth(0)
        b2.setStyleSheet(f"color:{th['MUTED']};")
        lt.addWidget(b2)
        lt.addStretch(1)
        left.addLayout(lt)
        self.ps_src = SourceList(self)
        self.ps_src.setFixedWidth(210)
        left.addWidget(self.ps_src, 1)
        h.addLayout(left)
        right = QVBoxLayout()
        right.setSpacing(4)
        self.ps_tabs = QHBoxLayout()
        self.ps_tabs.setSpacing(4)
        right.addLayout(self.ps_tabs)
        hd = QLabel(self.T("ps_program"))
        self._tx.append((hd, "ps_program", None))
        hd.setStyleSheet("background:#b52a24; color:white; font-weight:bold; font-size:10pt; padding:3px 8px;")
        right.addWidget(hd)
        self.ps_prog_box = QGridLayout()
        self.ps_prog_box.setSpacing(8)
        right.addLayout(self.ps_prog_box, 1)
        hp = QWidget()
        hp.setStyleSheet("background:#2a7a3a;")
        hpl = QHBoxLayout(hp)
        hpl.setContentsMargins(8, 2, 4, 2)
        l2 = QLabel(self.T("ps_preview"))
        self._tx.append((l2, "ps_preview", None))
        l2.setStyleSheet("color:white; font-weight:bold; font-size:10pt; background:transparent;")
        hpl.addWidget(l2)
        hpl.addStretch(1)
        cp = self.ibtn("content_copy", "", self.ps_copy_prog, self.T("ps_copy_prog"))
        cp.setStyleSheet(f"background:{th['PANEL']};")
        hpl.addWidget(cp)
        tk = QPushButton(self.T("ps_take"))
        tk.setProperty("kind", "accent")
        tk.clicked.connect(self.ps_take)
        hpl.addWidget(tk)
        right.addWidget(hp)
        self.ps_prev_box = QGridLayout()
        self.ps_prev_box.setSpacing(8)
        right.addLayout(self.ps_prev_box, 1)
        h.addLayout(right, 1)
        self.ps_boxes = []
        self.ps_filter = None
        return page

    def _ps_build_right(self):
        """The right pane of Presets: Add Output · Identify · Multiview · Composite · 2 decks, the tabs Presets | Outputs, the
        list of presets with its buttons and the resource line."""
        w = QWidget()
        w.setObjectName("panel")
        v = QVBoxLayout(w)
        v.setContentsMargins(8, 6, 8, 6)
        v.setSpacing(6)
        hw = QWidget()
        hw.setObjectName("panel")
        hb = FlowLayout(hw, 4, 4)
        for b in (self.kbtn("add_output", lambda: self.add_output(), "green"), self.kbtn("identify", self.identify, "accent"),
                  self.kbtn("btn_multiview", self.multiview, "accent"), self.kbtn("btn_composite", self.todo, "accent")):
            hb.addWidget(b)
        dk = QCheckBox(self.T("opt_engine"))
        dk.setChecked(True)
        hb.addWidget(dk)
        v.addWidget(hw)
        tabs = QHBoxLayout()
        tabs.setSpacing(4)
        self.ps_tab_list = QPushButton(self.T("ps_presets"))
        self.ps_tab_outs = QPushButton(self.T("ps_outputs"))
        for b, k in ((self.ps_tab_list, 0), (self.ps_tab_outs, 1)):
            b.setStyleSheet("font-size:10pt; padding:4px 14px;")
            b.clicked.connect(lambda _c=False, k=k: self._ps_right_tab(k))
            tabs.addWidget(b)
        tabs.addStretch(1)
        v.addLayout(tabs)
        self.ps_rstack = QStackedWidget()
        lw = QWidget()
        lw.setObjectName("panel")
        ll = QVBoxLayout(lw)
        ll.setContentsMargins(0, 0, 0, 0)
        ll.setSpacing(4)
        self.ps_list = QListWidget()
        self.ps_list.itemDoubleClicked.connect(lambda _w: self.ps_to_prog())
        ll.addWidget(self.ps_list, 1)
        for key, fn, ic in (("ps_new_prog", lambda: self.ps_new(True), "add"), ("ps_new_prev", lambda: self.ps_new(False), "add"),
                            ("ps_over_prog", lambda: self.ps_over(True), "save"), ("ps_over_prev", lambda: self.ps_over(False), "save")):
            b = self.ibtn(ic, "", fn, self.T(key))
            ll.addWidget(b)
        line = QFrame()
        line.setFixedHeight(1)
        line.setStyleSheet(f"background:{P.THEMES[self.theme]['LINE']};")
        ll.addWidget(line)
        g = QGridLayout()
        g.setSpacing(4)
        for k, (key, fn, ic) in enumerate((("ps_to_prev", self.ps_to_prev, None), ("ps_to_prog", self.ps_to_prog, None),
                                           ("ps_rename", self.ps_rename, None), ("ps_delete", self.ps_delete, None),
                                           ("ps_save_list", self.ps_export, "save"), ("ps_load_list", self.ps_import, "file_open"))):
            g.addWidget(self.ibtn(ic, "", fn, self.T(key)), k // 2, k % 2)
        ll.addLayout(g)
        self.ps_rstack.addWidget(lw)
        self.ps_outs_holder = QWidget()
        self.ps_outs_lay = QVBoxLayout(self.ps_outs_holder)
        self.ps_outs_lay.setContentsMargins(0, 0, 0, 0)
        self.ps_rstack.addWidget(self.ps_outs_holder)
        v.addWidget(self.ps_rstack, 1)
        rw = QWidget()
        rw.setObjectName("panel")
        rb = FlowLayout(rw, 10, 2, center=True)
        self.ps_res = {}
        for k in ("cpu", "gpu", "ram", "net", "disk"):
            lb = QLabel(self.T("res_" + k) + " —")
            rb.addWidget(lb)
            self.ps_res[k] = lb
        v.addWidget(rw)
        self._ps_right_tab(0)
        return w

    def _ps_right_tab(self, k):
        th = P.THEMES[self.theme]
        self.ps_rstack.setCurrentIndex(k)
        for b, kk in ((self.ps_tab_list, 0), (self.ps_tab_outs, 1)):
            on = kk == k
            b.setStyleSheet(f"font-size:10pt; font-weight:{'bold' if on else 'normal'}; padding:4px 14px; "
                            f"background:{th['ACCENT'] if on else th['PANEL']}; color:{'white' if on else th['FG']};")
        if k == 1:                                      # «Outputs»: the outputs' own cards (the same as in the other views)
            self.ps_outs_lay.addWidget(self.out_scroll)
        else:
            self._ol.insertWidget(2, self.out_scroll, 1)

    def _ps_rebuild(self):
        th = P.THEMES[self.theme]
        while self.ps_tabs.count():
            w = self.ps_tabs.takeAt(0).widget()
            if w is not None:
                w.setParent(None)
        outs = [o for o in self.outs if o.src is None]
        for num, text in [(None, self.T("ps_view_all"))] + [(o.num, o.name.text()) for o in outs]:
            b = QPushButton(text)
            on = self.ps_filter == num
            if num is None:
                b.setIcon(mat_icon("grid_view", "white" if on else P.ICON_COLOR.get("grid_view", th["FG"])))
            b.setStyleSheet(f"padding:5px 22px; background:{th['ACCENT'] if on else th['PANEL']}; color:{'white' if on else th['FG']};")
            b.clicked.connect(lambda _c=False, n=num: (setattr(self, "ps_filter", n), self._ps_rebuild()))
            self.ps_tabs.addWidget(b)
        self.ps_tabs.addStretch(1)
        for b in self.ps_boxes:
            b.close_()
            b.setParent(None)
            b.deleteLater()
        self.ps_boxes = []
        shown = [o for o in outs if self.ps_filter in (None, o.num)]
        cols = 1 if len(shown) == 1 else 2
        for k, o in enumerate(shown):
            for grid, prev in ((self.ps_prog_box, False), (self.ps_prev_box, True)):
                b = PsBox(self, o, prev)
                grid.addWidget(b, k // cols, k % cols)
                self.ps_boxes.append(b)
        self._ps_fill_list()

    def _ps_redraw(self):
        if self.stack.currentIndex() != 3:
            return
        if sorted({b.o.num for b in self.ps_boxes}) != sorted(o.num for o in self.outs if o.src is None and
                                                                 self.ps_filter in (None, o.num)):
            self._ps_rebuild()
        for b in self.ps_boxes:
            b.pane.update()

    def ps_prog_state(self, o):
        cur = o.eng.cur
        lay = [{"item": it["id"], "rect": list(o.eng.pips[n]["rect"])} for n, it in sorted(o.eng.pip_items().items())]
        return {"main": cur["id"] if cur is not None else None, "layers": lay}

    def ps_copy_prog(self):
        for o in self.outs:
            if o.src is None and self.ps_checked.get(o.num, True):
                self.ps_pv[str(o.num)] = self.ps_prog_state(o)
        self._ps_redraw()

    def ps_apply(self, o, target):
        """An output's PROGRAM becomes `target` (picture + PiP layers): only what changes is touched."""
        main = self.item_by_id(target.get("main"))
        if (o.eng.cur.get("id") if o.eng.cur else None) != target.get("main"):
            if main is None:
                self.stop_output(o)
            else:
                self.play_item(main, out=o)
        want = {}
        for n, l_ in enumerate(target.get("layers") or [], start=1):
            if self.item_by_id(l_["item"]) is not None and n <= PS_MAX_LAYERS:
                want[n] = l_
        for n in list(o.eng.pip_items()):
            if n not in want:
                o.eng.pip_stop(n)
        for n, l_ in want.items():
            have = o.eng.pip_items().get(n)
            if have is not None and have.get("id") == l_["item"]:
                o.eng.pips[n]["rect"] = tuple(l_["rect"])
                o.eng._refresh()
            else:
                self.pip_play(o, self.item_by_id(l_["item"]), n, rect=l_["rect"])
        self.refresh_rows()

    def ps_take(self):
        for o in self.outs:
            if o.src is None and self.ps_checked.get(o.num, True) and str(o.num) in self.ps_pv:
                self.ps_apply(o, self.ps_pv[str(o.num)])
        QTimer.singleShot(400, self._ps_redraw)

    def _ps_fill_list(self):
        sel = self.ps_list.currentRow()
        self.ps_list.clear()
        for p in self.presets:
            self.ps_list.addItem(p.get("name") or "—")
        if 0 <= sel < self.ps_list.count():
            self.ps_list.setCurrentRow(sel)

    def _ps_sel(self):
        k = self.ps_list.currentRow()
        return self.presets[k] if 0 <= k < len(self.presets) else None

    def _ps_snapshot(self, from_prog):
        outs = {}
        for o in self.outs:
            if o.src is None:
                outs[str(o.num)] = self.ps_prog_state(o) if from_prog else json.loads(json.dumps(
                    self.ps_pv.get(str(o.num)) or {"main": None, "layers": []}))
        return outs

    def ps_new(self, from_prog):
        name, ok = QInputDialog.getText(self, self.T("ps_title"), self.t("cd_name"), text=f"Preset {len(self.presets) + 1}")
        if ok:
            self.presets.append({"name": name.strip()[:60] or f"Preset {len(self.presets) + 1}", "outs": self._ps_snapshot(from_prog)})
            self.mark_dirty()
            self._ps_fill_list()
            self.ps_list.setCurrentRow(len(self.presets) - 1)

    def ps_over(self, from_prog):
        p = self._ps_sel()
        if p is not None:
            p["outs"] = self._ps_snapshot(from_prog)
            self.mark_dirty()

    def ps_to_prev(self):
        p = self._ps_sel()
        if p is not None:
            self.ps_pv = json.loads(json.dumps(p.get("outs") or {}))
            self._ps_redraw()

    def ps_to_prog(self):
        p = self._ps_sel()
        if p is not None:
            for o in self.outs:
                if o.src is None and str(o.num) in (p.get("outs") or {}):
                    self.ps_apply(o, p["outs"][str(o.num)])

    def ps_rename(self):
        p = self._ps_sel()
        if p is not None:
            name, ok = QInputDialog.getText(self, self.T("ps_rename"), self.t("cd_name"), text=p.get("name") or "")
            if ok and name.strip():
                p["name"] = name.strip()[:60]
                self.mark_dirty()
                self._ps_fill_list()

    def ps_delete(self):
        p = self._ps_sel()
        if p is not None and QMessageBox.question(self, self.T("ps_delete"), self.T("ps_del_q").format(name=p.get("name"))) \
                == QMessageBox.Yes:
            self.presets.remove(p)
            self.mark_dirty()
            self._ps_fill_list()

    def ps_export(self):
        f, _ = QFileDialog.getSaveFileName(self, self.T("ps_save_list"), "presets.json", "JSON (*.json)")
        if f:
            pos = {it["id"]: k + 1 for k, it in enumerate(self.items)}
            with open(f, "w", encoding="utf-8") as fh:
                json.dump(ps_to_file(self.presets, pos), fh, indent=1, ensure_ascii=False)

    def ps_import(self):
        f, _ = QFileDialog.getOpenFileName(self, self.T("ps_load_list"), "", "JSON (*.json)")
        if f:
            try:
                with open(f, encoding="utf-8") as fh:
                    self.presets += ps_from_file(json.load(fh), self.items)
            except Exception as exc:
                QMessageBox.warning(self, self.T("ps_load_list"), str(exc))
                return
            self.mark_dirty()
            self._ps_fill_list()

    # ---- the selected item's preview (under the list)
    def _ip_it(self):
        return self.items[self.sel] if 0 <= self.sel < len(self.items) else {}

    def _ip_cmd(self, c):
        try:
            self.ip_eng.m.command(c)
        except Exception:
            pass

    def _ip_toggle(self):
        if self.ip_eng.texture() is None and self.sel >= 0:
            self._ip_load(self.sel, play=True)
        else:
            self.ip_eng.toggle_pause()

    def _ip_stop(self):
        try:
            self.ip_eng.m.pause = True
        except Exception:
            pass
        self.ip_eng.seek(float(self._ip_it().get("in") or 0))

    def _ip_audio(self):
        self.ip_eng.m.mute = not bool(self.ip_eng.m.mute)
        self.status(self.T("ipa_btn") + (" ✓" if not self.ip_eng.m.mute else ""))

    def _ip_time_upd(self, pos, dur):
        self.ip_tl.set(pos, dur)

        def f3(s):
            m, s = divmod(max(0.0, s), 60)
            return f"{int(m)}:{s:06.3f}"
        self.ip_time.setText(f"{f3(pos)} / {f3(dur)}")

    def _ip_load(self, r, play=False):
        if not (0 <= r < len(self.items)):
            return
        it = self.items[r]
        if it.get("is_countdown"):
            self.ip_eng.start_synth(lambda it=it: draw_countdown(it, 640, 360), fps=4)
        elif is_live_item(it):
            self.ip_eng.stop()
        else:
            self.ip_eng.play(it.get("path") or "", loop=False)
            try:
                self.ip_eng.m.pause = not play
            except Exception:
                pass
        self._ip_info(it)

    def _ip_info(self, it):
        name = self.item_name(it)
        lines = [name]
        if not (it.get("is_countdown") or is_live_item(it)):
            lines.append(it.get("path") or "")
        if it.get("is_countdown"):
            cd = it.get("cd") or {}
            lines.append("Countdown · " + P.cd_fmt(float(cd.get("total") or 0), float(cd.get("total") or 0)))
        self.info_lbl.setText("\n".join(lines))
        tin, tout = it.get("in") or 0.0, it.get("out")
        self.trecho_lbl.setText(f"[ {fmt_t(tin)} → {fmt_t(tout)} ]" if (tin or tout) else "")

    def mark_in(self):
        it = self._ip_it()
        if it:
            it["in"] = round(self.ip_eng._pos[0], 3)
            self.mark_dirty()
            self._ip_info(it)

    def mark_out(self):
        it = self._ip_it()
        if it:
            it["out"] = round(self.ip_eng._pos[0], 3)
            self.mark_dirty()
            self._ip_info(it)

    def clear_marks(self):
        it = self._ip_it()
        if it:
            it["in"], it["out"] = 0.0, None
            self.mark_dirty()
            self._ip_info(it)

    def toggle_shuffle(self):
        """Shuffle, per output (the classic window): each output on / off, with all its items or only its selected items."""
        d = QDialog(self)
        d.setWindowTitle(self.T("shuf_win_title"))
        g = QGridLayout(d)
        g.addWidget(QLabel(self.T("shuf_head")), 0, 0, 1, 2)
        rows = []
        modes = [("own", self.T("shuf_m_own")), ("selected", self.T("shuf_m_sel"))]
        for r, o in enumerate([o for o in self.outs if o.src is None], start=1):
            c = QCheckBox(o.name.text())
            c.setChecked(o.num in self.shuffle_cfg)
            cb = QComboBox()
            cb.addItems([t for _k, t in modes])
            cb.setCurrentIndex(1 if self.shuffle_cfg.get(o.num) == "selected" else 0)
            cb.setEnabled(c.isChecked())
            c.toggled.connect(cb.setEnabled)
            g.addWidget(c, r, 0)
            g.addWidget(cb, r, 1)
            rows.append((o.num, c, cb))
        ok = QPushButton("OK")
        ok.clicked.connect(d.accept)
        g.addWidget(ok, len(rows) + 1, 1, Qt.AlignRight)
        if d.exec():
            self.shuffle_cfg = {n: modes[cb.currentIndex()][0] for n, c, cb in rows if c.isChecked()}
            self.played = set()
        th = P.THEMES[self.theme]
        self.shuffle_btn.setStyleSheet(f"background:{th['RED']}; color:white;" if self.shuffle_cfg else "")

    def toggle_lock(self):
        """Lock keyboard: the app's shortcuts stop (typing in boxes still works) until it is unlocked."""
        self.kb_locked = not self.kb_locked
        # (the shortcuts check kb_locked; «Lock / unlock keyboard» itself still works)
        th = P.THEMES[self.theme]
        self.lock_btn.setStyleSheet(f"background:{th['ORANGE']}; color:black;" if self.kb_locked else "")

    # ---- keyboard shortcuts: the same set as the classic interface (saved in the shared settings, «shortcuts»)
    SC_KEYS = {"Prior": "PgUp", "Next": "PgDown", "comma": ",", "period": ".", "Escape": "Esc", "Return": "Return",
               "space": "Space", "Space": "Space", "Delete": "Del", "BackSpace": "Backspace", "minus": "-", "plus": "+"}

    def _qt_combo(self, combo):
        parts = combo.split("+")
        mods = [{"Cmd": "Meta", "Ctrl": "Ctrl", "Alt": "Alt", "Shift": "Shift"}.get(m, m) for m in parts[:-1]]
        k = parts[-1]
        k = self.SC_KEYS.get(k, k.upper() if len(k) == 1 else k)
        return "+".join(mods + [k])

    def bind_shortcuts(self):
        for sc in self._sc_objs:
            sc.setEnabled(False)
            sc.setParent(None)
        self._sc_objs = []
        cfg = load_cfg().get("shortcuts")
        self.shortcuts = P.sc_clean(cfg) if isinstance(cfg, dict) else {}
        if not any("Escape" in v for v in self.shortcuts.values()):
            self.shortcuts["stop_all"] = (list(self.shortcuts.get("stop_all", [])) + ["Escape"])[-3:]
        for act, combos in self.shortcuts.items():
            fn = self._sc_fn(act)
            if fn is None:
                continue
            for c in combos:
                sc = QShortcut(QKeySequence(self._qt_combo(c)), self)
                sc.setContext(Qt.ApplicationShortcut)
                sc.activated.connect(lambda fn=fn, act=act: (None if (self.kb_locked and act != "lock_kb") else fn()))
                self._sc_objs.append(sc)

    def _key_out(self):
        if 0 <= self.sel < len(self.items):
            o = self.out_by_num(self.items[self.sel].get("output"))
            if o is not None:
                return o
        return next((o for o in self.outs if o.src is None), None)

    def _sc_fn(self, act):
        ko = self._key_out
        seek = lambda d: (lambda: ko() and ko().eng.cur is not None and ko().eng.m.command("seek", d, "relative+exact"))
        m = {"play_selected": lambda: self.play_row(self.sel), "pause_all": self.pause_all, "stop_all": self.stop_all,
             "play_all": self.play_all, "next": lambda: ko() and self.step(ko(), 1), "prev": lambda: ko() and self.step(ko(), -1),
             "sel_down": lambda: self._sel_move(1), "sel_up": lambda: self._sel_move(-1), "seek_back5": seek(-5), "seek_fwd5": seek(5),
             "seek_back30": seek(-30), "seek_fwd30": seek(30), "frame_back": lambda: self._ip_cmd("frame-back-step"),
             "frame_fwd": lambda: self._ip_cmd("frame-step"), "mark_in": self.mark_in, "mark_out": self.mark_out,
             "marks_clear": self.clear_marks, "fullscreen": lambda: ko() and ko().toggle_fullscreen(),
             "mute": lambda: self.mute_all(not self.acts["mute_all"].isChecked()),
             "blackout": lambda: self.blackout(not self.acts["blackout"].isChecked()),
             "sel_ext_up": lambda: self._sel_move(-1, True), "sel_ext_down": lambda: self._sel_move(1, True),
             "move_up": lambda: self.move_selected(-1), "move_down": lambda: self.move_selected(1), "select_all": self.table.selectAll,
             "duplicate": self.duplicate_selected, "remove": self.delete_selected, "save": self.save_show, "open": self.ask_open,
             "lock_kb": self.toggle_lock}
        return m.get(act)

    def _sel_move(self, d, extend=False):
        if not self.items:
            return
        k = max(0, min(len(self.items) - 1, (self.sel if self.sel >= 0 else 0) + (d if self.sel >= 0 else 0)))
        if extend:
            self.table.setSelectionMode(QAbstractItemView.MultiSelection)
            self.table.selectRow(k)
            self.table.setSelectionMode(QAbstractItemView.ExtendedSelection)
            self.sel = k
        else:
            self.table.setCurrentCell(k, 2)
            self._select(k)

    def pause_all(self):
        """Pause / resume all (the classic «pause_all»): if any output plays, all pause; otherwise all go on."""
        playing = [o for o in self.outs if o.src is None and o.eng.cur is not None and o.eng.synth is None and not o.eng.m.pause]
        for o in self.outs:
            if o.src is None and o.eng.cur is not None and o.eng.synth is None:
                o.eng.m.pause = bool(playing)

    def duplicate_selected(self):
        rows = sorted({i.row() for i in self.table.selectedIndexes()} or ({self.sel} if self.sel >= 0 else set()))
        for k, r in enumerate(rows):
            src = self.items[r + k]
            it = json.loads(json.dumps({a: v for a, v in src.items() if a != "id"}))
            it = dict(self._new_item(src.get("path") or ""), **it)
            it["id"] = f"q{self._id}"
            self.items.insert(r + k + 1, it)
        if rows:
            self.mark_dirty()
            self.refresh_rows()

    def show_shortcuts(self):
        """Shortcuts: every action of the classic window with its keys (the same set, shared with the classic interface)."""
        d = QDialog(self)
        d.setWindowTitle(P._ico_split(self.T("btn_shortcuts"))[1])
        v = QVBoxLayout(d)
        tbl = QTableWidget(len(P.SC_ACTIONS), 2)
        tbl.verticalHeader().setVisible(False)
        tbl.horizontalHeader().setVisible(False)
        tbl.setEditTriggers(QAbstractItemView.DoubleClicked)
        for r, act in enumerate(P.SC_ACTIONS):
            a = QTableWidgetItem(self.T("sc_a_" + act))
            a.setFlags(Qt.ItemIsEnabled)
            tbl.setItem(r, 0, a)
            tbl.setItem(r, 1, QTableWidgetItem("  ".join(self.shortcuts.get(act, []))))
        tbl.setColumnWidth(0, 300)
        tbl.setColumnWidth(1, 200)
        v.addWidget(tbl, 1)
        h = QHBoxLayout()
        cl = QPushButton(self.T("sc_classic") if self.T("sc_classic") != "sc_classic" else "Classic")
        cl.clicked.connect(lambda: [tbl.item(r, 1).setText("  ".join(P.sc_classic().get(a_, []))) for r, a_ in enumerate(P.SC_ACTIONS)])
        h.addWidget(cl)
        h.addStretch(1)
        ok = QPushButton("OK")
        ok.clicked.connect(d.accept)
        h.addWidget(ok)
        v.addLayout(h)
        d.resize(560, 640)
        if d.exec():
            new = {a_: tbl.item(r, 1).text().split() for r, a_ in enumerate(P.SC_ACTIONS) if tbl.item(r, 1).text().strip()}
            cfg = dict(load_cfg().get("shortcuts") or {})
            cfg = {k: v_ for k, v_ in cfg.items() if ":" in k}      # (the item / output shortcuts of the classic window stay)
            cfg.update(P.sc_clean(new))
            save_cfg({"shortcuts": cfg})
            self.bind_shortcuts()

    def multiview(self):
        if self.mv is None:
            self.mv = MultiviewWindow(self)
        else:
            self.mv.rebuild()
        self.mv.show()
        self.mv.raise_()

    def pip_settings(self):
        outs = [o for o in self.outs if o.src is None]
        if not outs:
            return
        o = outs[0]
        if len(outs) > 1:
            names = [f"{x.num} — {x.name.text()}" for x in outs]
            n, ok = QInputDialog.getItem(self, P._ico_split(self.T("btn_pip"))[1], "Output:", names, 0, False)
            if not ok:
                return
            o = outs[names.index(n)]
        PipDialog(self, o).exec()

    def move_selected(self, d):
        r = self.sel
        k = r + d
        if 0 <= r < len(self.items) and 0 <= k < len(self.items):
            self.items[r], self.items[k] = self.items[k], self.items[r]
            self.sel = k
            self.mark_dirty()
            self.refresh_rows()

    def play_all(self):
        """Play on every output (the classic play_all): the selected item if it is that output's, otherwise its first item."""
        for o in self.outs:
            if o.src is None:
                it = self._pick_for(o)
                if it is not None:
                    self.play_item(it, out=o)

    def _pick_for(self, o):
        if 0 <= self.sel < len(self.items) and self.items[self.sel].get("output") == o.num:
            return self.items[self.sel]
        return next((it for it in self.items if it.get("output") == o.num and not it.get("is_group")), None)

    def stop_all(self):
        for o in self.outs:
            if o.src is None:
                self.stop_output(o)

    # ---- menus of the top bar / list bar
    def _save_menu(self):
        m = QMenu(self)
        m.addAction(P._ico_split(self.T("pl_save"))[1], self.save_show)
        m.addAction(P._ico_split(self.T("pl_save_as"))[1], self.ask_save_as)
        m.addSeparator()
        m.addAction(self.t("new"), self.new_show)
        m.exec(self.save_btn.mapToGlobal(self.save_btn.rect().bottomLeft()))

    def _import_menu(self):
        m = QMenu(self)
        m.addAction(mat_icon("movie", P.ICON_COLOR["movie"]), P._ico_split(self.T("btn_add_files"))[1], self.ask_import)
        m.addAction(mat_icon("create_new_folder", P.ICON_COLOR["create_new_folder"]), P._ico_split(self.T("btn_add_folder"))[1],
                    self.ask_import_folder)
        m.addSeparator()
        m.addAction("⏱  " + self.t("add_cd"), self.add_countdown)
        if P.IS_WIN or P.IS_MAC:
            m.addAction(mat_icon("videocam", P.ICON_COLOR["videocam"]), self.t("add_cam"), self.add_camera)
        m.addAction(mat_icon("screenshot_monitor", P.ICON_COLOR["screenshot_monitor"]), self.t("add_screen"), self.add_screen)
        if P.IS_WIN:
            m.addAction(mat_icon("select_window", P.ICON_COLOR["select_window"]), self.t("add_window"), self.add_window)
        isf = m.addMenu(mat_icon("palette", P.ICON_COLOR["palette"]), "ISF")
        for name in P.ISF_LIBRARY:
            isf.addAction(name, lambda n=name: self._add_cap({"kind": "isf", "lib": n, "src": P.ISF_LIBRARY[n],
                                                                "size": "1280x720", "fps": "30"}, n))
        isf.addSeparator()
        isf.addAction(self.t("add_isf_file"), self.add_isf_file)
        m.addAction(mat_icon("input", P.ICON_COLOR["input"]), "NDI…", self.add_ndi)
        m.addAction(mat_icon("sensors", P.ICON_COLOR["sensors"]), self.t("add_stream"), self.add_stream)
        m.exec(self.import_btn.mapToGlobal(self.import_btn.rect().bottomLeft()))

    def add_menu(self):
        self._import_menu()

    def ask_import_folder(self):
        d = QFileDialog.getExistingDirectory(self, P._ico_split(self.T("btn_add_folder"))[1])
        if d:
            self.add_files([d])

    def _view_menu(self):
        m = QMenu(self)
        for k, key in enumerate(VIEWS):
            a = m.addAction(mat_icon(P.KEY_ICONS.get("view_" + key, "view_list"), P.ICON_COLOR.get(
                P.KEY_ICONS.get("view_" + key, "view_list"), "#fff")), self.T("view_" + key), lambda k=k: self.view_cb.setCurrentIndex(k))
            a.setCheckable(True)
            a.setChecked(self.view_cb.currentIndex() == k)
        m.exec(self.view_btn.mapToGlobal(self.view_btn.rect().bottomLeft()))

    def _lang_menu(self):
        m = QMenu(self)
        for code, name in (("pt", "Português"), ("en", "English")):
            a = m.addAction(self._flag(code), name, lambda c=code: self._set_lang(c))
            a.setCheckable(True)
            a.setChecked(self.lang == code)
        m.exec(self.lang_btn.mapToGlobal(self.lang_btn.rect().bottomLeft()))

    def _set_lang(self, code):
        if code != self.lang:
            self.lang = code
            save_cfg({"lang": self.lang})
            self.retranslate()

    def _about(self):
        QMessageBox.about(self, P._ico_split(self.T("btn_about"))[1],
                          f"<b>{self.T('app_title')}</b><br>{self.T('credit')}<br><br>{P.APP_VERSION} · Build {P.APP_BUILD}<br>Qt6")

    def _cell_clicked(self, r, c):
        if not (0 <= r < len(self.items)) or c <= 0:
            return
        cid = TCOLS[c - 1][0]
        it = self.items[r]
        if it.get("is_group"):
            if cid in ("nome", "pos"):
                self._toggle_group(it)
            return
        rect = self.table.visualRect(self.table.model().index(r, c))
        pos = self.table.viewport().mapToGlobal(rect.bottomLeft())
        if cid == "out":
            m = QMenu(self)
            for o in self.outs:
                if o.src is None:
                    a = m.addAction(o.name.text(), lambda n=o.num: (it.__setitem__("output", n), self.mark_dirty(), self.refresh_rows()))
                    a.setCheckable(True)
                    a.setChecked(int(it.get("output") or 0) == o.num)
            m.exec(pos)
        elif cid == "next":
            m = QMenu(self)
            for key in ("none", "next", "prev", "first", "last"):
                a = m.addAction(self.T("nx_" + key), lambda k=key: (it.__setitem__("next", k), self.mark_dirty(), self.refresh_rows()))
                a.setCheckable(True)
                a.setChecked(it.get("next") == key)
            m.exec(pos)
        elif cid == "rep":
            it["repeat"] = not it.get("repeat")
            if it["repeat"]:
                it["fl"], it["ms"] = False, 0
                if not P.loop_finite(it):
                    it["next"] = "none"
            for o in self.outs:
                if o.eng.cur is it:
                    o.eng.m.loop_file = "inf" if it["repeat"] else "no"
            self.mark_dirty()
            self.refresh_rows()
        elif cid in ("mute", "f1", "fl"):
            it[cid] = not it.get(cid)
            if cid == "fl" and it["fl"]:
                it["repeat"], it["next"], it["ms"] = False, "none", 0
            if cid == "mute":
                for o in self.outs:
                    if o.eng.cur is it:
                        o.eng.m.mute = it["mute"] or o.mute.isChecked()
            self.mark_dirty()
            self.refresh_rows()
        elif cid == "pips":                             # 1 2 3 4: the item as that PiP layer of its output (again: off)
            from PySide6.QtGui import QCursor
            x = self.table.viewport().mapFromGlobal(QCursor.pos()).x() - rect.x()
            n = max(1, min(4, 1 + int(4 * x / max(1, rect.width()))))
            o = self.out_by_num(it.get("output"))
            if o is not None:
                if o.eng.pip_items().get(n) is it:
                    self.pip_stop(o, n)
                else:
                    self.pip_play(o, it, n)
        elif cid == "opacity":
            m = QMenu(self)
            for v in (100, 90, 75, 50, 25, 10, 0):
                a = m.addAction(f"{v} %", lambda v=v: self._set_opacity(it, v))
                a.setCheckable(True)
                a.setChecked(int(it.get("opacity", 100)) == v)
            m.exec(pos)
        elif cid == "sim":                              # «Play simultaneously»: an item of another output
            m = QMenu(self)
            a = m.addAction(self.T("nx_none"), lambda: (it.__setitem__("sim", "none"), self.mark_dirty(), self.refresh_rows()))
            a.setCheckable(True)
            a.setChecked(it.get("sim") in (None, "none"))
            for k, x in enumerate(self.items):
                if x is it or x.get("is_group") or x.get("output") == it.get("output"):
                    continue
                a = m.addAction(f"{k + 1}. {self.item_name(x)}",
                                lambda x=x: (it.__setitem__("sim", x["id"]), self.mark_dirty(), self.refresh_rows()))
                a.setCheckable(True)
                a.setChecked(it.get("sim") == x["id"])
            m.exec(pos)
        elif cid == "sched":                            # «Schedule»: a time of day (on / off)
            t, ok = QInputDialog.getText(self, self.T("col_sched"), "HH:MM:SS", text=it.get("sched") or "00:00:00")
            if ok:
                v = P.parse_clock(t.strip())
                if v is not None:
                    it["sched"], it["sched_on"] = P.fmt_clock(v), True
                    it.pop("sched_day", None)
                elif not t.strip():
                    it["sched_on"] = False
                self.mark_dirty()
                self.refresh_rows()
        elif cid == "dow":                              # the days of the week of the schedule (none = every day)
            m = QMenu(self)
            for d in range(7):
                a = m.addAction(DOW_LONG[self.lang][d])
                a.setCheckable(True)
                a.setChecked(d in (it.get("sched_dow") or []))
                a.toggled.connect(lambda v, d=d: (it.__setitem__("sched_dow", sorted((set(it.get("sched_dow") or []) | {d}) if v else
                                                                                        (set(it.get("sched_dow") or []) - {d}))),
                                                  self.mark_dirty(), self.refresh_rows()))
            m.exec(pos)
        elif cid == "trecho":
            self._select(r)

    def retranslate(self):
        th = P.THEMES[self.theme]
        for w, key, kind in self._tx:
            try:
                if kind == "check":
                    ic, rest = P._ico_split(self.T(key))
                    w.setText(rest if ic else self.T(key))
                    if ic:
                        w.setIcon(mat_icon(ic, P.ICON_COLOR.get(ic, th["FG"])))
                elif isinstance(w, QPushButton):
                    self._decorate(w, self.T(key), kind)
                else:
                    w.setText(self.T(key))
            except RuntimeError:
                pass
        dark = self.theme == "dark"
        self.theme_btn.setText(self.T("theme_light") if dark else self.T("theme_dark"))
        self.theme_btn.setIcon(mat_icon("light_mode" if dark else "dark_mode", P.ICON_COLOR["light_mode" if dark else "dark_mode"]))
        self.lang_btn.setIcon(self._flag(self.lang))
        self.lang_btn.setText(("Português" if self.lang == "pt" else "English") + " ▾")
        k = self.view_cb.currentIndex()
        self.view_cb.blockSignals(True)
        self.view_cb.clear()
        for key in VIEWS:
            self.view_cb.addItem(self.T("view_" + key), key)
        v0 = load_cfg().get("qt_view")
        self.view_cb.setCurrentIndex(k if k >= 0 else (VIEWS.index(v0) if v0 in VIEWS else 0))
        self.view_cb.blockSignals(False)
        if not getattr(self, "_view_conn", False):
            self.view_cb.currentIndexChanged.connect(self._set_view)
            self._view_conn = True
        self.table.setHorizontalHeaderLabels([""] + [self.T("col_" + c) for c, _w in TCOLS])
        self.ip_view.note = self.T("ip_placeholder")
        self.decks.setText(self.T("opt_engine"))
        self.pp_decks.setText(self.T("opt_engine"))
        for o in self.outs:
            o.retranslate()
        self._set_view(self.view_cb.currentIndex(), save=False)
        self.refresh_rows()
        self._title()

    def apply_theme(self):
        th = P.THEMES[self.theme]
        QApplication.instance().setStyleSheet(qss(th))
        for tl in self.findChildren(Timeline):
            tl.theme = th
            tl.update()

    def toggle_theme(self):
        self.theme = "light" if self.theme == "dark" else "dark"
        save_cfg({"theme": self.theme})
        self.apply_theme()
        self.retranslate()

    def toggle_lang(self):
        self._set_lang("en" if self.lang == "pt" else "pt")

    def _title(self):
        f = os.path.basename(self.show_path) if self.show_path else ""
        self.setWindowTitle(f"{self.t('title')} — {P.APP_VERSION}" + (f" — {f}" if f else "") + (" *" if self.dirty else ""))

    def mark_dirty(self):
        self.dirty = True
        self._title()

    # ---- outputs
    def add_output(self, spec=None):
        spec = spec or {}
        nums = {o.num for o in self.outs}
        num = int(spec.get("num") or next(n for n in range(1, 99) if n not in nums))
        c = spec.get("color")
        color = c if isinstance(c, str) and c.startswith("#") else P.App.OUT_COLORS[(num - 1) % len(P.App.OUT_COLORS)]
        src = self.out_by_num(spec.get("split")) if spec.get("split") else None
        if src is not None and src.src is not None:
            src = src.src
        card = OutputCard(self, num, spec.get("name") or f"Output {num}", color, screen_index_from_geo(spec.get("screen")), src)
        card.load_spec(spec)
        card.spec = dict(spec)
        self.outs.append(card)
        self._layout_outs()
        if spec is not None and not spec.get("num"):
            self.mark_dirty()
        self.refresh_rows()
        return card

    def remove_output(self, card):
        for o in [o for o in self.outs if o.src is card]:   # (its splits go with it)
            self.remove_output(o)
        card.close_()
        self.outs.remove(card)
        card.setParent(None)
        card.deleteLater()
        self._layout_outs()
        self.mark_dirty()
        self.refresh_rows()

    def _layout_outs(self):
        for i in reversed(range(self.out_grid.count())):
            w = self.out_grid.itemAt(i).widget()
            if w is not None:
                w.setParent(None)
        k = 0
        coll = [o for o in self.outs if o.collapsed]
        for o in self.outs:                             # expanded: one per row; collapsed: two per row (classic interface)
            if o.collapsed:
                continue
            self.out_grid.addWidget(o, k, 0, 1, 2)
            o.setParent(self.out_box)
            o.show()
            k += 1
        for j, o in enumerate(coll):
            self.out_grid.addWidget(o, k + j // 2, j % 2)
            o.setParent(self.out_box)
            o.show()
        rows = k + (len(coll) + 1) // 2
        for r in range(self.out_grid.rowCount()):
            self.out_grid.setRowStretch(r, 0)
        self.out_grid.setRowStretch(rows, 1)
        if hasattr(self, "pg_pick"):
            self._pp_fill()

    def eventFilter(self, obj, ev):
        if ev.type() == ev.Type.Resize and getattr(self, "ly_scroll", None) is not None and obj is self.ly_scroll.viewport():
            for g in getattr(self, "ly_grids", []):
                g.sync()
        return False

    def out_by_num(self, num):
        return next((o for o in self.outs if o.num == int(num or 0)), None)

    def identify(self):
        wins = []
        for i, sc in enumerate(QGuiApplication.screens()):
            w = QLabel(str(i + 1))
            w.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
            w.setAlignment(Qt.AlignCenter)
            w.setStyleSheet("background:rgba(0,0,0,200); color:white; font-size:180pt; font-weight:700")
            g = sc.geometry()
            w.setGeometry(g.x() + g.width() // 2 - 200, g.y() + g.height() // 2 - 200, 400, 400)
            w.show()
            wins.append(w)
        QTimer.singleShot(2500, lambda: [w.close() for w in wins])

    # ---- items
    def _new_item(self, path, **kw):
        self._id += 1
        it = {"id": f"q{self._id}", "path": path, "name": None, "output": self.outs[0].num if self.outs else 1,
              "next": "none", "repeat": False, "rep_n": 0, "fade_in": 0, "fade_out": 0, "fade_in_on": False, "fade_out_on": False,
              "mute": False, "f1": False, "fl": False, "wn": False, "ms": 0, "in": 0.0, "out": None, "aspect": "fit", "opacity": 100,
              "gain_db": 0.0, "pip": 0, "also": [], "uid": os.urandom(5).hex(), "group": None, "collapsed": False}
        it.update(kw)
        return it

    def add_files(self, paths):
        n = 0
        for p_ in paths:
            if os.path.isdir(p_):
                self.add_files(sorted(os.path.join(p_, f) for f in os.listdir(p_)))
                continue
            if os.path.splitext(p_)[1].lower() not in P.MEDIA_EXT:
                continue
            self.items.append(self._new_item(p_))
            n += 1
        if n:
            self.mark_dirty()
            self.refresh_rows()
            self.status(self.t("st_added", n=n))

    def ask_import(self):
        exts = " ".join("*" + e for e in sorted(P.MEDIA_EXT))
        files, _ = QFileDialog.getOpenFileNames(self, self.t("import"), "", f"{self.t('media')} ({exts})")
        if files:
            self.add_files(files)

    def delete_selected(self):
        if self.stack.currentIndex() == 0:
            rows = sorted({i.row() for i in self.table.selectedIndexes()}, reverse=True)
        else:
            lst = self.icons if self.stack.currentIndex() == 1 else self.pv_list
            rows = sorted({lst.row(w) for w in lst.selectedItems()}, reverse=True)
        on_air = {id(o.eng.cur) for o in self.outs if o.eng.cur is not None}
        rows = [r for r in rows if 0 <= r < len(self.items) and id(self.items[r]) not in on_air]   # (not the items on air)
        for r in rows:
            if 0 <= r < len(self.items):
                del self.items[r]
        if rows:
            self.mark_dirty()
            self.refresh_rows()

    def _thumb_ready(self, path, png):
        self._thumbs[path] = QIcon(QPixmap(png))
        for r, it in enumerate(self.items):
            if it.get("path") == path:
                self._set_icon(r, self._thumbs[path])

    def _set_icon(self, r, icon):
        cell = self.table.item(r, 0)
        if cell is not None and self.view_cb.currentIndex() == 1:
            cell.setIcon(icon)
        for lst in (self.icons, self.pv_list):
            w = lst.item(r)
            if w is not None:
                w.setIcon(icon)

    def _icon_for(self, it):
        if it.get("is_countdown"):
            return QIcon(QPixmap.fromImage(draw_countdown(it, 256, 144)))
        if it.get("is_ndi"):
            return self._badge_icon("NDI", it.get("ndi_source") or "")
        if it.get("is_rtmp"):
            return self._badge_icon("RTMP", it.get("name") or "")
        if it.get("is_capture"):
            k = (it.get("cap") or {}).get("kind")
            sym = {"isf": "✦ ISF", "screen": "🖥", "window": "🗔", "stream": "📡", "audio": "🎤"}.get(k, "🎥")
            try:
                sub = P.cap_label(it.get("cap") or {})
            except Exception:
                sub = ""
            return self._badge_icon(sym, sub)
        path = it.get("path") or ""
        if path in self._thumbs:
            return self._thumbs[path]
        if path and "://" not in path and os.path.isfile(path):
            self._thumbs[path] = QIcon()
            self.tw.want(path)
        return QIcon()

    def _badge_icon(self, sym, sub=""):
        img = QImage(256, 144, QImage.Format_RGB32)
        img.fill(QColor("#262a33"))
        p = QPainter(img)
        f = QFont(P.UI_FONT)
        f.setPixelSize(56)
        p.setFont(f)
        p.setPen(QColor("#e8eaed"))
        p.drawText(QRectF(0, 0, 256, 110), Qt.AlignCenter, sym)
        f.setPixelSize(18)
        p.setFont(f)
        p.drawText(QRectF(4, 104, 248, 36), Qt.AlignCenter, str(sub)[:28])
        p.end()
        return QIcon(QPixmap.fromImage(img))

    def item_name(self, it):
        if it.get("name"):
            return it["name"]
        if it.get("is_group"):
            return "▸ " + (it.get("name") or "Grupo")
        if it.get("is_countdown"):
            return "Countdown"
        if it.get("is_capture"):
            try:
                return P.cap_label(it.get("cap") or {})
            except Exception:
                return "Capture"
        return os.path.basename(it.get("path") or "")

    def refresh_rows(self):
        th = P.THEMES[self.theme]
        on_air = {id(o.eng.cur): o for o in self.outs if o.eng.cur is not None and o.src is None}
        sel = self.sel
        names = {o.num: o.name.text() for o in self.outs}
        thumbs = self.view_cb.currentIndex() == 1
        self.table.verticalHeader().setDefaultSectionSize(64 if thumbs else 32)
        self.table.setIconSize(QSize(96, 54) if thumbs else QSize(22, 22))
        self.table.setColumnWidth(0, 110 if thumbs else 58)
        self.table.blockSignals(True)
        self.table.setRowCount(len(self.items))
        for lst in (self.icons, self.pv_list):
            lst.blockSignals(True)
            lst.clear()
        box = lambda v: "☑" if v else "☐"
        for r, it in enumerate(self.items):
            path = it.get("path") or ""
            name = self.item_name(it)
            special = it.get("is_countdown") or is_live_item(it)
            missing = (not special) and path and "://" not in path and not os.path.isfile(path)
            icon = self._icon_for(it)
            o = on_air.get(id(it))
            if it.get("is_countdown"):
                kind_ic = ("timer", None)
            elif it.get("is_ndi"):
                kind_ic = ("input", None)
            elif it.get("is_capture"):
                kind_ic = ({"isf": "palette", "screen": "screenshot_monitor", "window": "select_window", "stream": "sensors"}
                           .get((it.get("cap") or {}).get("kind"), "videocam"), None)
            elif os.path.splitext(path)[1].lower() in P.AUDIO_EXT:
                kind_ic = ("audio_file", None)
            elif os.path.splitext(path)[1].lower() in P.IMAGE_EXT:
                kind_ic = ("image", None)
            else:
                kind_ic = ("movie", None)
            c0 = QTableWidgetItem("›" if not special else "")
            c0.setIcon(icon if thumbs else mat_icon(kind_ic[0], P.ICON_COLOR.get(kind_ic[0], th["FG"]), 22))
            self.table.setItem(r, 0, c0)
            nx = it.get("next", "none")
            nx_txt = self.T("nx_" + nx) if nx in ("none", "next", "prev", "first", "last") else \
                next((f"→ {k + 1}" for k, x in enumerate(self.items) if x.get("id") == nx), self.T("nx_none"))
            vals = {
                "pos": str(r + 1),
                "nome": ("⚠ " if missing else "") + ("⏱ " if it.get("is_countdown") else "") + name,
                "out": f"{names.get(int(it.get('output') or 0), 'Output ' + str(it.get('output')))} ▾",
                "pips": "   ".join(("●" if any(o_.eng.pip_items().get(n) is it for o_ in self.outs) else "") + str(n)
                                   for n in range(1, 5)),
                "next": nx_txt + " ▾",
                "rep": (box(True) + " ∞" if it.get("repeat") else box(False)) + " ▾",
                "mute": box(it.get("mute")),
                "fade_in": "", "fade_out": "",
                "opacity": f"{int(it.get('opacity', 100))} % ▾",
                "f1": box(it.get("f1")), "fl": box(it.get("fl")),
                "sim": (next((f"→ {k + 1}. {self.item_name(x)}" for k, x in enumerate(self.items) if x.get("id") == it.get("sim")),
                             self.T("nx_none")) if it.get("sim") not in (None, "none") else self.T("nx_none")) + " ▾",
                "sched": box(it.get("sched_on")) + " " + (it.get("sched") or "00:00:00"),
                "dow": (" ".join(DOW[self.lang][d] for d in sorted(it.get("sched_dow") or [])) or "—") + " ▾",
                "dur": fmt_t(it.get("dur") or 0) if it.get("dur") else "",
                "trecho": (f"{fmt_t(it.get('in') or 0)} → {fmt_t(it['out']) if it.get('out') else '…'}"
                           if (it.get("in") or it.get("out")) else ""),
            }
            for c, (cid, _w) in enumerate(TCOLS, start=1):
                cell = QTableWidgetItem(vals.get(cid, ""))
                cell.setTextAlignment((Qt.AlignLeft if cid == "nome" else Qt.AlignHCenter) | Qt.AlignVCenter)
                if cid == "pips":
                    f = cell.font()
                    f.setPointSize(8)
                    cell.setFont(f)
                    cell.setForeground(QColor(th["MUTED"]))
                if o is not None:
                    cell.setBackground(QColor(o.color))
                self.table.setItem(r, c, cell)
            if o is not None:
                c0.setBackground(QColor(o.color))
            for fk in ("fade_in", "fade_out"):
                w = QWidget()
                hl = QHBoxLayout(w)
                hl.setContentsMargins(6, 0, 6, 0)
                hl.setSpacing(6)
                cb = QCheckBox()
                cb.setChecked(bool(it.get(fk + "_on")))
                cb.toggled.connect(lambda v, it=it, fk=fk: (it.__setitem__(fk + "_on", bool(v)), self.mark_dirty()))
                hl.addWidget(cb)
                ed = QLineEdit(f"{float(it.get(fk) or 0) / 1000:g}")
                ed.setFixedWidth(60)
                ed.setAlignment(Qt.AlignCenter)
                ed.editingFinished.connect(lambda it=it, fk=fk, ed=ed: self._fade_edit(it, fk, ed))
                hl.addWidget(ed)
                s_ = QLabel("s")
                s_.setProperty("kind", "hint")
                hl.addWidget(s_)
                hl.addStretch(1)
                self.table.setCellWidget(r, 1 + [c for c, _w in TCOLS].index(fk), w)
            for lst in (self.icons, self.pv_list):
                if lst is self.pv_list:
                    w = QListWidgetItem(icon, f"{r + 1}. {name}\n{names.get(int(it.get('output') or 0), '')}")
                else:
                    w = QListWidgetItem(icon, f"{r + 1}.\n{name}")
                w.setToolTip(name)
                w.setTextAlignment(Qt.AlignHCenter | Qt.AlignTop)
                if o is not None:
                    w.setBackground(QColor(o.color))
                    w.setForeground(QColor("white"))
                lst.addItem(w)
        counts = {}
        for it in self.items:
            if it.get("group"):
                counts[it["group"]] = counts.get(it["group"], 0) + 1
        heads = {h["id"]: h for h in self.items if h.get("is_group")}
        for r, it in enumerate(self.items):             # groups: the header row, its members indented, hidden when collapsed
            if it.get("is_group"):
                for c in range(1, self.table.columnCount()):
                    self.table.removeCellWidget(r, c)
                    cell = self.table.item(r, c)
                    if cell is not None:
                        cell.setText("")
                hd = self.table.item(r, 2)
                hd.setText(("▸ " if it.get("collapsed") else "▾ ") + (it.get("name") or "") + f"  ({counts.get(it['id'], 0)})")
                f = hd.font()
                f.setBold(True)
                hd.setFont(f)
                self.table.item(r, 0).setIcon(mat_icon("folder", P.ICON_COLOR.get("folder", th["FG"]), 22))
                self.table.setRowHidden(r, False)
            else:
                g = heads.get(it.get("group"))
                if g is not None:
                    self.table.item(r, 2).setText("      " + self.table.item(r, 2).text())
                self.table.setRowHidden(r, bool(g is not None and g.get("collapsed")))
        if 0 <= sel < len(self.items):
            self.table.setCurrentCell(sel, 2)
            self.icons.setCurrentRow(sel)
            self.pv_list.setCurrentRow(sel)
        self.table.blockSignals(False)
        for lst in (self.icons, self.pv_list):
            lst.blockSignals(False)
        self.pp_all.setText(f"{self.T('pp_tab_all')} ({len(self.items)})")
        if hasattr(self, "pg_pick") and self.pg_pick.count() != len([o for o in self.outs if o.src is None]):
            self._pp_fill()
        if hasattr(self, "ly_grids"):
            self._ly_redraw()
            self._ps_redraw()
            if self.stack.currentIndex() in (3, 4) and getattr(self, "_src_n", -1) != len(self.items):
                self._src_n = len(self.items)
                QTimer.singleShot(0, self._src_fill)

    def _set_opacity(self, it, v):
        it["opacity"] = v
        for o in self.outs:
            if o.eng.cur is it:
                o.eng.item_alpha = v / 100.0
                o.eng._refresh()
        self.mark_dirty()
        self.refresh_rows()

    def _fade_edit(self, it, fk, ed):
        try:
            v = max(0.0, min(60.0, float(ed.text().replace(",", "."))))
        except ValueError:
            v = 0.0
        it[fk] = int(round(v * 1000))
        it[fk + "_on"] = it.get(fk + "_on") or v > 0
        self.mark_dirty()

    # ---- playback
    def play_row(self, r):
        if 0 <= r < len(self.items):
            self.play_item(self.items[r])

    # ---- groups (header rows, like the classic interface)
    def _regroup_order(self):
        heads = {h["id"] for h in self.items if h.get("is_group")}
        for it in self.items:
            if it.get("group") not in heads:
                it["group"] = None
        out, done = [], set()
        for it in self.items:
            if it["id"] in done:
                continue
            out.append(it)
            done.add(it["id"])
            if it.get("is_group"):
                for m in self.items:
                    if m.get("group") == it["id"] and m["id"] not in done:
                        out.append(m)
                        done.add(m["id"])
        self.items = out

    def add_group(self):
        name, ok = QInputDialog.getText(self, P._ico_split(self.T("btn_group"))[1], self.T("ask_group_name"), text=self.T("grp_default"))
        if not ok or not name.strip():
            return
        head = self._new_item("", is_group=True, name=name.strip()[:60], output=self.outs[0].num if self.outs else 1)
        head["path"] = "group://" + head["id"]
        chosen = [it for it in self._selected_items() if not it.get("is_group")]
        at = min((self.items.index(it) for it in chosen), default=len(self.items))
        self.items.insert(at, head)
        for it in chosen:
            it["group"] = head["id"]
        self._regroup_order()
        self.mark_dirty()
        self.refresh_rows()
        self.status(self.T("st_group_made").format(name=head["name"], n=len(chosen)))

    def _toggle_group(self, head):
        head["collapsed"] = not head.get("collapsed")
        self.mark_dirty()
        self.refresh_rows()

    def _ungroup(self, head):
        for it in self.items:
            if it.get("group") == head["id"]:
                it["group"] = None
        self.items = [it for it in self.items if it is not head]
        self.mark_dirty()
        self.refresh_rows()

    def own_items(self, num):
        return [it for it in self.items if int(it.get("output") or 0) == num and not it.get("is_group")]

    def play_item(self, it, out=None):
        if it.get("is_group"):                          # (a header plays its first item)
            it = next((x for x in self.items if x.get("group") == it["id"]), None)
            if it is None:
                return
        if it.get("is_slideshow") or it.get("is_youtube"):
            self.status(self.t("classic_only"))
            return
        o = out if out is not None else self.out_by_num(it.get("output"))
        if o is None:
            self.status(self.t("st_no_out"))
            return
        cur = o.eng.cur
        fo = float(cur.get("fade_out") or 0) / 1000.0 if (cur is not None and cur.get("fade_out_on")) else 0.0
        if cur is not None and not fo and o.xfade_ms > 0:   # the output's Transition (the classic ones), over the picture on air
            kind = P.XT_TYPES[o.xtype.currentIndex()]
            if o.eng.begin_transition(kind, o.xfade_ms):
                self._start(o, it)
                return
        if fo > 0 and o.eng.opacity > 0.01 and not o.eng.fading_out():
            o.eng.fade(fo, 0.0, then=lambda: self._start(o, it))       # the item on air fades out first
        else:
            self._start(o, it)

    def _start(self, o, it):
        if not self.history or self.history[-1] != it["id"]:
            self.history.append(it["id"])
            del self.history[:-200]
        self.played.add(it["id"])
        eng = o.eng
        fi = float(it.get("fade_in") or 0) / 1000.0 if it.get("fade_in_on") else float(it.pop("_xin", 0) or 0)
        eng.item_alpha = max(0.0, min(1.0, float(it.get("opacity", 100) or 0) / 100.0))
        if it.get("is_countdown"):
            cd = it.setdefault("cd", P.cd_default())
            if cd.get("auto_start", True) and (cd.get("on_play", "restart") == "restart" or not cd.get("running")):
                if cd.get("on_play", "restart") == "restart":
                    cd["acc"] = 0.0
                cd["running"], cd["t0"] = True, time.monotonic()
            eng.cur = it
            eng.start_synth(lambda it=it: draw_countdown(it, 1920, 1080))
        elif it.get("is_capture") and P.cap_is_direct(it):
            url, opts = P.cap_direct_load(it["cap"])
            eng.cur = it
            eng.play(url, opts=opts)
        elif is_live_item(it):
            eng.cur = it
            self._live_on(eng, it, 0)
        else:
            eng.cur = it
            tin, tout = float(it.get("in") or 0), it.get("out")
            try:                                        # the item's [ In · Out ] marks
                eng.m.start = str(tin) if tin > 0 else "none"
                eng.m.end = str(float(tout)) if tout else "none"
                eng.m.ab_loop_a, eng.m.ab_loop_b = ("no", "no")
            except Exception:
                pass
            loop = (int(it.get("rep_n")) - 1 if int(it.get("rep_n") or 0) > 1 else False) if P.loop_finite(it) else bool(it.get("repeat"))
            eng.play(it.get("path") or "", loop=loop, keep=bool(it.get("fl")), paused=bool(it.get("f1")))
        eng.aspect = it.get("aspect") or "fit"
        try:
            eng.m.mute = bool(it.get("mute") or o.mute.isChecked())
            eng.m.volume_gain = float(it.get("gain_db") or 0.0)
        except Exception:
            pass
        eng.opacity = 0.0 if fi > 0 else 1.0
        eng.fade(fi, 1.0)
        name = self.item_name(it)
        o.title.setText(name)
        self.status(self.t("st_playing", out=o.name.text(), name=name))
        if not getattr(self, "_partner", False):
            self._partners(o, it)
        self.refresh_rows()
        QTimer.singleShot(1500, self._feeds_gc)

    def _partners(self, o, it):
        """«Also on» outputs, «With next» and «Play simultaneously» (as the classic play_index)."""
        self._partner = True
        try:
            for n in it.get("also") or []:
                o2 = self.out_by_num(n)
                if o2 is not None and o2 is not o and o2.src is None:
                    self._start(o2, it)
            k = next((j for j, x in enumerate(self.items) if x is it), None)
            if it.get("wn") and k is not None and k + 1 < len(self.items):
                nx = self.items[k + 1]
                if self.out_by_num(nx.get("output")) is o:
                    self.status(self.T("st_wn_same_output"))
                elif not nx.get("is_group"):
                    self.play_item(nx)
            sid = it.get("sim", "none")
            if sid not in (None, "none"):
                pt = self.item_by_id(sid)
                if pt is not None:
                    if self.out_by_num(pt.get("output")) is o:
                        self.status(self.T("st_wn_same_output"))
                    elif not any(x.eng.cur is pt for x in self.outs):
                        self.play_item(pt)
        finally:
            self._partner = False

    # ---- live inputs
    def _live_on(self, eng, it, slot):
        name = self.item_name(it)
        if self.feeds.start(it) is None:
            eng.start_synth(lambda: waiting_picture(self.t("feed_none"), name), fps=1)
        elif not self.feeds.load(eng, it, slot):
            eng.start_synth(lambda: waiting_picture(self.t("feed_wait"), name), fps=1)

    def _feed_changed(self, iid):
        pairs = [(o.eng, o.eng.cur, 0) for o in self.outs if o.src is None]
        for o in self.outs:
            pairs += [(o.eng.pips[n]["eng"], it_, 1) for n, it_ in o.eng.pip_items().items()]
        if self.stack.currentIndex() == 2 and self.pv_item is not None:
            pairs.append((self.pv_eng, self.pv_item, 2))
        ls = self.feeds.ls.get(iid)
        for eng, it, slot in pairs:
            if it is None or it.get("id") != iid or ls is None:
                continue
            if ls.state == "live":
                if eng.synth is not None or eng.live_gen != getattr(ls, "gen", 0):
                    self.feeds.load(eng, it, slot)
            else:
                msg = self.t("feed_error") + (f" — {ls.error}" if getattr(ls, "error", "") else "") if ls.state == "error" \
                    else self.t("feed_wait")
                eng.start_synth(lambda m=msg, n=self.item_name(it): waiting_picture(m, n), fps=1)

    # ---- PiP layers of an output
    def pip_play(self, o, it, n, rect=None):
        if o is None or o.src is not None or it is None or it.get("is_group"):
            return
        pp = o.eng.pip_engine(n)
        c = o.pip_cfg[n - 1]
        pp["rect"] = tuple(float(v) for v in rect) if rect is not None else tuple(P.pip_rect(c))
        pp["eng"].item_alpha = float(c.get("opacity", 1.0))
        pe = pp["eng"]
        pp["item"] = it
        pe.cur = it
        if it.get("is_countdown"):
            pe.start_synth(lambda it=it: draw_countdown(it, 960, 540), fps=10)
        elif it.get("is_capture") and P.cap_is_direct(it):
            url, opts = P.cap_direct_load(it["cap"])
            pe.play(url, opts=opts)
        elif is_live_item(it):
            self._live_on(pe, it, 1)
        else:
            pe.play(it.get("path") or "", loop=True)
        pe.set_volume(o.vol.value())
        try:
            pe.m.mute = bool(o.mute.isChecked() or it.get("mute") or c.get("mute"))
            pe.m.audio_device = o.audio_dev
        except Exception:
            pass
        o.eng._refresh()
        self.refresh_rows()
        QTimer.singleShot(1500, self._feeds_gc)

    def pip_stop(self, o, n):
        o.eng.pip_stop(n)
        self.refresh_rows()
        QTimer.singleShot(800, self._feeds_gc)

    def _feeds_gc(self):
        keep = {o.eng.cur.get("id") for o in self.outs if o.eng.cur is not None}
        for o in self.outs:
            keep |= {it.get("id") for it in o.eng.pip_items().values()}
        if self.stack.currentIndex() == 2 and self.pv_item is not None:
            keep.add(self.pv_item.get("id"))
        self.feeds.gc(keep)

    def stop_output(self, card):
        cur = card.eng.cur
        cd = (cur or {}).get("cd") if (cur or {}).get("is_countdown") else None
        if cd and cd.get("auto_start") and cd.get("on_play") == "resume" and cd.get("running"):
            self.cd_toggle(cur)                         # («On Play: Resume»: the count pauses with the output's Stop)
        fo = float(cur.get("fade_out") or 0) / 1000.0 if (cur is not None and cur.get("fade_out_on")) else 0.0

        def done():
            card.eng.stop()
            card.stopped()
            self.refresh_rows()
            QTimer.singleShot(500, self._feeds_gc)
        if fo > 0 and card.eng.opacity > 0.01:
            card.eng.fade(fo, 0.0, then=done)
        else:
            done()

    # ---- countdown
    def add_countdown(self):
        mins, ok = QInputDialog.getDouble(self, self.t("add_cd"), self.t("cd_minutes"), 5.0, 0.1, 6000.0, 1)
        if not ok:
            return
        name, ok = QInputDialog.getText(self, self.t("add_cd"), self.t("cd_name"), text=self.t("cd_default_name"))
        if not ok:
            return
        cd = P.cd_default()
        cd["total"] = float(mins) * 60.0
        it = self._new_item("", name=name.strip() or None, is_countdown=True, cd=cd, repeat=False)
        it["path"] = "countdown://" + it["id"]
        self.items.append(it)
        self.sel = len(self.items) - 1
        self.mark_dirty()
        self.refresh_rows()

    def cd_toggle(self, it):
        cd = it.get("cd") or {}
        now = time.monotonic()
        if cd.get("running"):
            cd["acc"], cd["running"] = P.cd_elapsed(cd, now), False
        else:
            cd["running"], cd["t0"] = True, now

    def cd_reset(self, it):
        cd = it.get("cd") or {}
        cd["acc"], cd["t0"] = 0.0, time.monotonic()

    def cd_set_time(self, it):
        cd = it.get("cd") or {}
        mins, ok = QInputDialog.getDouble(self, self.item_name(it), self.t("cd_minutes"), float(cd.get("total") or 300) / 60.0,
                                          0.1, 6000.0, 1)
        if ok:
            cd["total"] = float(mins) * 60.0
            self.mark_dirty()
            self.refresh_rows()

    # ---- selection, views, menu
    def _select(self, r):
        if r is None or r < 0:
            return
        changed = r != self.sel
        self.sel = r
        if changed:
            if self.stack.currentIndex() == 2:
                self._preview(r)
            self._ip_load(r)

    def _set_view(self, k, save=True):
        key = VIEWS[k] if 0 <= k < len(VIEWS) else "details"
        page = {"details": 0, "thumbs": 0, "icons": 1, "pp": 2, "presets": 3, "layers": 4}[key]
        self.stack.setCurrentIndex(page)
        pp, ps, ly = key == "pp", key == "presets", key == "layers"
        if not ps:
            self._ps_right_tab(0)
            sz = self.hsplit.sizes()
            if len(sz) == 3 and sz[1] < 200:
                W = sum(sz)
                self.hsplit.setSizes([W - 470, 470, 0])
        self.out_panel.setVisible(not (pp or ps))
        self.ps_right.setVisible(ps)
        self.lower.setVisible(not (pp or ps or ly))
        for w in self.pp_extra + [self.pp_bar2]:
            w.setVisible(pp)
        self.pp_hint.setVisible(pp or ps or ly)
        self.pp_hint.setText(self.T("pp_hint" if pp else ("ps_hint" if ps else "ly_hint")))
        self.pp_hint.setWordWrap(True)
        self.up_btn.setVisible(not ly)
        self.down_btn.setVisible(not ly)
        if ps:
            W = sum(self.hsplit.sizes())
            self.hsplit.setSizes([W - 330, 0, 330])
            self._ps_rebuild()
            QTimer.singleShot(0, self._src_fill)
        if ly:
            self._ly_rebuild()
            self._ly_redraw()
            QTimer.singleShot(0, self._src_fill)
        self.group_btn.setVisible(not (pp or ps or ly))  # (Preview / Program has its own «+ Group» above the tiles)
        self.view_btn.setText(f"{self.T('btn_view')}: {self.T('view_' + key)} ▾")
        if save:
            save_cfg({"qt_view": key})
        if pp:
            self._pp_fill()
            self._preview(self.sel)
        else:
            self.pv_eng.stop()
            self.pv_item = None
            QTimer.singleShot(500, self._feeds_gc)
        self.refresh_rows()

    def _preview(self, r):
        if not (0 <= r < len(self.items)):
            return
        it = self.items[r]
        self.pv_item = it
        self.pv_name.setText(self.item_name(it))
        if it.get("is_countdown"):
            self.pv_eng.start_synth(lambda it=it: draw_countdown(it, 960, 540), fps=5)
        elif it.get("is_capture") and P.cap_is_direct(it):
            self.pv_eng.start_synth(lambda n=self.item_name(it): waiting_picture(self.t("pv_device"), n), fps=1)
        elif is_live_item(it):
            self._live_on(self.pv_eng, it, 2)
        else:
            self.pv_eng.play(it.get("path") or "", loop=True)
        QTimer.singleShot(1500, self._feeds_gc)

    def take(self):
        if 0 <= self.sel < len(self.items):
            self.play_item(self.items[self.sel])

    def _menu(self, w, pos):
        if w is self.table:
            r = self.table.rowAt(pos.y())
        else:
            wi = w.itemAt(pos)
            r = w.row(wi) if wi is not None else -1
        if not (0 <= r < len(self.items)):
            return
        self.sel = r
        it = self.items[r]
        m = QMenu(self)
        m.addAction("▶  " + self.t("play"), lambda: self.play_row(r))
        m.addAction("✎  " + self.t("rename"), lambda: self.rename(r))
        m.addSeparator()
        m.addAction(("✓ " if it.get("fade_in_on") else "") + self.t("fade_in") + "…", lambda: self.ask_fade(it, "fade_in"))
        m.addAction(("✓ " if it.get("fade_out_on") else "") + self.t("fade_out") + "…", lambda: self.ask_fade(it, "fade_out"))
        if it.get("is_ndi"):
            m.addSeparator()
            a = m.addAction(self.t("ndi_lowlat"), lambda: (it.__setitem__("ndi_lowlat", not it.get("ndi_lowlat")), self.mark_dirty()))
            a.setCheckable(True)
            a.setChecked(bool(it.get("ndi_lowlat")))
            a = m.addAction(self.t("ndi_lowbw"), lambda: (it.__setitem__("ndi_low_bw", not it.get("ndi_low_bw")), self.mark_dirty()))
            a.setCheckable(True)
            a.setChecked(bool(it.get("ndi_low_bw")))
        if it.get("is_countdown"):
            m.addSeparator()
            m.addAction("⏯  " + self.t("cd_toggle"), lambda: self.cd_toggle(it))
            m.addAction("↺  " + self.t("cd_reset"), lambda: self.cd_reset(it))
            m.addAction("⏱  " + self.t("cd_set"), lambda: self.cd_set_time(it))
        m.addSeparator()
        m.addAction("✕  " + self.t("delete"), self.delete_selected)
        m.exec(w.viewport().mapToGlobal(pos))

    def rename(self, r):
        if not (0 <= r < len(self.items)):
            return
        it = self.items[r]
        name, ok = QInputDialog.getText(self, self.t("rename"), self.t("cd_name"), text=self.item_name(it))
        if ok:
            it["name"] = name.strip() or None
            self.mark_dirty()
            self.refresh_rows()

    def ask_fade(self, it, key):
        cur = float(it.get(key) or 0) / 1000.0 if it.get(key + "_on") else 0.0
        secs, ok = QInputDialog.getDouble(self, self.t(key), self.t("fade_secs"), cur or 1.0, 0.0, 60.0, 1)
        if ok:
            it[key], it[key + "_on"] = int(round(secs * 1000)), secs > 0          # (milliseconds, like the show file)
            self.mark_dirty()
            self.refresh_rows()

    def play_selected_on(self, card):
        it = self._pick_for(card)
        if it is not None:
            self.play_item(it, out=card)

    def toggle_pause_selected(self):
        r = self.sel
        if 0 <= r < len(self.items):
            o = self.out_by_num(self.items[r].get("output"))
            if o is not None and o.eng.cur is not None:
                o.eng.toggle_pause()

    def step(self, card, d):
        own = self.own_items(card.num)
        if not own:
            return
        cur = card.eng.cur
        if self.shuffle_cfg.get(card.num, "off") != "off":
            x = self._shuffle_pick(cur, restrict=own) if d > 0 else (self._history_back(cur) if cur else None)
            if x is not None:
                self.play_item(x, out=card)
            return
        k = next((i for i, it in enumerate(own) if it is cur), -1)
        j = (k + d) % len(own) if k >= 0 else (0 if d > 0 else len(own) - 1)
        self.play_item(own[j], out=card)

    def on_ended(self, card):
        cur = card.eng.cur
        if cur is None:
            return
        if cur.get("fl") or cur.get("is_countdown"):
            return                                      # (Freeze last / a countdown: the last picture stays)
        nxt = self._target(cur)
        if nxt is not None and any(o is not card and o.eng.cur is nxt for o in self.outs):
            nxt = None                                  # (already playing on another output)
        if nxt is None:
            card.eng.stop()
            card.stopped()
            self.refresh_rows()
            return
        ms = int(cur.get("ms") or 0)

        def go(target=nxt):
            elsewhere = self.out_by_num(target.get("output")) is not card
            self.play_item(target)
            if elsewhere:
                card.eng.stop()
                card.stopped()
                self.refresh_rows()
        if ms > 0:                                      # the item's pause before the next one (black meanwhile)
            card.eng.stop()
            card.stopped()
            QTimer.singleShot(ms, go)
        else:
            go()

    def _target(self, item):
        """The item that follows `item` (its «Next»), like the classic interface: Next / Previous / First / Last stay on the same
        output (wrapping), a link goes to that item, Shuffle picks one of the output."""
        mode, items = item.get("next", "none"), self.items
        n = len(items)
        cur = next((k for k, x in enumerate(items) if x is item), None)
        if mode == "none" or not n or cur is None:
            return None
        outnum = item.get("output")
        shuf = self.shuffle_cfg.get(outnum, "off") if isinstance(outnum, int) else "off"
        if mode in ("next", "prev") and shuf != "off":
            return self._shuffle_pick(item) if mode == "next" else self._history_back(item)
        if mode not in NEXT_WORDS:
            return self.item_by_id(mode)
        k = {"prev": cur - 1 if cur > 0 else n - 1, "first": 0, "last": n - 1}.get(mode, cur + 1 if cur + 1 < n else 0)
        step = -1 if mode in ("prev", "last") else 1
        allow_self = mode in ("first", "last")
        for _ in range(n):
            x = items[k % n]
            if not x.get("is_group") and x.get("output") == outnum and (allow_self or x is not item):
                return x
            k = (k + step) % n
        return None

    def _shuffle_pick(self, cur, restrict=None):
        import random
        outnum = cur.get("output") if cur is not None else None
        mine = [x for x in self.items if x.get("output") == outnum and not x.get("is_group")]
        if restrict is not None:
            mine = [x for x in mine if x in restrict] or list(restrict)
        if self.shuffle_cfg.get(outnum) == "selected":
            selected = self._selected_items()
            mine = [x for x in mine if x in selected] or mine
        if not mine:
            return None
        pool = [x for x in mine if x["id"] not in self.played and x is not cur]
        if not pool:
            self.played = {cur["id"]} if cur is not None else set()
            pool = [x for x in mine if x is not cur] or mine
        return random.choice(pool)

    def _history_back(self, cur):
        h = self.history
        if cur is None or cur["id"] not in h:
            return None
        j = len(h) - 1 - h[::-1].index(cur["id"]) - 1
        while j >= 0:
            x = self.item_by_id(h[j])
            if x is not None and x.get("output") == cur.get("output"):
                self.history = h[:j]
                return x
            j -= 1
        return None

    def _selected_items(self):
        rows = {i.row() for i in self.table.selectedIndexes()}
        return [self.items[r] for r in sorted(rows) if 0 <= r < len(self.items)]

    def _add_item(self, it):
        self.items.append(it)
        self.sel = len(self.items) - 1
        self.mark_dirty()
        self.refresh_rows()
        self.status(self.t("st_added", n=1))
        return it

    def _add_cap(self, cap, name=None):
        cap = P.cap_clean(cap)
        if cap is None:
            QMessageBox.warning(self, self.t("title"), self.t("add_bad"))
            return None
        label = name or P.cap_label(cap)
        it = self._new_item(f"capture://{cap['kind']}/{label}", is_capture=True, cap=cap, name=str(label)[:80])
        return self._add_item(it)

    def add_camera(self):
        ff = find_ffmpeg()
        if not ff:
            QMessageBox.warning(self, self.t("title"), self.t("no_ffmpeg"))
            return
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            devs = P.dshow_devices(ff)
        finally:
            QApplication.restoreOverrideCursor()
        vids = [n for n, k in devs if k == "video"]
        auds = [n for n, k in devs if k == "audio"]
        if not vids:
            QMessageBox.information(self, self.t("title"), self.t("no_cams"))
            return
        name, ok = QInputDialog.getItem(self, self.t("add_cam"), self.t("pick_cam"), vids, 0, False)
        if not ok:
            return
        audio = ""
        if auds:
            a, ok = QInputDialog.getItem(self, self.t("add_cam"), self.t("pick_mic"), [self.t("none")] + auds, 0, False)
            if ok and a != self.t("none"):
                audio = a
        self._add_cap({"kind": "video", "device": name, "audio": audio}, name)

    def add_screen(self):
        mons = []
        try:
            from screeninfo import get_monitors
            mons = [(m.x, m.y, m.width, m.height) for m in get_monitors()]
        except Exception:
            for sc in QGuiApplication.screens():
                g, r = sc.geometry(), sc.devicePixelRatio()
                mons.append((int(g.x() * r), int(g.y() * r), int(g.width() * r), int(g.height() * r)))
        labels = [self.t("screen_all")] + [self.t("screen_n", n=i + 1, w=w, h=h) for i, (_x, _y, w, h) in enumerate(mons)]
        lab, ok = QInputDialog.getItem(self, self.t("add_screen"), self.t("pick_screen"), labels, 1 if len(labels) > 1 else 0, False)
        if not ok:
            return
        i = labels.index(lab)
        cap = {"kind": "screen", "device": lab, "fps": "30", "mouse": True}
        if i > 0:
            x, y, w, h = mons[i - 1]
            cap.update(x=x, y=y, w=w, h=h)
        self._add_cap(cap, lab)

    def add_window(self):
        wins = [t for _h, t in P.list_windows() if t.strip() and t != self.windowTitle()]
        if not wins:
            return
        title, ok = QInputDialog.getItem(self, self.t("add_window"), self.t("pick_window"), wins, 0, False)
        if ok:
            self._add_cap({"kind": "window", "title": title, "fps": "30", "mouse": True}, title)

    def add_isf_file(self):
        f, _ = QFileDialog.getOpenFileName(self, "ISF", "", "ISF (*.fs *.frag *.glsl *.txt)")
        if not f:
            return
        try:
            with open(f, encoding="utf-8", errors="replace") as fh:
                src = fh.read()
            P.isf_parse(src)
        except Exception as exc:
            QMessageBox.warning(self, "ISF", str(exc))
            return
        self._add_cap({"kind": "isf", "src": src, "path": f, "size": "1280x720", "fps": "30"},
                      os.path.splitext(os.path.basename(f))[0])

    def add_ndi(self):
        if not P.NDI.init():
            QMessageBox.warning(self, "NDI", self.t("no_ndi"))
            return
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            names = [n for n, _s in P.NDI.sources(2500)]
        finally:
            QApplication.restoreOverrideCursor()
        if not names:
            QMessageBox.information(self, "NDI", self.t("ndi_none"))
            return
        name, ok = QInputDialog.getItem(self, "NDI", self.t("pick_ndi"), names, 0, False)
        if ok:
            self._add_item(self._new_item("ndi://" + name, is_ndi=True, ndi_source=name, ndi_low_bw=False, ndi_lowlat=False,
                                          name=name))

    def add_stream(self):
        url, ok = QInputDialog.getText(self, self.t("add_stream"), "URL (HLS, RTSP, SRT, RTMP…):")
        if ok and url.strip():
            self._add_cap({"kind": "stream", "url": url.strip()})

    # ---- all outputs
    def blackout(self, on):
        for o in self.outs:
            if o.src is None:
                o.eng.blackout = bool(on)
                o.eng._refresh()
        self.acts["blackout"].setChecked(bool(on))

    def mute_all(self, on):
        for o in self.outs:
            if o.src is None:
                o.mute.setChecked(bool(on))
        self.acts["mute_all"].setChecked(bool(on))

    # ---- control API (Companion module «Multi-Monitor Player», scripts): same port and commands as the classic interface
    def start_api(self):
        c = load_cfg()
        self.api = None
        if c.get("api_on") is False:
            return
        port = c.get("api_port") if isinstance(c.get("api_port"), int) and 1024 <= c.get("api_port") <= 65535 else P.API_PORT
        try:
            self.api = P.ApiServer(port, c.get("api_lan") is not False, str(c.get("api_key") or ""), lambda: self._api_state,
                                   self._api_cmd)
            P.diag_log(f"qt: control API on port {port}")
        except OSError as exc:
            P.diag_log(f"qt: control API port {port} not available ({exc})")
        self._api_state = {}
        self._api_snapshot()

    def _api_item(self, q):
        name = str(q.get("name") or "").strip().lower()
        if name:
            names = [(k, self.item_name(it).lower()) for k, it in enumerate(self.items)]
            k = next((k for k, n in names if n == name), None)
            return k if k is not None else next((k for k, n in names if n.startswith(name)), None)
        try:
            i = int(float(q.get("item")))
        except (TypeError, ValueError):
            return None
        return i - 1 if 1 <= i <= len(self.items) else None

    def _api_cmd(self, cmd, q):
        """(HTTP thread) checks the request, runs it on the GUI thread. (ok, error)"""
        known = {"play", "next", "prev", "pause", "stop", "output", "volume", "mute", "blackout", "select", "go",
                 "select_next", "select_prev", "seek", "loop", "countdown"}
        if cmd not in known:
            return False, f"unknown command (use: {', '.join(sorted(known))})"
        if cmd in ("play", "select", "countdown", "loop") and (q.get("item") not in (None, "") or q.get("name")) \
                and self._api_item(q) is None:
            return False, "no such item (item = number in the list, name = its name or the start of it)"
        if q.get("output") not in (None, "", "0", "all") and cmd not in ("blackout", "select", "select_next", "select_prev",
                                                                           "countdown", "go"):
            try:
                n = int(float(q.get("output")))
            except (TypeError, ValueError):
                n = None
            if n is None or self.out_by_num(n) is None:
                return False, f"no output {q.get('output')}"
        self._api_q.put((cmd, dict(q)))
        QTimer.singleShot(0, self._api_run) if threading.current_thread() is threading.main_thread() else self.api_kick.emit()
        return True, ""

    def _api_run(self):
        while True:
            try:
                cmd, q = self._api_q.get_nowait()
            except queue.Empty:
                break
            try:
                self._api_do(cmd, q)
            except Exception as exc:
                P.diag_log(f"qt api {cmd}: {exc}")
        self._api_snapshot()

    def _api_do(self, cmd, q):
        def num(key):
            try:
                return float(q.get(key))
            except (TypeError, ValueError):
                return None

        def state(cur):
            v = str(q.get("state", "toggle")).lower()
            return (not cur) if v in ("toggle", "") else v in ("1", "on", "true", "yes")
        n = num("output")
        o = self.out_by_num(int(n)) if n else next((x for x in self.outs if x.src is None), None)
        if cmd in ("play", "select"):
            k = self._api_item(q)
            if k is None:
                if cmd == "play" and o is not None:
                    o._play_pause()
                return
            if cmd == "select":
                self.sel = k
                self.refresh_rows()
            else:
                self.play_row(k)
        elif cmd == "go":
            self.play_row(self.sel)
        elif cmd in ("select_next", "select_prev"):
            if self.items:
                self.sel = max(0, min(len(self.items) - 1, self.sel + (1 if cmd == "select_next" else -1)))
                self.refresh_rows()
                if self.stack.currentIndex() == 2:
                    self._preview(self.sel)
        elif cmd == "blackout":
            self.blackout(state(self.acts["blackout"].isChecked()))
        elif cmd == "mute" and q.get("output") in (None, "", "0", "all"):
            self.mute_all(state(self.acts["mute_all"].isChecked()))
        elif cmd == "countdown":
            k = self._api_item(q)
            if k is None:
                k = next((j for j, x in enumerate(self.items) if x.get("is_countdown")), None)
            if k is None or not self.items[k].get("is_countdown"):
                return
            it = self.items[k]
            cd = it["cd"]
            a = str(q.get("do") or "toggle").lower()
            if a == "toggle" or (a == "start" and not cd["running"]) or (a == "pause" and cd["running"]):
                self.cd_toggle(it)
            elif a in ("reset", "stop"):
                self.cd_reset(it)
                if a == "stop" and cd["running"]:
                    self.cd_toggle(it)
            elif a == "restart":
                self.cd_reset(it)
                if not cd["running"]:
                    self.cd_toggle(it)
            elif a == "set" and num("value") is not None:
                cd["total"] = max(1.0, num("value"))
            elif a == "add" and num("value") is not None:
                cd["acc"] = cd.get("acc", 0.0) - num("value")
        elif cmd == "loop":
            k = self._api_item(q)
            it = self.items[k] if k is not None else (o.eng.cur if o is not None else None)
            if it is not None:
                it["repeat"] = state(bool(it.get("repeat")))
                if o is not None and o.eng.cur is it:
                    o.eng.m.loop_file = "inf" if it["repeat"] else "no"
                self.refresh_rows()
        elif o is None:
            return
        elif cmd == "next":
            self.step(o, 1)
        elif cmd == "prev":
            self.step(o, -1)
        elif cmd == "pause":
            o._play_pause()
        elif cmd == "stop":
            self.stop_output(o)
        elif cmd == "output":
            o.on_btn.setChecked(state(o.on_btn.isChecked()))
        elif cmd == "volume":
            v, d = num("value"), num("delta")
            o.vol.setValue(int(max(0, min(100, v if v is not None else o.vol.value() + (d or 0)))))
        elif cmd == "mute":
            o.mute.setChecked(state(o.mute.isChecked()))
        elif cmd == "seek":
            dur = o.eng._pos[1]
            if q.get("pct") not in (None, "") and dur:
                o.eng.seek(dur * max(0.0, min(100.0, num("pct"))) / 100.0)
            elif num("value") is not None:
                o.eng.seek(max(0.0, num("value")))
            elif num("delta") is not None:
                o.eng.seek(max(0.0, o.eng._pos[0] + num("delta")))

    def _api_cd(self, it):
        cd = it.get("cd") or {}
        try:
            left, done = P.cd_value(cd, time.monotonic())
            return {"text": P.cd_fmt(left, cd["total"]), "secs": round(left, 1), "total": cd["total"],
                    "running": bool(cd["running"]), "done": bool(done), "mode": cd["mode"], "name": it.get("name") or "",
                    "total_text": P.cd_fmt(cd["total"], cd["total"]), "negative": bool(cd.get("negative")),
                    "on_air": any(o.eng.cur is it for o in self.outs)}
        except Exception:
            return None

    def _api_kind(self, it):
        for k, name in (("is_countdown", "countdown"), ("is_ndi", "ndi"), ("is_capture", "capture"), ("is_rtmp", "stream")):
            if it.get(k):
                return name
        return "file"

    def _api_snapshot(self):
        try:
            outs = []
            for o in self.outs:
                if o.src is not None:
                    continue
                it = o.eng.cur
                live = it is not None and is_live_item(it)
                pos, dur = (0.0, 0.0) if (it is None or live) else (o.eng._pos[0], o.eng._pos[1])
                cdv = self._api_cd(it) if it is not None and it.get("is_countdown") else None
                if cdv is not None:
                    tot, left = float(cdv["total"]), max(0.0, float(cdv["secs"]))
                    pos, dur = (tot - left if cdv["mode"] == "down" else left), tot
                rem = max(0.0, dur - pos)
                try:
                    paused = bool(o.eng.m.pause) and it is not None and o.eng.synth is None
                except Exception:
                    paused = False
                outs.append({"num": o.num, "name": o.name.text(), "color": o.color, "on": o.on_btn.isChecked(), "active": True,
                             "playing": it is not None and not paused, "paused": paused,
                             "item": self.item_name(it) if it else "",
                             "item_index": next((k + 1 for k, x in enumerate(self.items) if x is it), 0) if it else 0,
                             "live": live, "pos": round(pos, 2), "dur": round(dur, 2), "rem": round(rem, 2),
                             "pos_txt": fmt_t(pos), "rem_txt": "-" + fmt_t(rem), "dur_txt": fmt_t(dur),
                             "volume": o.vol.value(), "mute": o.mute.isChecked(), "rec": False, "rec_time": 0, "ndi": False,
                             "engine": "dual", "pips": {}, "vu": [0.0, 0.0], "vcam": False,
                             "pct": round(100.0 * pos / dur, 1) if dur > 0 else 0.0,
                             "repeat": bool(it.get("repeat")) if it else False, "kind": self._api_kind(it) if it else "",
                             "sigma": ""})
            self._api_state = {
                "app": "Multi-Monitor Player", "version": P.APP_BUILD, "release": P.APP_VERSION, "outputs": outs,
                "items": [{"index": k + 1, "name": self.item_name(it), "group": False, "output": it.get("output"),
                           "kind": self._api_kind(it), "repeat": bool(it.get("repeat")), "pip": 0,
                           "on_air": any(o.eng.cur is it for o in self.outs),
                           "cd": self._api_cd(it) if it.get("is_countdown") else None} for k, it in enumerate(self.items)],
                "vc": {"on": False, "participants": []},
                "mute_all": self.acts["mute_all"].isChecked(), "blackout": self.acts["blackout"].isChecked(),
                "selected": self.sel + 1 if 0 <= self.sel < len(self.items) else 0}
        except Exception as exc:
            P.diag_log(f"qt api snapshot: {exc}")

    # ---- show files
    def new_show(self):
        if not self._ask_keep():
            return
        for o in list(self.outs):
            o.close_()
            o.setParent(None)
        self.outs, self.items, self.show_path = [], [], None
        self.add_output()
        self.dirty = False
        self.refresh_rows()
        self._title()

    def _ask_keep(self):
        if not self.dirty:
            return True
        r = QMessageBox.question(self, self.t("title"), self.t("ask_save"),
                                 QMessageBox.Save | QMessageBox.Discard | QMessageBox.Cancel)
        if r == QMessageBox.Cancel:
            return False
        if r == QMessageBox.Save:
            return self.save_show()
        return True

    def ask_open(self):
        if not self._ask_keep():
            return
        f, _ = QFileDialog.getOpenFileName(self, self.t("open"), os.path.dirname(self.show_path or ""), f"{self.t('shows')} (*.mmp *.json)")
        if f:
            self.open_show(f)

    def open_show(self, path):
        try:
            with open(path, encoding="utf-8") as fh:
                d = json.load(fh)
        except Exception as exc:
            QMessageBox.warning(self, self.t("title"), str(exc))
            return
        for o in list(self.outs):
            o.close_()
            o.setParent(None)
        self.outs = []
        self._raw = d
        for spec in d.get("outputs") or []:
            self.add_output(spec)
        if not self.outs:
            self.add_output({"num": 1})
        self.items = []
        for raw in d.get("items") or []:
            if not isinstance(raw, dict):
                continue
            it = item_from_raw(raw, self._new_item(raw.get("path") or ""))
            if it is not None:
                self.items.append(it)
        ids = [it["id"] for it in self.items]
        gmap = {str(it.get("gid")): it["id"] for it in self.items if it.get("is_group") and it.get("gid") is not None}
        for it in self.items:                           # groups: the members point at their header (by the header's own id)
            if it.get("is_group"):
                continue
            g = it.get("group")
            it["group"] = gmap.get(str(g)) if g is not None else None
            sm = it.get("sim")
            it["sim"] = ids[sm - 1] if isinstance(sm, int) and not isinstance(sm, bool) and 1 <= sm <= len(ids) else "none"
        for it in self.items:                           # «next» = another item (its number in the file) -> its id
            nx = it.get("next")
            if isinstance(nx, int) and not isinstance(nx, bool):
                it["next"] = ids[nx - 1] if 1 <= nx <= len(ids) else "none"
        self.ly_data = ly_from_file(d.get("layers"), self.items)
        self.presets = ps_from_file(d.get("presets"), self.items)
        self._regroup_order()                           # (after the references by position in the file)
        self.ps_pv = {}
        self.show_path, self.dirty = path, False
        save_cfg({"qt_last_show": path})
        self._src_n = -1
        self.refresh_rows()
        self._title()
        self.status(self.t("st_opened", f=os.path.basename(path)))

    def save_show(self):
        if not self.show_path:
            return self.ask_save_as()
        return self._write(self.show_path)

    def ask_save_as(self):
        f, _ = QFileDialog.getSaveFileName(self, self.t("save_as"), self.show_path or "show.mmp", f"{self.t('shows')} (*.mmp)")
        if not f:
            return False
        if not f.lower().endswith(".mmp"):
            f += ".mmp"
        return self._write(f)

    def _write(self, path):
        base = dict(getattr(self, "_raw", None) or {})
        base.update({"app": P.APP_ID, "version": 4})        # (the classic interface's show format)
        outs = []
        for o in self.outs:
            outs.append(o.spec_out())
        base["outputs"] = outs
        pos = {it["id"]: k + 1 for k, it in enumerate(self.items)}
        base["items"] = [item_to_raw(it, pos) for it in self.items]
        base["layers"] = ly_to_file(self.ly_data, pos)
        base["presets"] = ps_to_file(self.presets, pos)
        try:
            tmp = path + ".tmp"
            with open(tmp, "w", encoding="utf-8") as fh:
                json.dump(base, fh, indent=1, ensure_ascii=False)
            os.replace(tmp, path)
        except Exception as exc:
            QMessageBox.warning(self, self.t("title"), str(exc))
            return False
        self.show_path, self.dirty = path, False
        save_cfg({"qt_last_show": path})
        self._title()
        self.status(self.t("st_saved", f=os.path.basename(path)))
        return True

    # ---- resources
    def _check_schedule(self):
        import datetime
        now = datetime.datetime.now()
        today = now.strftime("%Y-%m-%d")
        secs = now.hour * 3600 + now.minute * 60 + now.second
        for it in list(self.items):
            if not it.get("sched_on") or not it.get("sched") or it.get("sched_day") == today:
                continue
            if it.get("sched_dow") and now.weekday() not in it["sched_dow"]:
                continue
            t = P.parse_clock(it["sched"])
            if t is not None and 0 <= secs - t < 10:
                it["sched_day"] = today
                self.play_item(it)

    def _res_tick(self):
        self._check_schedule()
        for r, it in enumerate(self.items):
            if it.get("is_countdown") and (it.get("cd") or {}).get("running"):
                self._set_icon(r, self._icon_for(it))
        if not hasattr(self, "_rmon"):
            try:
                self._rmon = P.ResourceMonitor()
            except Exception:
                self._rmon = None
        v = getattr(self._rmon, "values", {}) if self._rmon is not None else {}
        th = P.THEMES[self.theme]
        for k, lb in self.res_lbls.items():
            x = v.get(k)
            if x is None:
                txt = f"{self.T('res_' + k)} —"
            elif isinstance(x, float) and x < 10:
                txt = f"{self.T('res_' + k)} {x:.1f}%"
            else:
                txt = f"{self.T('res_' + k)} {int(round(x))}%"
            if k == "net" and v.get("net_mbps") is not None:
                mb = v["net_mbps"]
                txt += f" · {mb:.1f} Mb/s" if mb < 100 else f" · {mb:.0f} Mb/s"
            if k == "disk" and v.get("disk_r") is not None:
                f_ = lambda z: f"{z:.1f}" if z < 100 else f"{z:.0f}"
                txt += f" · R {f_(v['disk_r'])} · W {f_(v['disk_w'])} MB/s"
            col = th["MUTED"] if x is None else ("#2fbf71" if x < 60 else ("#e6a700" if x < 85 else "#ef5350"))
            for lb_ in (lb, getattr(self, "ps_res", {}).get(k)):
                if lb_ is not None:
                    lb_.setText(txt)
                    lb_.setStyleSheet(f"color:{col}; font-size:8pt;")
        on = False
        try:
            now = time.time()
            on = any(now - (t[0] if isinstance(t, tuple) else t) <= 4 for t in self.api.httpd.seen.values())
        except Exception:
            pass
        self.api_lbl.setText(("● " if on else "○ ") + "Companion")
        self.api_lbl.setStyleSheet(f"color:{'white' if on else th['MUTED']}; background:{th['GREEN'] if on else th['PANEL']};"
                                   " font-weight:bold; padding:2px 8px;")
        self.web_lbl.setStyleSheet(f"color:{th['MUTED']}; background:{th['PANEL']}; font-weight:bold; padding:2px 8px;")

    def closeEvent(self, e):
        if not self._ask_keep():
            e.ignore()
            return
        for o in self.outs:
            o.close_()
        self.pv_eng.close()
        self.feeds.stop_all()
        if getattr(self, "api", None) is not None:
            self.api.stop()
        save_cfg({"qt_geom": bytes(self.saveGeometry().toHex()).decode("ascii")})
        e.accept()


def main():
    app = QApplication.instance() or QApplication(sys.argv)
    locale.setlocale(locale.LC_NUMERIC, "C")         # (libmpv needs it; Qt sets the user's locale)
    P.setup_diagnostics()
    P.diag_log("qt: interface start")
    w = MainWindow(sys.argv[1] if len(sys.argv) > 1 and os.path.isfile(sys.argv[1]) else None)
    w.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
