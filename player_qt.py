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
import ctypes
import json
import math
import locale
import os
import queue
import re
import sys
import threading
import io
import socket
import time
import urllib.request
import urllib.parse

try:
    import numpy as np
except ImportError:                                           # (NDI output, recording and camera need it)
    np = None

from PySide6.QtCore import Qt, Signal, QObject, QTimer, QRectF, QRect, QSize, QPointF, QMimeData
from PySide6.QtGui import (QCursor, QFontMetricsF, QVector4D, QMatrix4x4, QAction, QColor, QGuiApplication, QIcon, QKeySequence, QOffscreenSurface, QOpenGLContext, QPainter,
                           QPixmap, QShortcut, QImage, QPen, QFont)
from PySide6.QtWidgets import (QRadioButton, QGroupBox, QTreeWidget, QTreeWidgetItem, QPlainTextEdit, QLayout, QAbstractItemView, QDialog, QDoubleSpinBox, QTabWidget, QApplication, QCheckBox, QComboBox, QFileDialog, QFrame, QGridLayout,
                               QHBoxLayout, QInputDialog, QLabel, QLineEdit, QListView, QSpinBox, QListWidget,
                               QListWidgetItem, QMainWindow, QMenu, QMessageBox, QPushButton, QStackedWidget,
                               QScrollArea, QSlider, QSplitter, QTableWidget, QTableWidgetItem, QHeaderView,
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
    QPushButton[kind="accent"]:disabled {{ background:#3a5a8c; color:#8fa6c8; }}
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
    QWidget#panel QPushButton[kind="accent"]:disabled {{ background:#3a5a8c; color:#8fa6c8; }}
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
    QRadioButton::indicator {{ width:11px; height:11px; border:1px solid {th['MUTED']}; border-radius:6px; background:{th['ENTRY_BG']}; }}
    QRadioButton::indicator:checked {{ background:qradialgradient(cx:0.5, cy:0.5, radius:0.5, fx:0.5, fy:0.5, stop:0 {th['ACCENT']},
        stop:0.5 {th['ACCENT']}, stop:0.62 {th['ENTRY_BG']}, stop:1 {th['ENTRY_BG']}); }}
    QRadioButton:disabled {{ color:{th['MUTED']}; }}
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
SOFT_GL = [None]                                              # True on a software OpenGL renderer (llvmpipe…)


class OutputEngine(QObject):
    """One output's picture, made ONCE into an OpenGL texture that every view of the output shows: an mpv player (mpv render
    API into a framebuffer) or, for the items the app draws itself (countdown…), a picture painted by Qt. It also does the
    fades: the views draw the texture with self.opacity (over black) and the volume follows it."""
    tp_res_fn = staticmethod(lambda it: (1280, 720))   # (the teleprompter's script size: set by the main window)
    frame = Signal()
    timepos = Signal(float, float)                    # position, duration
    state = Signal(bool, bool)                        # paused, idle
    ended = Signal()                                  # a file reached its end (not a Stop)
    cd_done = Signal()                                # a countdown shown here reached zero

    def __init__(self, muted=False):
        super().__init__()
        self.surf = QOffscreenSurface()               # each output's renderer: its own OpenGL context, in the app's share group
        self.surf.create()
        self.ctx = QOpenGLContext()
        self.ctx.setShareContext(QOpenGLContext.globalShareContext())
        self.ctx.create()
        self.ctx.makeCurrent(self.surf)
        if SOFT_GL[0] is None:
            try:
                rn = str(self.ctx.functions().glGetString(0x1F01) or "").lower()        # GL_RENDERER
            except Exception:
                rn = ""
            SOFT_GL[0] = any(k in rn for k in ("llvmpipe", "softpipe", "swrast", "software", "basic render"))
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
        self.cd_item, self._cd_timer, self._cd_last = None, None, None
        self.pips = {}                                # PiP layers over the picture: n -> {"eng", "rect" (x, y, w, h), "item"}
        self.xf = None                                # Output Transform (screen + monitors)
        self.testpat = None                           # the test pattern's mode (TP_MODES) while it is on
        self.tp_label, self.tp_t0 = "", 0.0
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
            v.update()                                # (the Output Tap is one of them: it only notes the new picture)

    def _on_time(self, name, value):
        if name == "time-pos":
            self._pos[0] = float(value or 0)
        else:
            self._pos[1] = float(value or 0)
        if self.synth is None and self.cd_item is None:      # (a countdown has no file time: 00:00 as before)
            self.timepos.emit(self._pos[0], self._pos[1])

    def _on_state(self, name, value):
        if getattr(self, "_closing", False):
            return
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
        if getattr(self, "_closing", False):
            return                                      # (a frame queued before the player was closed)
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
            if SOFT_GL[0]:
                self.ctx.functions().glFinish()       # (software OpenGL: a flush alone left some pictures black)
            else:
                self.ctx.functions().glFlush()
            self.ctx.doneCurrent()                    # (left current, the next output's picture came out black)
        except Exception as exc:
            P.diag_log(f"qt render: {exc}")
            return
        self._refresh()

    # ---- countdown (classic look): a black picture (or the background image) and the classic ASS drawing over it
    def start_countdown(self, it, tfn):
        self._end_synth()
        self.cd_item, self._cd_last, self._cd_t = it, None, tfn
        cd = it.get("cd") or {}
        bg = cd.get("bg_image") or ""
        self.user_stop = True                         # (the background never «ends»)
        media = P.cd_end_media(cd) if P.cd_value(cd, time.monotonic())[1] else None
        if media == "video":                          # «video at the end»: plays once, with its sound, instead of the countdown
            self.cd_item = None
            try:
                self.m.command("osd-overlay", 1, "none", "")
                self.m.keep_open, self.m.loop_file = "yes", "no"
                self.m.start, self.m.end = "none", "none"
                self.m.pause = False
                self.m.play(cd["end_video"])
            except Exception as exc:
                P.diag_log(f"qt countdown end video: {exc}")
            self.state.emit(False, False)
            return
        if media == "logo":
            bg = cd["end_logo"]
        try:
            self.m.keep_open = "no"
            self.m.loop_file = "inf"
            self.m.image_display_duration = "inf"
            self.m.start, self.m.end = "none", "none"
            self.m.pause = False
            if bg and (media == "logo" or not cd.get("transparent")) and os.path.isfile(bg):
                self.m.play(bg)
            else:
                src = "color=c=black@0.0:s=1920x1080:r=25,format=rgba" if cd.get("transparent") else "color=c=black:s=1920x1080:r=25"
                self.m.play("av://lavfi:" + src)
        except Exception as exc:
            P.diag_log(f"qt countdown: {exc}")
        if self._cd_timer is None:
            self._cd_timer = QTimer(self)
            self._cd_timer.timeout.connect(self._cd_tick)
        self._cd_timer.start(100)
        self._cd_tick()
        self.state.emit(False, False)
        self.timepos.emit(0.0, 0.0)

    def _cd_tick(self):
        it = self.cd_item
        if it is None:
            return
        cd = it.get("cd") or {}
        import datetime
        now = time.monotonic()
        left, done = P.cd_value(cd, now)
        if cd.get("running") and cd.get("mode") == "down" and done and not cd.get("negative"):
            cd["acc"], cd["running"] = cd["total"], False      # (reached zero: stops on 00:00, as the classic interface)
        if done and not cd.get("_done"):
            cd["_done"] = True
            self.cd_done.emit()
        elif not done:
            cd["_done"] = False
        T = self._cd_t
        if cd.get("tp") is not None:                    # teleprompter: its text (scrolled) at the script resolution
            rx, ry = OutputEngine.tp_res_fn(it)
            ass = P.tp_ass(cd["tp"], tp_lines_for(it, rx), rx, ry)
            if ass != self._cd_last:
                self._cd_last = ass
                try:
                    self.m.command("osd-overlay", 1, "ass-events", ass, rx, ry)
                except Exception:
                    pass
            return
        try:
            ass = P.cd_ass(cd, it.get("name") or "", now, "", wall=datetime.datetime.now(), days=T("cd_days"),
                           months=T("cd_months"), full=T("cd_full_date"))
        except Exception as exc:
            P.diag_log(f"qt countdown draw: {exc}")
            return
        if ass != self._cd_last:
            self._cd_last = ass
            try:
                self.m.command("osd-overlay", 1, "ass-events", ass, 1280, 720)
            except Exception:
                pass

    def _end_cd(self):
        if self.cd_item is None:
            return
        self.cd_item = None
        if self._cd_timer is not None:
            self._cd_timer.stop()
        try:
            self.m.command("osd-overlay", 1, "none", "")
            self.m.image_display_duration = "5"
        except Exception:
            pass

    # ---- painted items
    def start_synth(self, fn, fps=10):
        self._end_cd()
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

    def _end_ss(self):
        """A slideshow was on this player: its settings go (sound, image duration, effects, transition overlay)."""
        if not getattr(self, "_ss_on", False):
            return
        self._ss_on, self._ss_fx, self._ss_shown = False, None, None
        try:
            self.m.aid = "auto"
            self.m.image_display_duration = "5"
            self.m.command("vf", "remove", "@ssfx")
            self.m.command("osd-overlay", 2, "none", "")
        except Exception:
            pass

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
        self._end_cd()
        self._end_ss()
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
        self._end_cd()
        self._end_ss()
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
        self._closing = True                            # (no more frames / state reads: the player goes)
        try:
            self.rc.update_cb = None
        except Exception:
            pass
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
        m = self.m
        for name in ("time-pos", "duration"):
            try:
                m.unobserve_property(name, self._on_time)
            except Exception:
                pass
        for name in ("pause", "idle-active"):
            try:
                m.unobserve_property(name, self._on_state)
            except Exception:
                pass

        time.sleep(0.05)                                # (a callback already running finishes)
        try:
            m.terminate()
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
        dpr = self.devicePixelRatio()
        self._render(f, self.width() * dpr, self.height() * dpr, self.defaultFramebufferObject())

    def _render(self, f, W, H, target):
        """The output's finished picture (aspect, PiPs, transition, Output Transform) into framebuffer `target` (W x H): the
        views and the Output Tap (NDI, recording, camera) draw the very same way."""
        xf = self.eng.xf if (self.eng.xf and not P.xf_is_default(self.eng.xf) and self.use_xf) else None
        rot_ = getattr(self, "mv_rot", 0)
        if rot_:                                        # (a Multiview tile turned 90 / 180 / 270)
            xf = dict(xf or {"sx": 100, "sy": 100, "fh": False, "fv": False, "l": 0, "r": 0, "t": 0, "b": 0, "rot": 0})
            xf["rot"] = (xf.get("rot", 0) + rot_) % 360
        if xf is None:
            self._compose(f, W, H, target)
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
        f.glBindFramebuffer(0x8D40, target)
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
            self.bl.setOpacity(max(0.0, min(1.0, pp["eng"].opacity * pp["eng"].item_alpha)))
            cl, cr, ct, cb, rot = (pp.get("xf") or (0.0, 0.0, 0.0, 0.0, 0.0))[:5]
            if not any((cl, cr, ct, cb)) and abs(rot) < 0.01:
                self.bl.blit(pt[0], QOpenGLTextureBlitter.targetTransform(r, full), QOpenGLTextureBlitter.OriginTopLeft)
                continue
            # what is left after the cut stays where it was; turned clockwise about its own centre
            q = QRectF(r.x() + cl * r.width(), r.y() + ct * r.height(), r.width() * (1 - cl - cr), r.height() * (1 - ct - cb))
            src = QOpenGLTextureBlitter.sourceTransform(QRectF(cl * pt[1], ct * pt[2], pt[1] * (1 - cl - cr), pt[2] * (1 - ct - cb)),
                                                        QSize(int(pt[1]), int(pt[2])), QOpenGLTextureBlitter.OriginTopLeft)
            a_ = math.radians(rot)
            ca, sa = math.cos(a_), math.sin(a_)
            cx, cy, qw, qh = q.center().x(), q.center().y(), q.width(), q.height()
            m4 = QMatrix4x4(qw * ca / W, qh * sa / W, 0, 2 * cx / W - 1,
                            -qw * sa / H, qh * ca / H, 0, 1 - 2 * cy / H,
                            0, 0, 1, 0,
                            0, 0, 0, 1)
            self.bl.blit(pt[0], m4, src)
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
            moving = paint_testpat(p, self.width(), self.height(), self.eng.testpat, self.eng.tp_label,
                                   time.monotonic() - self.eng.tp_t0)
            p.end()
            if moving:
                QTimer.singleShot(16, self.update)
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


class _TapHost:
    """What VideoView's drawing code needs, without a widget: the Output Tap draws with the views' very own code."""
    _render = VideoView._render
    _compose = VideoView._compose

    def __init__(self, eng):
        self.eng, self.note, self.use_xf = eng, "tap", True
        self.bl = QOpenGLTextureBlitter()
        self._xfbo = None


class OutputTap(QObject):
    """An output's finished picture - exactly what its screen shows: aspect, PiPs, transitions, countdown, Output Transform, test
    pattern, blackout - drawn off screen at the output's resolution and read back from the graphics card ASYNCHRONOUSLY (two pixel
    buffers: the copy of one picture overlaps the drawing of the next, so the interface never waits for the card). Only while
    something uses it (NDI output, recording, virtual camera…); a picture that did not change is not read again."""

    def __init__(self, card):
        super().__init__(card)
        self.card = card
        self.users = set()
        self.dirty = True
        self._slot = None                             # (BGRA picture (h, w, 4), True): read by the senders' threads
        self.seq = 0
        self.ctx = None
        self._fbo = self._flip = None
        self._pbo, self._pbo_i, self._pbo_full, self._pbo_size = None, 0, [False, False], None
        self._gl = None
        self.timer = QTimer(self)
        self.timer.setTimerType(Qt.PreciseTimer)
        self.timer.timeout.connect(self._tick)
        self.size_value, self.fps_value = (1920, 1080), 30.0

    # (the engines call update() on their views: the tap only notes that the picture changed)
    def update(self):
        self.dirty = True

    def latest(self):
        return self._slot

    def use(self, who, on):
        if on:
            self.users.add(who)
        else:
            self.users.discard(who)
        if self.users and not self.timer.isActive():
            if self not in self.card.eng.views:
                self.card.eng.views.append(self)
            self.dirty = True
            self._retime()
        elif not self.users and self.timer.isActive():
            self.timer.stop()
            if self in self.card.eng.views:
                self.card.eng.views.remove(self)
            self._release()

    def _retime(self):
        self.fps_value = self.card.out_fps()
        self.timer.start(max(4, int(1000.0 / max(1.0, self.fps_value))))

    def _init(self):
        self.surf = QOffscreenSurface()
        self.surf.create()
        self.ctx = QOpenGLContext()
        self.ctx.setShareContext(QOpenGLContext.globalShareContext())
        self.ctx.create()
        self.ctx.makeCurrent(self.surf)
        self.host = _TapHost(self.card.eng)
        self.host.bl.create()
        try:
            from OpenGL import GL                     # (pixel buffers: the asynchronous read back)
            self._gl = GL
        except Exception as exc:
            P.diag_log(f"qt tap: no PyOpenGL ({exc}): synchronous read back")
            self._gl = None

    def _release(self):
        if self.ctx is None:
            return
        try:
            self.ctx.makeCurrent(self.surf)
            if self._pbo is not None and self._gl is not None:
                self._gl.glDeleteBuffers(2, self._pbo)
            self._fbo = self._flip = None
            self.host._xfbo = None
            self.host.bl.destroy()
            self.ctx.doneCurrent()
        except Exception:
            pass
        self.ctx, self._pbo, self._pbo_full = None, None, [False, False]

    def _tick(self):
        eng = self.card.eng
        size = self.card.out_size()
        fps = self.card.out_fps()
        if abs(fps - self.fps_value) > 0.01:
            self._retime()
        moving = (eng.testpat in ("motion", "sweep") or eng.tr is not None or eng._fade is not None
                  or any(pp["eng"]._fade is not None for pp in eng.pips.values()))
        if not (self.dirty or moving or size != self.size_value or any(self._pbo_full)):
            return
        self.dirty = False
        self.size_value = size
        W, H = size
        if eng.testpat is not None and not eng.blackout:
            img = QImage(W, H, QImage.Format_RGB32)
            p = QPainter(img)
            paint_testpat(p, W, H, eng.testpat, eng.tp_label, time.monotonic() - eng.tp_t0)
            p.end()
            self._put(self._from_qimage(img, W, H))
            return
        if eng.blackout:
            self._put(self._black(W, H))
            return
        try:
            if self.ctx is None:
                self._init()
            self.ctx.makeCurrent(self.surf)
            f = self.ctx.functions()
            if self._fbo is None or (self._fbo.width(), self._fbo.height()) != (W, H):
                self._fbo = QOpenGLFramebufferObject(W, H)
                self._flip = QOpenGLFramebufferObject(W, H)
                self._pbo_full = [False, False]
            self._fbo.bind()
            f.glViewport(0, 0, W, H)
            f.glClearColor(0, 0, 0, 1)
            f.glClear(0x4000)
            self.host._render(f, W, H, self._fbo.handle())
            # the picture turned top-down on the card (rows come back in screen order: no flip on the processor)
            self._flip.bind()
            f.glViewport(0, 0, W, H)
            bl = self.host.bl
            bl.bind()
            bl.setOpacity(1.0)
            bl.blit(self._fbo.texture(), QOpenGLTextureBlitter.targetTransform(QRectF(0, 0, W, H), QRect(0, 0, W, H)),
                    QOpenGLTextureBlitter.OriginTopLeft)
            bl.release()
            frame = self._read(f, W, H)
            self._flip.release()
            self.ctx.doneCurrent()
        except Exception as exc:
            P.diag_log(f"qt tap {self.card.name.text()}: {exc}")
            try:
                self.ctx.doneCurrent()
            except Exception:
                pass
            return
        if frame is not None:
            self._put(frame)

    def _read(self, f, W, H):
        GL = self._gl
        n = W * H * 4
        if GL is not None:
            try:
                if self._pbo is None or self._pbo_size != n:
                    if self._pbo is not None:
                        GL.glDeleteBuffers(2, self._pbo)
                    self._pbo = GL.glGenBuffers(2)
                    for b in self._pbo:
                        GL.glBindBuffer(GL.GL_PIXEL_PACK_BUFFER, b)
                        GL.glBufferData(GL.GL_PIXEL_PACK_BUFFER, n, None, GL.GL_STREAM_READ)
                    self._pbo_size, self._pbo_full = n, [False, False]
                i = self._pbo_i
                GL.glBindBuffer(GL.GL_PIXEL_PACK_BUFFER, self._pbo[i])
                GL.glPixelStorei(GL.GL_PACK_ALIGNMENT, 4)
                GL.glReadPixels(0, 0, W, H, GL.GL_BGRA, GL.GL_UNSIGNED_BYTE, ctypes.c_void_p(0))
                self._pbo_full[i] = True
                j = 1 - i
                self._pbo_i = j
                frame = None
                if self._pbo_full[j]:                 # the picture read at the previous tick: ready by now
                    GL.glBindBuffer(GL.GL_PIXEL_PACK_BUFFER, self._pbo[j])
                    ptr = GL.glMapBufferRange(GL.GL_PIXEL_PACK_BUFFER, 0, n, GL.GL_MAP_READ_BIT)
                    if ptr:
                        frame = np.frombuffer((ctypes.c_ubyte * n).from_address(int(ptr)), dtype=np.uint8).reshape(H, W, 4).copy()
                    GL.glUnmapBuffer(GL.GL_PIXEL_PACK_BUFFER)
                    self._pbo_full[j] = False
                GL.glBindBuffer(GL.GL_PIXEL_PACK_BUFFER, 0)
                return frame
            except Exception as exc:
                P.diag_log(f"qt tap: pixel buffers failed ({exc}): synchronous read back")
                self._gl = None
                try:
                    GL.glBindBuffer(GL.GL_PIXEL_PACK_BUFFER, 0)
                except Exception:
                    pass
        img = self._flip.toImage(False)               # (already top-down)
        return self._from_qimage(img, W, H)

    @staticmethod
    def _from_qimage(img, W, H):
        img = img.convertToFormat(QImage.Format_RGB32)
        ptr = img.constBits()
        a = np.frombuffer(ptr, dtype=np.uint8, count=img.sizeInBytes()).reshape(H, img.bytesPerLine())[:, :W * 4]
        f = a.reshape(H, W, 4).copy()
        f[:, :, 3] = 255
        return f

    def _black(self, W, H):
        b = np.zeros((H, W, 4), dtype=np.uint8)
        b[:, :, 3] = 255
        return b

    def _put(self, frame):
        self._slot = (frame, True)
        self.seq += 1


TP_SOLID = {"white": "#ffffff", "red": "#ff0000", "green": "#00ff00", "blue": "#0000ff", "black": "#000000", "grey": "#808080"}


def paint_testpat(p, CW, CH, mode, label, el):
    """The classic interface's test patterns (Test pattern menu), drawn over a CW x CH picture; `el` = seconds since it was turned
    on (the moving ones). True when the pattern moves (it is drawn again ~60 times per second)."""
    R = lambda u0, v0, u1, v1, col: p.fillRect(QRectF(u0, v0, u1 - u0, v1 - v0), QColor(col))
    c = max(16, int(round(min(CW, CH) / 9)))
    f = QFont(P.UI_FONT)
    if mode in TP_SOLID:
        p.fillRect(QRectF(0, 0, CW, CH), QColor(TP_SOLID[mode]))
        f.setPixelSize(int(max(10, min(28, c // 6)) * 1.33))
        p.setFont(f)
        p.setPen(QColor("#808080" if mode in ("white", "green") else "#c0c0c0"))
        p.drawText(QRectF(0, max(28, c // 2) - c / 2, CW, c), Qt.AlignCenter, label)
        return False
    p.fillRect(QRectF(0, 0, CW, CH), QColor("black"))

    def grid(col):
        lt = max(1, c // 60)
        k = 0
        while k * c <= CW:
            R(k * c - lt, 0, k * c + lt, CH, col)
            k += 1
        k = 0
        while k * c <= CH:
            R(0, k * c - lt, CW, k * c + lt, col)
            k += 1

    def bars(X0, Y0, BW, BH):
        for n, col in enumerate(("#bfbfbf", "#bfbf00", "#00bfbf", "#00bf00", "#bf00bf", "#bf0000", "#0000bf")):
            R(X0 + BW * n / 7, Y0, X0 + BW * (n + 1) / 7 + 0.5, Y0 + BH * 0.66, col)
        for n, col in enumerate(("#0000bf", "#131313", "#bf00bf", "#131313", "#00bfbf", "#131313", "#bfbfbf")):
            R(X0 + BW * n / 7, Y0 + BH * 0.66, X0 + BW * (n + 1) / 7 + 0.5, Y0 + BH * 0.75, col)
        for n in range(8):
            gv = int(round(255 * n / 7))
            R(X0 + BW * n / 8, Y0 + BH * 0.75, X0 + BW * (n + 1) / 8 + 0.5, Y0 + BH, QColor(gv, gv, gv))
    t = max(4, c // 12)
    moving = False
    if mode == "bars":
        bars(0, 0, CW, CH)
    elif mode == "ramp":
        steps = 64
        for row, (rr, gg, bb) in enumerate(((1, 1, 1), (1, 0, 0), (0, 1, 0), (0, 0, 1))):
            v0, v1 = CH * row / 4, CH * (row + 1) / 4
            for n in range(steps):
                gv = int(round(255 * n / (steps - 1)))
                R(CW * n / steps, v0, CW * (n + 1) / steps + 1, v1, QColor(gv * rr, gv * gg, gv * bb))
    elif mode == "checker":
        for j in range(int(CH // c) + 1):
            for i in range(int(CW // c) + 1):
                if (i + j) % 2 == 0:
                    R(i * c, j * c, i * c + c, j * c + c, "#ffffff")
    else:                                             # static / motion / sweep: grid, border, cross, bars in the middle
        grid("#5a5a5a" if mode == "sweep" else "#8a8a8a")
        for u0, v0, u1, v1 in ((0, 0, CW, t), (0, CH - t, CW, CH), (0, 0, t, CH), (CW - t, 0, CW, CH)):
            R(u0, v0, u1, v1, "#ff3030")
        R(CW / 2 - 2, 0, CW / 2 + 2, CH, "#30ff30")
        R(0, CH / 2 - 2, CW, CH / 2 + 2, "#30ff30")
        if mode != "sweep":
            bars((CW - CW / 3) / 2, (CH - CH / 4) / 2, CW / 3, CH / 4)
        if mode == "motion":
            moving = True
            tri = abs((el / 4.0) % 2.0 - 1.0)
            S = max(32, min(CW, CH) // 8)
            u = (CW - S) * tri
            R(u, (CH - S) * tri, u + S, (CH - S) * tri + S, "#ffffff")
            R(u, (CH - S) * (1 - tri), u + S, (CH - S) * (1 - tri) + S, "#2f80ff")
        elif mode == "sweep":                         # a diagonal line from corner to corner, slowly, with a fading trail
            moving = True
            span = CW + CH
            d0 = ((el / 12.0) % 1.0) * (span * 1.15)
            gap = span / 160.0
            lw = max(3, c // 10)
            n = 28
            p.setRenderHint(QPainter.Antialiasing)
            for k in reversed(range(n)):
                d = d0 - k * gap
                if d <= 0 or d >= span:
                    continue
                fv = (1 - k / n) ** 1.6
                gv = int(20 + 235 * fv)
                col = QColor(gv, gv, min(255, gv + 20)) if k else QColor("white")
                pen = QPen(col, lw if k else lw + 2)
                pen.setCapStyle(Qt.FlatCap)
                p.setPen(pen)
                ua, ub = max(0.0, d - CH), min(float(CW), d)
                p.drawLine(QPointF(ua, d - ua), QPointF(ub, d - ub))
    yt = max(4, c // 12)                              # the screen's own edges + its name
    pen = QPen(QColor("#ffd000"), yt)
    pen.setJoinStyle(Qt.MiterJoin)
    p.setPen(pen)
    p.setBrush(Qt.NoBrush)
    p.drawRect(QRectF(yt / 2, yt / 2, CW - yt, CH - yt))
    f.setPixelSize(int(max(12, min(40, c // 5)) * 1.33))
    f.setBold(True)
    p.setFont(f)
    p.drawText(QRectF(0, max(28, c // 2) - c / 2, CW, c), Qt.AlignCenter, label)
    return moving

class CountdownWindow(QDialog):
    """The countdown's settings window: the classic interface's panel, section by section (the same keys, the same values)."""

    def __init__(self, win, it):
        super().__init__(win)
        self.win, self.it = win, it
        T = win.T
        cd = it.setdefault("cd", P.cd_default())
        self.cd = cd
        self.setWindowTitle(T("cd_title").format(name=it.get("name") or "Countdown"))
        self.setWindowFlag(Qt.WindowType.Tool, True)
        sh = max(480, min(900, (QGuiApplication.primaryScreen().availableGeometry().height() if QGuiApplication.primaryScreen() else 900) - 90))
        self.resize(560, sh)
        self.setMinimumSize(420, 320)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        sc = QScrollArea()
        sc.setWidgetResizable(True)
        sc.setFrameShape(QFrame.Shape.NoFrame)
        outer.addWidget(sc)
        body = QWidget()
        sc.setWidget(body)
        v = QVBoxLayout(body)
        v.setContentsMargins(14, 14, 14, 14)
        v.setSpacing(4)
        self.big = QLabel("00:00")
        f = QFont()
        f.setPointSize(48)
        f.setBold(True)
        self.big.setFont(f)
        self.big.setAlignment(Qt.AlignmentFlag.AlignCenter)
        v.addWidget(self.big)

        def row(parent_layout):
            h = QHBoxLayout()
            h.setSpacing(6)
            parent_layout.addLayout(h)
            return h

        def chk(text, key, lay, cb=None):
            c = QCheckBox(text)
            c.setChecked(bool(cd.get(key)))
            c.toggled.connect(lambda on, k=key: (cd.__setitem__(k, bool(on)), cb() if cb else None, self.changed()))
            lay.addWidget(c)
            return c

        def radios(lay, key, pairs, cb=None):
            from PySide6.QtWidgets import QRadioButton, QButtonGroup
            grp = QButtonGroup(self)
            for val, text in pairs:
                rb = QRadioButton(text)
                rb.setChecked(cd.get(key) == val)
                rb.toggled.connect(lambda on, k=key, x=val: on and (cd.__setitem__(k, x), cb() if cb else None, self.changed()))
                grp.addButton(rb)
                lay.addWidget(rb)
            setattr(self, "_grp_" + key, grp)
            return grp

        def spin(lay, key, lo, hi, step=1.0, width=70):
            s = QDoubleSpinBox()
            s.setRange(lo, hi)
            s.setDecimals(0 if float(step).is_integer() else 1)
            s.setSingleStep(step)
            s.setValue(float(cd.get(key) or 0))
            s.setFixedWidth(width)
            s.valueChanged.connect(lambda x, k=key: (cd.__setitem__(k, float(x)), self.changed()))
            lay.addWidget(s)
            return s

        def group(title):
            from PySide6.QtWidgets import QGroupBox
            g = QGroupBox(title)
            lay = QVBoxLayout(g)
            lay.setContentsMargins(6, 6, 6, 6)
            lay.setSpacing(3)
            v.addWidget(g)
            return lay

        def swatch(lay, key):
            from PySide6.QtWidgets import QColorDialog
            sw = QLabel()
            sw.setFixedSize(26, 18)

            def paint():
                sw.setStyleSheet(f"background:{cd.get(key) or '#000000'}; border:1px solid #888;")
            paint()
            lay.addWidget(sw)
            b = QPushButton("…")
            b.setFixedWidth(28)

            def pick():
                c = QColorDialog.getColor(QColor(cd.get(key) or "#000000"), self)
                if c.isValid():
                    cd[key] = c.name().lower()
                    paint()
                    self.changed(key == "bg_color")
            b.clicked.connect(pick)
            lay.addWidget(b)

        def file_row(lay, key, title, exts, test=None):
            h = row(lay)
            lbl = QLabel()

            def show():
                lbl.setText(os.path.basename(cd.get(key) or "") or T("cd_audio_none"))
            show()

            def pick():
                p_, _ = QFileDialog.getOpenFileName(self, title, "", f"{title} ({' '.join('*' + e for e in sorted(exts))});;{T('ft_all')} (*.*)")
                if p_:
                    cd[key] = p_
                    show()
                    self.changed(key in ("bg_image", "end_logo", "end_video"))

            def clear():
                cd[key] = ""
                show()
                self.changed(key in ("bg_image", "end_logo", "end_video"))
            h.addWidget(lbl, 1)
            b1 = QPushButton(T("cd_audio_pick"))
            b1.clicked.connect(pick)
            b2 = QPushButton(T("cd_audio_clear"))
            b2.clicked.connect(clear)
            h.addWidget(b1)
            h.addWidget(b2)
            if test:
                b3 = QPushButton(T("cd_audio_test"))
                b3.clicked.connect(lambda: self.win.cd_test_audio(cd.get(key)))
                b4 = QPushButton(T("cd_audio_stop"))
                b4.clicked.connect(self.win.cd_stop_audio)
                h.addWidget(b3)
                h.addWidget(b4)
            return h

        # ---- time
        h = row(v)
        h.addWidget(QLabel(T("cd_minutes")))
        self.v_min = QSpinBox()
        self.v_min.setRange(0, 5999)
        self.v_min.setValue(int(cd["total"]) // 60)
        h.addWidget(self.v_min)
        h.addSpacing(8)
        h.addWidget(QLabel(T("cd_seconds")))
        self.v_sec = QSpinBox()
        self.v_sec.setRange(0, 59)
        self.v_sec.setValue(int(cd["total"]) % 60)
        h.addWidget(self.v_sec)
        h.addSpacing(8)
        b = win.kbtn("cd_set", lambda: (self.v_min.value() * 60 + self.v_sec.value()) > 0 and
                     self.win.cd_control(it, "total", self.v_min.value() * 60 + self.v_sec.value()))
        h.addWidget(b)
        h.addStretch(1)
        h = row(v)
        for key, act, arg, kind in (("cd_start", "start", None, "accent"), ("cd_pause", "pause", None, ""),
                                    ("cd_reset", "reset", None, ""), ("−1 min", "shift", -60, ""), ("+1 min", "shift", 60, "")):
            if key.startswith("cd_"):
                b = win.kbtn(key, lambda _=False, a=act, x=arg: self.win.cd_control(it, a, x), kind)
            else:
                b = QPushButton(key)
                b.setFocusPolicy(Qt.NoFocus)
                b.clicked.connect(lambda _=False, a=act, x=arg: self.win.cd_control(it, a, x))
            h.addWidget(b)
            if act == "reset":
                h.addSpacing(12)
        h.addStretch(1)
        # ---- theme
        h = row(v)
        h.addWidget(QLabel(T("cd_theme")))
        self.th_keys = list(P.CD_THEMES)
        self.th_box = QComboBox()
        self.th_box.addItems([T("cd_th_" + k) for k in self.th_keys])
        cur = cd.get("theme", "classic")
        if cur in self.th_keys:
            self.th_box.setCurrentIndex(self.th_keys.index(cur))
        else:
            self.th_box.insertItem(0, T("cd_th_custom"))
            self.th_box.setCurrentIndex(0)
        self.th_box.activated.connect(self.apply_theme)
        h.addWidget(self.th_box)
        h.addStretch(1)
        if P.cda_scene(cd) is not None:
            hl = QLabel(T("cd_scene_hint"))
            hl.setWordWrap(True)
            hl.setProperty("kind", "hint")
            v.addWidget(hl)
        h = row(v)
        radios(h, "mode", (("down", T("cd_mode_down")), ("up", T("cd_mode_up"))))
        h.addStretch(1)
        chk(T("cd_negative"), "negative", v)
        g = group(T("cd_on_play"))
        h0 = QHBoxLayout()
        g.addLayout(h0)
        h = QHBoxLayout()
        g.addLayout(h)
        h.addSpacing(18)
        self._op = radios(h, "on_play", (("restart", T("cd_on_play_restart")), ("resume", T("cd_on_play_resume"))))
        h.addStretch(1)
        op_state = lambda: [rb.setEnabled(bool(cd.get("auto_start"))) for rb in self._op.buttons()]
        chk(T("cd_auto_start"), "auto_start", h0, op_state)
        op_state()
        chk(T("cd_show_name"), "show_name", v)
        # ---- clock
        g = group(T("cd_sec_show"))
        h = QHBoxLayout()
        g.addLayout(h)
        chk(T("cd_show_hour"), "show_hour", h)
        from PySide6.QtWidgets import QRadioButton, QButtonGroup
        g12 = QButtonGroup(self)
        for text, val in (("24h", False), ("AM/PM", True)):
            rb = QRadioButton(text)
            rb.setChecked(bool(cd.get("hour12")) == val)
            rb.toggled.connect(lambda on, x=val: on and (cd.__setitem__("hour12", x), self.changed()))
            g12.addButton(rb)
            h.addWidget(rb)
        self._g12 = g12
        h.addStretch(1)
        h = QHBoxLayout()
        g.addLayout(h)
        chk(T("cd_show_date"), "show_date", h)
        chk(T("cd_show_dow"), "show_dow", h)
        h.addStretch(1)
        h = QHBoxLayout()
        g.addLayout(h)
        h.addWidget(QLabel(T("cd_date_fmt")))
        self.dfmt = [("ymd", "YYYY/MM/DD"), ("mdy", "MM/DD/YYYY"), ("dmy", "DD/MM/YYYY"), ("full", T("cd_date_full"))]
        cb = QComboBox()
        cb.addItems([n for _k, n in self.dfmt])
        cb.setCurrentIndex(next((i for i, (k, _n) in enumerate(self.dfmt) if k == cd.get("date_fmt")), 0))
        cb.currentIndexChanged.connect(lambda i: (cd.__setitem__("date_fmt", self.dfmt[i][0]), self.changed()))
        h.addWidget(cb)
        h.addStretch(1)
        h = QHBoxLayout()
        g.addLayout(h)
        h.addWidget(QLabel(T("cd_main")))
        radios(h, "main", (("counter", T("cd_main_counter")), ("hour", T("cd_show_hour")), ("date", T("cd_show_date")),
                           ("dow", T("cd_show_dow"))))
        h.addStretch(1)
        # ---- bar
        g = group(T("cd_sec_bar"))
        h = QHBoxLayout()
        g.addLayout(h)
        radios(h, "bar", [(x, T("cd_bar_" + x)) for x in P.CD_BARS])
        h.addStretch(1)
        # ---- ring
        g = group(T("cd_sec_ring"))
        h = QHBoxLayout()
        g.addLayout(h)
        chk(T("cd_ring"), "ring", h)
        h.addSpacing(10)
        h.addWidget(QLabel(T("cd_ring_size")))
        spin(h, "ring_size", 30, 200, 5)
        h.addWidget(QLabel(T("cd_ring_width")))
        spin(h, "ring_width", 2, 150, 2)
        h.addStretch(1)
        h = QHBoxLayout()
        g.addLayout(h)
        h.addWidget(QLabel(T("cd_ring_dir")))
        radios(h, "ring_dir", (("cw", T("cd_ring_cw")), ("ccw", T("cd_ring_ccw"))))
        h.addStretch(1)
        h = QHBoxLayout()
        g.addLayout(h)
        h.addWidget(QLabel(T("cd_ring_fill")))
        radios(h, "ring_fill", [(x, T("cd_ring_f_" + x)) for x in P.CD_RING_FILLS])
        h.addStretch(1)
        chk(T("cd_ring_auto"), "ring_auto", g)
        h = QHBoxLayout()
        g.addLayout(h)
        h.addWidget(QLabel(T("cd_ring_color")))
        swatch(h, "ring_color")
        h.addSpacing(10)
        h.addWidget(QLabel(T("cd_ring_track")))
        swatch(h, "ring_track")
        h.addStretch(1)
        # ---- text and counter
        g = group(T("cd_sec_text"))
        gl = QGridLayout()
        g.addLayout(gl)
        from PySide6.QtWidgets import QFontComboBox
        for col, key, label in ((0, "counter_font", "cd_counter_font"), (2, "text_font", "cd_text_font")):
            gl.addWidget(QLabel(T(label)), 0, col)
            fc = QFontComboBox()
            fc.setEditable(True)
            fc.setCurrentText(cd.get(key) or "")
            fc.currentTextChanged.connect(lambda s_, k=key: (cd.__setitem__(k, re.sub(r"[{}\\,;]", "", s_)[:60]), self.changed()))
            fc.setMaximumWidth(170)
            gl.addWidget(fc, 0, col + 1)
        for col, key, label, lo, hi, st in ((0, "counter_size", "cd_counter_size", 20, 400, 5), (2, "text_size", "cd_text_size", 10, 150, 2)):
            gl.addWidget(QLabel(T(label)), 1, col)
            hh = QHBoxLayout()
            spin(hh, key, lo, hi, st)
            hh.addStretch(1)
            gl.addLayout(hh, 1, col + 1)
        for col, key, label in ((0, "counter_color", "cd_counter_color"), (2, "text_color", "cd_text_color")):
            gl.addWidget(QLabel(T(label)), 2, col)
            hh = QHBoxLayout()
            swatch(hh, key)
            hh.addStretch(1)
            gl.addLayout(hh, 2, col + 1)
        hh = QHBoxLayout()
        chk(T("cd_zero_red"), "zero_red", hh)
        gl.addLayout(hh, 3, 0, 1, 4)
        gl2 = QGridLayout()
        v.addLayout(gl2)
        gl2.addWidget(QLabel(T("cd_warn")), 0, 0)
        hh = QHBoxLayout()
        spin(hh, "warn", 0, 3600, 1)
        hh.addStretch(1)
        gl2.addLayout(hh, 0, 1)
        hh = QHBoxLayout()
        chk(T("cd_tension"), "tension", hh)
        gl2.addLayout(hh, 1, 0)
        hh = QHBoxLayout()
        spin(hh, "tension_s", 1, 600, 1)
        hh.addStretch(1)
        gl2.addLayout(hh, 1, 1)
        # ---- end
        g = group(T("cd_sec_end"))
        h = QHBoxLayout()
        g.addLayout(h)
        h.addWidget(QLabel(T("cd_end_text")))
        e = QLineEdit(cd.get("end_text") or "")
        e.setMaxLength(80)
        e.textChanged.connect(lambda s_: (cd.__setitem__("end_text", s_[:80]), self.changed()))
        h.addWidget(e, 1)
        h = QHBoxLayout()
        g.addLayout(h)
        for key, lbl, lo, hi in (("end_tx", "X %", 0, 100), ("end_ty", "Y %", 0, 100), ("end_tsize", "%", 20, 400)):
            h.addWidget(QLabel(lbl))
            spin(h, key, lo, hi, 1, 64)
        h.addStretch(1)
        for key, label, exts in (("end_logo", "cd_end_logo", P.IMAGE_EXT), ("end_video", "cd_end_video", P.VIDEO_EXT)):
            hh = QHBoxLayout()
            g.addLayout(hh)
            ll = QLabel(T(label))
            ll.setMinimumWidth(110)
            hh.addWidget(ll)
            file_row(hh, key, T(label), exts)
        hl = QLabel(T("cd_end_hint"))
        hl.setWordWrap(True)
        hl.setProperty("kind", "hint")
        g.addWidget(hl)
        # ---- messages
        g = group(T("cd_sec_msgs"))
        while len(cd.setdefault("msgs", [])) < 3:
            cd["msgs"].append({"min": 0.0, "text": "", "x": 50.0, "y": 96.0, "size": 100.0})
        for i_ in range(3):
            m_ = cd["msgs"][i_]
            h = QHBoxLayout()
            g.addLayout(h)
            h.addWidget(QLabel(T("cd_msg_at")))
            sm = QDoubleSpinBox()
            sm.setRange(0, 6000)
            sm.setDecimals(1)
            sm.setValue(float(m_.get("min") or 0))
            sm.setFixedWidth(70)
            sm.valueChanged.connect(lambda x, m=m_: (m.__setitem__("min", float(x)), self.changed()))
            h.addWidget(sm)
            h.addWidget(QLabel(T("cd_msg_min")))
            te = QLineEdit(m_.get("text") or "")
            te.setMaxLength(120)
            te.textChanged.connect(lambda s_, m=m_: (m.__setitem__("text", s_[:120]), self.changed()))
            h.addWidget(te, 1)
        hl = QLabel(T("cd_msg_hint"))
        hl.setWordWrap(True)
        hl.setProperty("kind", "hint")
        g.addWidget(hl)
        # ---- background
        g = group(T("cd_sec_bg"))
        h = QHBoxLayout()
        g.addLayout(h)
        swatch(h, "bg_color")
        self.bg_lbl = QLabel()
        h.addWidget(self.bg_lbl, 1)
        for text, fn in ((T("cd_bg_image"), self._pick_bg), (T("cd_bg_clear"), self._clear_bg)):
            b = QPushButton(text)
            b.clicked.connect(fn)
            h.addWidget(b)
        self._bg_show()
        h = QHBoxLayout()
        g.addLayout(h)
        h.addWidget(QLabel(T("cd_bg_opacity")))
        sl = QSlider(Qt.Orientation.Horizontal)
        sl.setRange(0, 100)
        sl.setValue(int(cd.get("bg_opacity", 100)))
        sl.valueChanged.connect(lambda x: (cd.__setitem__("bg_opacity", float(x)), self.changed()))
        h.addWidget(sl, 1)
        chk(T("cd_transparent"), "transparent", v, lambda: self.changed(True))
        hl = QLabel(T("cd_transparent_hint"))
        hl.setWordWrap(True)
        hl.setProperty("kind", "hint")
        v.addWidget(hl)
        # ---- sound
        g = group(T("cd_sec_audio"))
        file_row(g, "audio", T("cd_sec_audio"), P.AUDIO_EXT, test=True)
        g = group(T("cd_audio_run"))
        file_row(g, "audio_run", T("cd_audio_run"), P.AUDIO_EXT, test=True)
        # ---- layout
        g = group(T("cd_sec_layout"))
        self.lay_sp = {}
        for key, label, lo, hi in (("scale", "cd_scale", 20, 300), ("dx", "cd_pos_x", -640, 640), ("dy", "cd_pos_y", -360, 360)):
            h = QHBoxLayout()
            g.addLayout(h)
            ll = QLabel(T(label))
            ll.setMinimumWidth(110)
            h.addWidget(ll)
            sl = QSlider(Qt.Orientation.Horizontal)
            sl.setRange(lo, hi)
            sl.setValue(int(cd.get(key) or 0))
            sp = QSpinBox()
            sp.setRange(lo, hi)
            sp.setValue(int(cd.get(key) or 0))
            sl.valueChanged.connect(sp.setValue)
            sp.valueChanged.connect(sl.setValue)
            sp.valueChanged.connect(lambda x, k=key: (cd.__setitem__(k, float(x)), self.changed()))
            h.addWidget(sl, 1)
            h.addWidget(sp)
            self.lay_sp[key] = sp
        h = QHBoxLayout()
        g.addLayout(h)
        h.addStretch(1)
        b = QPushButton(T("cd_center"))
        b.clicked.connect(lambda: (self.lay_sp["dx"].setValue(0), self.lay_sp["dy"].setValue(0)))
        h.addWidget(b)
        b = QPushButton(T("cd_layout_reset"))
        b.clicked.connect(lambda: (self.lay_sp["scale"].setValue(100), self.lay_sp["dx"].setValue(0), self.lay_sp["dy"].setValue(0)))
        h.addWidget(b)
        v.addStretch(1)
        self.tm = QTimer(self)
        self.tm.timeout.connect(self.upd)
        self.tm.start(200)
        self.upd()

    def _bg_show(self):
        self.bg_lbl.setText(os.path.basename(self.cd["bg_image"]) if self.cd.get("bg_image") else self.win.T("cd_audio_none"))

    def _pick_bg(self):
        T = self.win.T
        exts = sorted(P.IMAGE_EXT | P.VIDEO_EXT | {".gif"})
        p_, _ = QFileDialog.getOpenFileName(self, T("cd_bg_image"), "",
                                            f"{T('ft_images')} / {T('ft_videos')} ({' '.join('*' + e for e in exts)});;{T('ft_all')} (*.*)")
        if p_:
            self.cd["bg_image"] = p_
            self._bg_show()
            self.changed(True)

    def _clear_bg(self):
        self.cd["bg_image"] = ""
        self._bg_show()
        self.changed(True)

    def apply_theme(self, i):
        T = self.win.T
        if self.th_box.count() > len(self.th_keys):      # («Personalizado» on top)
            i -= 1
        if not (0 <= i < len(self.th_keys)):
            return
        name = self.th_keys[i]
        cd = self.cd
        base, th = P.cd_default(), P.CD_THEMES[name]
        for key in P.CD_LOOK:
            cd[key] = th.get(key, base[key])
        cd["theme"] = name
        if th.get("tension"):
            cd["tension"] = True
        ends = {T(t_["end"]) for t_ in P.CD_THEMES.values() if t_.get("end")}
        if not cd.get("end_text") or cd["end_text"] in ends:
            cd["end_text"] = T(th["end"]) if th.get("end") else ""
        self.win.cd_reopen(self.it)
        self.win.mark_dirty()
        it, w = self.it, self.win
        self.close()
        QTimer.singleShot(10, lambda: w.open_cd_panel(it))       # (the window opens again with the theme's values)

    def changed(self, reopen=False):
        self.cd["_done"] = P.cd_value(self.cd, time.monotonic())[1]
        if reopen:
            self.win.cd_reopen(self.it)
        self.win.mark_dirty()

    def upd(self):
        cd = self.cd
        left, done = P.cd_value(cd, time.monotonic())
        self.big.setText(P.cd_fmt(left, cd["total"]))
        th = P.THEMES[self.win.theme]
        self.big.setStyleSheet(f"color:{th['RED'] if (done and cd['mode'] == 'down') else th['FG']}; font-size:64px; font-weight:bold;")

    def closeEvent(self, e):
        self.tm.stop()
        self.win.cd_wins.pop(self.it.get("id"), None)
        super().closeEvent(e)


class AboutDialog(QDialog):
    """«About»: the classic interface's window - the app, its build, updates, this computer's check, missing parts, help."""
    _upd = None
    _upd_state = {"busy": False}

    def __init__(self, win):
        super().__init__(win)
        self.win = win
        T = win.T
        pt = win.lang == "pt"
        self.TT = (lambda p_, e_: p_) if pt else (lambda p_, e_: e_)
        self.setWindowTitle(P._ico_split(T("btn_about"))[1])
        self.resize(780, 640)
        self.setMinimumSize(560, 360)
        th = P.THEMES[win.theme]
        self.th = th
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 8)
        sc = QScrollArea()
        sc.setWidgetResizable(True)
        sc.setFrameShape(QFrame.Shape.NoFrame)
        sc.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        outer.addWidget(sc, 1)
        ok = QPushButton("OK")
        ok.setFixedWidth(106)
        ok.clicked.connect(self.close)
        outer.addWidget(ok, 0, Qt.AlignmentFlag.AlignHCenter)
        body = QWidget()
        sc.setWidget(body)
        v = QVBoxLayout(body)
        v.setContentsMargins(14, 12, 14, 4)
        v.setSpacing(4)
        lb = QLabel(T("app_title"))
        lb.setStyleSheet("font-size:14pt; font-weight:bold;")
        v.addWidget(lb)
        lb = QLabel(T("credit"))
        lb.setStyleSheet("font-size:10pt; font-weight:bold;")
        v.addWidget(lb)
        try:
            src = sys.executable if P.FROZEN else os.path.abspath(P.__file__)
            built = time.strftime("%Y-%m-%d %H:%M", time.localtime(os.path.getmtime(src)))
        except OSError:
            built = "?"
        try:
            mpv_v = ".".join(str(x) for x in getattr(P.mpv, "MPV_VERSION", ()) or ()) or "?"
        except Exception:
            mpv_v = "?"
        import platform
        lb = QLabel(f"{'Versão' if pt else 'Version'}: {P.APP_VERSION}  •  Build: {P.APP_BUILD}  ({built})  •  Python {sys.version.split()[0]}"
                    f"  •  libmpv API {mpv_v}  •  Qt {__import__('PySide6').__version__}  •  {platform.platform(terse=True)}")
        lb.setProperty("kind", "hint")
        lb.setWordWrap(True)
        v.addWidget(lb)
        # ---- updates
        h = QHBoxLayout()
        v.addLayout(h)
        self.upd_lbl = QLabel("")
        self.upd_lbl.setWordWrap(True)
        h.addWidget(self.upd_lbl, 1)
        b = QPushButton(T("upd_check"))
        b.clicked.connect(lambda: (self.upd_msg(T("upd_checking")), self.upd_check()))
        h.addWidget(b)
        self.upd_btn = QPushButton(T("upd_now"))
        self.upd_btn.setProperty("kind", "accent")
        self.upd_btn.clicked.connect(self.upd_install)
        h.addWidget(self.upd_btn)
        h = QHBoxLayout()
        v.addLayout(h)
        cfg = load_cfg()
        c1 = QCheckBox(T("upd_auto"))
        c1.setChecked(cfg.get("upd_auto", True) is not False)
        c1.toggled.connect(lambda on: (save_cfg({"upd_auto": bool(on)}), on and self.upd_check()))
        h.addWidget(c1)
        h.addSpacing(16)
        c2 = QCheckBox(T("upd_pre"))
        c2.setChecked(self.upd_pre())
        c2.toggled.connect(lambda on: (save_cfg({"upd_pre": bool(on)}), self.upd_msg(T("upd_checking")), self.upd_check()))
        h.addWidget(c2)
        h.addStretch(1)
        v.addWidget(self._sep())
        # ---- this computer
        h = QHBoxLayout()
        v.addLayout(h)
        lb = QLabel(T("about_hw"))
        lb.setStyleSheet("font-weight:bold;")
        h.addWidget(lb)
        h.addStretch(1)
        c3 = QCheckBox(self.TT("Mostrar ao abrir a app", "Show when the app opens"))
        c3.setChecked(not cfg.get("splash_off"))
        c3.toggled.connect(lambda on: save_cfg({"splash_off": not on}))
        h.addWidget(c3)
        for key, fn in (("about_hw_again", self.hw_again), ("about_logs", self.open_logs), ("about_hw_copy", self.hw_copy)):
            b = QPushButton(T(key))
            b.clicked.connect(fn)
            h.addWidget(b)
        self.hw_grid = QGridLayout()
        self.hw_grid.setColumnStretch(2, 1)
        self.hw_grid.setVerticalSpacing(2)
        v.addLayout(self.hw_grid)
        # ---- missing parts
        self.dep_box = QVBoxLayout()
        v.addLayout(self.dep_box)
        v.addWidget(self._sep())
        from PySide6.QtWidgets import QPlainTextEdit
        tabs = QTabWidget()
        hl = QPlainTextEdit(T("hint"))
        hl.setReadOnly(True)
        hl.setStyleSheet(f"background:{th['PANEL']}; font-size:9pt; border:none; padding:8px;")
        tabs.addTab(hl, T("ur_help"))
        hw_ = QWidget()
        hv = QVBoxLayout(hw_)
        hv.setContentsMargins(6, 6, 6, 2)
        hb = QHBoxLayout()
        hh = QLabel(T("ur_hint"))
        hh.setProperty("kind", "hint")
        hh.setWordWrap(True)
        hb.addWidget(hh, 1)
        self.ub = win.kbtn("ur_undo", win.undo, "")
        self.ub.setText(P._ico_split(T("ur_undo"))[1] + "  (Ctrl+Z)")
        self.rb = win.kbtn("ur_redo", win.redo, "")
        self.rb.setText(P._ico_split(T("ur_redo"))[1] + "  (Ctrl+Shift+Z)")
        hb.addWidget(self.ub)
        hb.addWidget(self.rb)
        hb.addWidget(win.kbtn("ur_copy", lambda: QGuiApplication.clipboard().setText(
            "\n".join(f"{t_}  {x_}" for t_, x_ in (getattr(win, "_act_log", None) or []))), ""))
        hv.addLayout(hb)
        self.ht = QPlainTextEdit("")
        self.ht.setReadOnly(True)
        self.ht.setLineWrapMode(QPlainTextEdit.NoWrap)
        self.ht.setStyleSheet(f"background:{th['PANEL']}; font-size:9pt; border:none; padding:8px;")
        hv.addWidget(self.ht, 1)
        tabs.addTab(hw_, T("ur_hist"))
        self._hn = -1

        def hist_fill():
            log = list(getattr(win, "_act_log", None) or [])
            if len(log) != self._hn:
                self._hn = len(log)
                self.ht.setPlainText("\n".join(f"{t_}   {x_}" for t_, x_ in reversed(log)) if log else T("ur_empty"))
            self.ub.setEnabled(bool(win.__dict__.get("_ur_undo")))
            self.rb.setEnabled(bool(win.__dict__.get("_ur_redo")))
        self._htm = QTimer(self)
        self._htm.timeout.connect(hist_fill)
        self._htm.start(800)
        hist_fill()
        tabs.setMinimumHeight(220)
        v.addWidget(tabs, 1)
        if not P.HW_CHECK:
            self.hw_again()
        self.hw_fill()
        self.deps_fill()
        self.upd_show()
        st = AboutDialog._upd_state
        if not st.get("checked") or time.time() - st["checked"] > 300:
            self.upd_check()
        self.tm = QTimer(self)
        self.tm.timeout.connect(self._tick)
        self.tm.start(700)

    def _sep(self):
        f = QFrame()
        f.setFrameShape(QFrame.Shape.HLine)
        f.setStyleSheet(f"color:{self.th['BORDER'] if 'BORDER' in self.th else '#444'};")
        return f

    def _tick(self):
        if len(self._hw_seen) != len(P.HW_CHECK):
            self.hw_fill()

    # ---- updates
    def upd_pre(self):
        v_ = load_cfg().get("upd_pre")
        return bool(v_) if isinstance(v_, bool) else bool(re.search(r"alpha|beta|rc", P.APP_VERSION, re.I))

    def upd_msg(self, text):
        try:
            self.upd_lbl.setText(text)
        except RuntimeError:
            pass

    def upd_show(self):
        T, st, up = self.win.T, AboutDialog._upd_state, AboutDialog._upd
        if st.get("busy"):
            self.upd_btn.setEnabled(False)
            return
        if st.get("err"):
            self.upd_msg(T("upd_err").format(err=st["err"]))
        elif up is not None:
            self.upd_msg(T("upd_avail").format(name=up["name"], build="v" + ".".join(map(str, up["build"]))))
        elif st.get("checked"):
            self.upd_msg(T("upd_latest").format(build=P.APP_BUILD))
        else:
            self.upd_msg(T("upd_checking"))
        self.upd_btn.setEnabled(up is not None)

    def upd_check(self):
        st = AboutDialog._upd_state
        if st.get("checking"):
            return
        st["checking"] = True
        pre = self.upd_pre()
        res = {}

        def work():
            try:
                res["r"], res["e"] = P.upd_check(pre), ""
            except Exception as exc:
                res["r"], res["e"] = None, str(exc)[:160]
        th_ = threading.Thread(target=work, daemon=True, name="update-check")
        th_.start()
        tm = QTimer(self)

        def fin():
            if th_.is_alive():
                return
            tm.stop()
            st["checking"], st["checked"], st["err"] = False, time.time(), res.get("e", "")
            if not st["err"]:
                AboutDialog._upd = res.get("r")
            self.upd_show()
        tm.timeout.connect(fin)
        tm.start(200)

    def upd_install(self):
        import tempfile
        T, up, st = self.win.T, AboutDialog._upd, AboutDialog._upd_state
        if up is None or st["busy"]:
            return
        if QMessageBox.question(self, P._ico_split(T("btn_about"))[1],
                                T("upd_confirm").format(name=up["name"], build="v" + ".".join(map(str, up["build"])))) != QMessageBox.StandardButton.Yes:
            return
        st["busy"] = True
        self.upd_show()
        msg = {"t": None, "quit": False}

        def work():
            try:
                work_dir = tempfile.mkdtemp(prefix="mmp-update-")
                path = os.path.join(work_dir, up["file"])
                P._download(up["url"], path, progress=lambda d, t: msg.__setitem__(
                    "t", T("upd_dl").format(done=d // 1048576, total=(t or up["size"]) // 1048576)), timeout=60)
                if up["size"] and os.path.getsize(path) != up["size"]:
                    raise RuntimeError("incomplete download")
                msg["t"] = T("upd_prep")
                argv, elevate = P.upd_prepare(path, os.getpid())
                P.upd_launch(argv, elevate)
                msg["quit"] = True
            except Exception as exc:
                P.diag_log(f"update failed: {exc}")
                msg["t"] = T("upd_fail").format(err=str(exc)[:200])
            st["busy"] = False
        th_ = threading.Thread(target=work, daemon=True, name="update-install")
        th_.start()
        tm = QTimer(self)

        def poll():
            if msg["t"]:
                self.upd_msg(msg["t"])
            if msg["quit"]:
                tm.stop()
                self.win.close()
            elif not th_.is_alive():
                tm.stop()
        tm.timeout.connect(poll)
        tm.start(200)

    # ---- this computer
    def hw_again(self):
        P.HwSplash(None, visible=False)
        self._hw_seen = {}
        self.hw_fill()

    def hw_fill(self):
        g = self.hw_grid
        while g.count():
            w_ = g.takeAt(0).widget()
            if w_ is not None:
                w_.deleteLater()
        self._hw_seen = dict(P.HW_CHECK)
        for r, (key, lab) in enumerate(P.hw_check_rows(self.TT)):
            text, state = P.HW_CHECK.get(key, ("…", "wait"))
            col = {"ok": "#3ccf6e", "warn": "#f0b429", "bad": "#ff5050"}.get(state, self.th["MUTED"])
            ic = QLabel({"ok": "✓", "warn": "!", "bad": "✗"}.get(state, "…"))
            ic.setStyleSheet(f"color:{col}; font-weight:bold;")
            ic.setFixedWidth(18)
            g.addWidget(ic, r, 0, Qt.AlignmentFlag.AlignTop)
            ll = QLabel(lab)
            ll.setProperty("kind", "hint")
            g.addWidget(ll, r, 1, Qt.AlignmentFlag.AlignTop)
            vv = QLabel(text)
            vv.setWordWrap(True)
            g.addWidget(vv, r, 2, Qt.AlignmentFlag.AlignTop)

    def hw_copy(self):
        lines = [f"{lab}: {P.HW_CHECK.get(k, ('?', ''))[0]}" for k, lab in P.hw_check_rows(self.TT)]
        QGuiApplication.clipboard().setText(f"Multi-Monitor Player {P.APP_VERSION} (build {P.APP_BUILD})\n" + "\n".join(lines))

    def open_logs(self):
        import subprocess
        folder = os.path.dirname(P._LOG.get("path") or "") or os.path.join(P.app_data_dir(), "player_logs")
        try:
            if P.IS_WIN:
                os.startfile(folder)
            elif P.IS_MAC:
                subprocess.Popen(["open", folder])
            else:
                subprocess.Popen(["xdg-open", folder])
        except Exception as exc:
            QMessageBox.information(self, P._ico_split(self.win.T("btn_about"))[1], f"{folder}\n\n({exc})")

    # ---- missing parts + «Install»
    def deps_fill(self, busy=False, status=""):
        T = self.win.T
        box = self.dep_box
        while box.count():
            it_ = box.takeAt(0)
            w_ = it_.widget()
            if w_ is not None:
                w_.deleteLater()
            elif it_.layout() is not None:
                lay = it_.layout()
                while lay.count():
                    x = lay.takeAt(0).widget()
                    if x is not None:
                        x.deleteLater()
        miss = P.deps_missing()
        top = QHBoxLayout()
        box.addLayout(top)
        if not miss:
            lb = QLabel("✓  " + T("about_deps_ok"))
            lb.setStyleSheet("color:#3ccf6e;")
            top.addWidget(lb)
            top.addStretch(1)
            return
        lb = QLabel(T("about_deps_missing").format(n=len(miss)))
        lb.setStyleSheet("color:#f0b429; font-weight:bold;")
        top.addWidget(lb)
        top.addStretch(1)
        b = QPushButton(T("about_deps_install"))
        b.setProperty("kind", "accent")
        b.setEnabled(not busy)
        b.clicked.connect(lambda: self.deps_run(miss))
        top.addWidget(b)
        for _kind, _imp, name, why in miss:
            ll = QLabel(f"•  {name}  —  {why}")
            ll.setProperty("kind", "hint")
            ll.setWordWrap(True)
            box.addWidget(ll)
        self.dep_lbl = QLabel(status)
        self.dep_lbl.setProperty("kind", "hint")
        box.addWidget(self.dep_lbl)

    def deps_run(self, miss):
        T = self.win.T
        st = {"t": "", "end": False, "failed": [], "pip": False}
        self.deps_fill(busy=True)

        def work():
            for d in miss:
                st["t"] = f"{d[2]} …"
                err = P.deps_install_one(d, lambda t_: st.__setitem__("t", t_))
                P.diag_log(f"About › Install: {d[2]} -> {err or 'ok'}")
                if err:
                    st["failed"].append(f"{d[2]}: {err}")
                elif d[0] == "pip":
                    st["pip"] = True
            st["end"] = True
        threading.Thread(target=work, daemon=True, name="deps-install").start()
        tm = QTimer(self)

        def poll():
            try:
                self.dep_lbl.setText(st["t"])
            except RuntimeError:
                pass
            if not st["end"]:
                return
            tm.stop()
            self.deps_fill()
            self.hw_again()
            m = T("about_deps_done")
            if st["pip"]:
                m += "\n\n" + T("about_deps_restart")
            if st["failed"]:
                m += "\n\n" + T("about_deps_failed") + "\n" + "\n".join(st["failed"])
            QMessageBox.information(self, P._ico_split(T("btn_about"))[1], m)
        tm.timeout.connect(poll)
        tm.start(200)


class ShortcutsDialog(QDialog):
    """«Shortcuts» (the classic window): every key action, the list items' and the outputs' ones listed automatically; select one,
    «Set…» (or double click) and press the keys; «Clear», «Classic shortcuts», «Clear all», «Close»."""
    _inst = None
    QT2TK = {Qt.Key_PageUp: "Prior", Qt.Key_PageDown: "Next", Qt.Key_Comma: "comma", Qt.Key_Period: "period",
             Qt.Key_Escape: "Escape", Qt.Key_Return: "Return", Qt.Key_Enter: "Return", Qt.Key_Space: "Space", Qt.Key_Delete: "Delete",
             Qt.Key_Backspace: "BackSpace", Qt.Key_Minus: "minus", Qt.Key_Plus: "plus", Qt.Key_Up: "Up", Qt.Key_Down: "Down",
             Qt.Key_Left: "Left", Qt.Key_Right: "Right", Qt.Key_Home: "Home", Qt.Key_End: "End", Qt.Key_Tab: "Tab",
             Qt.Key_Insert: "Insert"}

    def __init__(self, win):
        super().__init__(win)
        self.win = win
        T = win.T
        self.capturing = None
        self.setWindowTitle(T("sc_title"))
        self.resize(640, 700)
        v = QVBoxLayout(self)
        v.setContentsMargins(12, 12, 12, 12)
        hl = QLabel(T("sc_hint"))
        hl.setWordWrap(True)
        hl.setProperty("kind", "hint")
        v.addWidget(hl)
        self.tbl = QTableWidget(0, 2)
        self.tbl.setHorizontalHeaderLabels([T("sc_col_action"), T("sc_col_key")])
        self.tbl.verticalHeader().setVisible(False)
        self.tbl.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.tbl.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.tbl.setSelectionMode(QAbstractItemView.SingleSelection)
        self.tbl.setShowGrid(False)
        self.tbl.setColumnWidth(0, 340)
        self.tbl.horizontalHeader().setStretchLastSection(True)
        self.tbl.cellDoubleClicked.connect(lambda *_a: self.capture())
        self.tbl.setFocusPolicy(Qt.NoFocus)
        v.addWidget(self.tbl, 1)
        self.status = QLabel("")
        self.status.setProperty("kind", "hint")
        v.addWidget(self.status)
        h = QHBoxLayout()
        h.addWidget(win.kbtn("sc_set", self.capture, "accent"))
        h.addWidget(win.kbtn("sc_clear", self.clear))
        h.addSpacing(10)
        h.addWidget(win.kbtn("sc_classic", self.classic))
        h.addWidget(win.kbtn("sc_clear_all", self.clear_all))
        h.addStretch(1)
        h.addWidget(win.kbtn("btn_close", self.close))
        v.addLayout(h)
        self.fill()

    def label(self, act):
        T, win = self.win.T, self.win
        if ":" not in act:
            return T("sc_a_" + act)
        kind, ref, op = act.split(":", 2)
        if kind == "in":
            k = next((j for j, x in enumerate(win.items) if x.get("uid") == ref), None)
            nm = win.item_name(win.items[k]) if k is not None else "?"
            return f"{'' if k is None else str(k + 1) + '. '}{nm}  ·  {T('sc_in_' + op[:3]) + (op[3:] if op.startswith('pip') else '')}"
        o = win.out_by_num(int(ref))
        return f"{o.name.text() if o is not None else ref}  ·  {T('sc_out_' + op)}"

    def fill(self):
        win, T = self.win, self.win.T
        th = P.THEMES[win.theme]
        cur = self.cur()
        rows = [(a, "    " if False else "") for a in P.SC_ACTIONS]
        ins = [it for it in win.items if not it.get("is_group")]
        if ins:
            rows.append(("hdr:in", ""))
        for it in ins:
            if not it.get("uid"):
                it["uid"] = os.urandom(5).hex()
            rows += [(f"in:{it['uid']}:{op}", "    ") for op in P.SC_IN_OPS]
        outs = [o for o in win.outs if o.src is None]
        if outs:
            rows.append(("hdr:out", ""))
        for o in outs:
            rows += [(f"out:{o.num}:{op}", "    ") for op in P.SC_OUT_OPS]
        self.acts = [a for a, _i in rows]
        self.tbl.setRowCount(len(rows))
        for r, (act, ind) in enumerate(rows):
            if act.startswith("hdr:"):
                a = QTableWidgetItem("— " + T("sc_hdr_" + act[4:]) + " —")
                a.setForeground(QColor(th["ACCENT"]))
                k = QTableWidgetItem("")
            else:
                a = QTableWidgetItem(ind + self.label(act))
                k = QTableWidgetItem("   ·   ".join(P.sc_label(c) for c in win.shortcuts.get(act, [])) or "—")
            self.tbl.setItem(r, 0, a)
            self.tbl.setItem(r, 1, k)
        if cur in self.acts:
            self.tbl.selectRow(self.acts.index(cur))

    def cur(self):
        r = self.tbl.currentRow()
        acts = getattr(self, "acts", [])
        if 0 <= r < len(acts) and not acts[r].startswith("hdr:") and self.tbl.selectionModel().hasSelection():
            return acts[r]
        return None

    def capture(self):
        act = self.cur()
        if act is None:
            self.status.setText(self.win.T("sc_pick"))
            return
        self.capturing = act
        self.status.setText(self.win.T("sc_press").format(a=self.label(act)))
        self.grabKeyboard()

    def keyPressEvent(self, e):
        if self.capturing is None:
            return super().keyPressEvent(e)
        k = e.key()
        if k in (Qt.Key_Control, Qt.Key_Shift, Qt.Key_Alt, Qt.Key_Meta, Qt.Key_AltGr, Qt.Key_CapsLock):
            return
        act, self.capturing = self.capturing, None
        self.releaseKeyboard()
        if k == Qt.Key_Escape and not e.modifiers():
            self.status.setText(self.win.T("sc_cancel"))
            return
        mods = []
        md = e.modifiers()
        ctrl, meta = Qt.ControlModifier, Qt.MetaModifier
        if P.IS_MAC:
            ctrl, meta = meta, ctrl                   # (Qt swaps Ctrl / Cmd on macOS)
        if md & ctrl:
            mods.append("Ctrl")
        if md & Qt.AltModifier:
            mods.append("Alt")
        if md & Qt.ShiftModifier:
            mods.append("Shift")
        if P.IS_MAC and md & meta:
            mods.append("Cmd")
        if k in self.QT2TK:
            key = self.QT2TK[k]
        elif Qt.Key_F1 <= k <= Qt.Key_F35:
            key = f"F{k - Qt.Key_F1 + 1}"
        elif Qt.Key_0 <= k <= Qt.Key_9 or Qt.Key_A <= k <= Qt.Key_Z:
            key = chr(k)
        else:
            key = (e.text() or "").upper() or QKeySequence(k).toString()
        if not key:
            return
        combo = "+".join(mods + [key])
        sc = {a: [c for c in lst if c != combo] for a, lst in self.win.shortcuts.items()}
        old = next((a for a, lst in self.win.shortcuts.items() if combo in lst and a != act), None)
        sc[act] = (list(sc.get(act, [])) + [combo])[-3:]
        self.win.sc_set(sc)
        self.fill()
        self.status.setText(self.win.T("sc_set_ok").format(k=P.sc_label(combo), a=self.label(act))
                            + (("  " + self.win.T("sc_moved").format(a=self.label(old))) if old else ""))

    def clear(self):
        act = self.cur()
        if act is not None:
            sc = dict(self.win.shortcuts)
            sc.pop(act, None)
            self.win.sc_set(sc)
            self.fill()

    def classic(self):
        if QMessageBox.question(self, self.win.T("sc_title"), self.win.T("sc_classic_ask")) == QMessageBox.StandardButton.Yes:
            self.win.sc_set(P.sc_classic())
            self.fill()

    def clear_all(self):
        if QMessageBox.question(self, self.win.T("sc_title"), self.win.T("sc_clear_all_ask")) == QMessageBox.StandardButton.Yes:
            self.win.sc_set({})
            self.fill()

    def closeEvent(self, e):
        if self.capturing is not None:
            self.releaseKeyboard()
        self.capturing = None
        ShortcutsDialog._inst = None
        super().closeEvent(e)


class TransformDialog(QDialog):
    """Output Transform (the classic interface's window): rotation + mirror, horizontal / vertical scale (linked), the cut of
    each edge, the hint, the output's own picture beside it, «Reset» and «Close»."""
    _open = {}

    @classmethod
    def open_for(cls, card):
        d = cls._open.get(id(card))
        if d is not None:
            d.raise_()
            d.activateWindow()
            return
        d = cls(card)
        cls._open[id(card)] = d
        d.show()

    def __init__(self, card):
        super().__init__(card.win)
        from PySide6.QtWidgets import QRadioButton, QButtonGroup
        self.card, win = card, card.win
        T = win.T
        self.setWindowTitle(f"{card.name.text()} — {P._ico_split(T('xf_title'))[1]}")
        self.setWindowFlag(Qt.WindowType.Tool, True)
        self.busy = False
        xf = dict(card.xf)
        g = QGridLayout(self)
        g.setContentsMargins(14, 14, 14, 14)
        g.setHorizontalSpacing(8)
        g.setVerticalSpacing(4)
        self.w = {}
        g.addWidget(QLabel(T("xf_rot")), 0, 0)
        rb = QHBoxLayout()
        rb.setSpacing(10)
        self.rot = QButtonGroup(self)
        for deg in (0, 90, 180, 270):
            r_ = QRadioButton(f"{deg}°")
            r_.setChecked(xf.get("rot", 0) == deg)
            self.rot.addButton(r_, deg)
            rb.addWidget(r_)
        self.rot.idToggled.connect(lambda _i, on: on and self._apply())
        for key, lab in (("fh", "co_flip_h"), ("fv", "co_flip_v")):
            c = QCheckBox(T(lab))
            c.setChecked(bool(xf.get(key)))
            c.toggled.connect(self._apply)
            rb.addWidget(c)
            self.w[key] = c
        rb.addStretch(1)
        g.addLayout(rb, 0, 1, 1, 2)

        def row(r, key, label, lo, hi):
            g.addWidget(QLabel(label), r, 0)
            sl = QSlider(Qt.Orientation.Horizontal)
            sl.setRange(int(lo), int(hi))
            sl.setFixedWidth(230)
            sp = QDoubleSpinBox()
            sp.setRange(lo, hi)
            sp.setDecimals(1)
            sp.setFixedWidth(86)
            sl.setValue(int(round(float(xf.get(key, 0)))))
            sp.setValue(float(xf.get(key, 0)))
            sl.valueChanged.connect(lambda x, s_=sp: abs(s_.value() - x) >= 1 and s_.setValue(float(x)))
            sp.valueChanged.connect(lambda x, s_=sl: s_.setValue(int(round(x))))
            sp.valueChanged.connect(lambda _x, k=key: self._changed(k))
            g.addWidget(sl, r, 1)
            g.addWidget(sp, r, 2)
            self.w[key] = sp
        row(1, "sx", T("xf_sx"), 10, 400)
        row(2, "sy", T("xf_sy"), 10, 400)
        self.link = QCheckBox(T("xf_link"))
        self.link.setChecked(abs(float(xf.get("sx", 100)) - float(xf.get("sy", 100))) < 0.5)
        g.addWidget(self.link, 3, 1)
        lb = QLabel(T("xf_crop"))
        lb.setStyleSheet("font-weight:bold;")
        g.addWidget(lb, 4, 0, 1, 3)
        for k, (key, lab) in enumerate((("t", "co_t"), ("b", "co_b"), ("l", "co_l"), ("r", "co_r"))):
            row(5 + k, key, T(lab), 0, 100)
        hl = QLabel(T("xf_hint"))
        hl.setWordWrap(True)
        hl.setProperty("kind", "hint")
        hl.setFixedWidth(470)
        hl.setMinimumHeight(hl.heightForWidth(470) + 6)
        g.addWidget(hl, 9, 0, 1, 3)
        g.setSizeConstraint(QLayout.SetFixedSize)                 # (not resizable, as the classic window)
        th = P.THEMES[win.theme]
        self.pv = VideoView(card.eng, T("xf_pv_none"))
        self.pv.setFixedSize(360, 203)
        self.pv.setStyleSheet(f"border:1px solid {th.get('BORDER', '#3a4656')};")
        g.addWidget(self.pv, 0, 3, 9, 1, Qt.AlignmentFlag.AlignTop)
        bar = QHBoxLayout()
        bar.addStretch(1)
        bar.addWidget(win.kbtn("xf_reset", self._reset))
        bar.addWidget(win.kbtn("btn_close", self.close))
        g.addLayout(bar, 10, 0, 1, 4)
        self.move(win.mapToGlobal(win.rect().topLeft()) + QPointF(80, 80).toPoint())

    def _changed(self, key):
        if self.busy:
            return
        if key in ("sx", "sy") and self.link.isChecked():
            other = self.w["sy" if key == "sx" else "sx"]
            self.busy = True
            other.setValue(self.w[key].value())
            self.busy = False
        self._apply()

    def _apply(self, *_a):
        if self.busy:
            return
        xf = {"rot": max(0, self.rot.checkedId()), "fh": self.w["fh"].isChecked(), "fv": self.w["fv"].isChecked()}
        for k in ("sx", "sy", "l", "r", "t", "b"):
            xf[k] = self.w[k].value()
        self.card.set_xf(P.xf_clean(xf))

    def _reset(self):
        d = P.xf_default()
        self.busy = True
        self.rot.button(0).setChecked(True)
        for k, wd in self.w.items():
            if k in ("fh", "fv"):
                wd.setChecked(False)
            else:
                wd.setValue(float(d[k]))
        self.busy = False
        self._apply()

    def closeEvent(self, e):
        TransformDialog._open.pop(id(self.card), None)
        if self.pv in self.card.eng.views:
            self.card.eng.views.remove(self.pv)
        super().closeEvent(e)

class PipSim(QWidget):
    """The simulated screen of the PiP window: the 4 PiP places (selected one solid, its corner handle); drag to move, drag the corner
    to resize, click another to select it."""
    COLS = ("#e74c3c", "#3498db", "#2ecc71", "#f1c40f")

    def __init__(self, dlg):
        super().__init__(dlg)
        self.dlg = dlg
        self.drag = {}
        self.setFixedSize(480, 270)
        self.setMouseTracking(False)

    def paintEvent(self, e):
        d = self.dlg
        o = d.cur_out()
        cw, ch = self.width() - 2, self.height() - 2
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.fillRect(self.rect(), QColor("#101010"))
        p.setPen(QPen(QColor(P.THEMES[d.win.theme]["MUTED"]), 1))
        p.drawRect(QRectF(0.5, 0.5, self.width() - 1, self.height() - 1))
        p.translate(1, 1)
        cfgs = o.pip_cfg
        on_items = o.eng.pip_items()
        f = QFont(P.UI_FONT)
        f.setPointSize(9)
        f.setBold(True)
        p.setFont(f)
        for n in range(1, 5):
            c = cfgs[n - 1]
            x, y, rw, rh = P.pip_rect(c)
            sel = n == d.sel
            col = QColor(self.COLS[n - 1])
            cl, cr, ct, cb, rot = P.pip_xf(c)[:5]
            if any((cl, cr, ct, cb)) or abs(rot) > 0.01:
                pen = QPen(col, 1, Qt.DotLine)
                p.setPen(pen)
                p.drawRect(QRectF(x * cw, y * ch, rw * cw, rh * ch))
            q = QRectF((x + cl * rw) * cw, (y + ct * rh) * ch, (rw - cl * rw - cr * rw) * cw, (rh - ct * rh - cb * rh) * ch)
            p.save()
            p.translate(q.center())
            p.rotate(rot)
            pen = QPen(col, 3 if sel else 1, Qt.SolidLine if sel else Qt.DashLine)
            p.setPen(pen)
            p.setBrush(Qt.NoBrush)
            p.drawRect(QRectF(-q.width() / 2, -q.height() / 2, q.width(), q.height()))
            if abs(rot) > 0.01:
                p.setPen(QPen(col, 4 if sel else 2))
                p.drawLine(QPointF(-q.width() / 2, -q.height() / 2), QPointF(q.width() / 2, -q.height() / 2))
            p.restore()
            p.setPen(col)
            txt = (f"PiP {n}" + ("  ●" if n in on_items else "") + ("  🔇" if c.get("mute") else "")
                   + (f"  ↻{rot:g}°" if abs(rot) > 0.01 else "") + ("  ✂" if any((cl, cr, ct, cb)) else ""))
            p.drawText(QPointF(x * cw + 6, y * ch + 16), txt)
            if sel and c.get("mode") != "full":
                p.fillRect(QRectF((x + rw) * cw - 7, (y + rh) * ch - 7, 7, 7), col)
        p.end()

    def mousePressEvent(self, e):
        d = self.dlg
        o = d.cur_out()
        cw, ch = self.width() - 2, self.height() - 2
        c = o.pip_cfg[d.sel - 1]
        fx, fy = (e.position().x() - 1) / cw, (e.position().y() - 1) / ch
        x, y, rw, rh = P.pip_rect(c)
        corner = c.get("mode") != "full" and abs(fx - (x + rw)) * cw < 12 and abs(fy - (y + rh)) * ch < 12
        inside = x <= fx <= x + rw and y <= fy <= y + rh
        if c.get("mode") == "full" or (not corner and not inside):
            for k in range(1, 5):                     # a click on another PiP selects it
                xx, yy, ww, hh = P.pip_rect(o.pip_cfg[k - 1])
                if k != d.sel and xx <= fx <= xx + ww and yy <= fy <= yy + hh:
                    d.select(k)
                    return
            return
        self.drag = {"fx": fx, "fy": fy, "rect": (x, y, rw, rh), "corner": corner}

    def mouseMoveEvent(self, e):
        if not self.drag:
            return
        d = self.dlg
        o = d.cur_out()
        cw, ch = self.width() - 2, self.height() - 2
        c = o.pip_cfg[d.sel - 1]
        x, y, rw, rh = self.drag["rect"]
        dx, dy = (e.position().x() - 1) / cw - self.drag["fx"], (e.position().y() - 1) / ch - self.drag["fy"]
        if self.drag["corner"]:
            c["w"] = max(0.05, min(1.0 - x, rw + dx))
            c["h"] = max(0.05, min(1.0 - y, rh + dy))
            c["x"], c["y"] = x, y
        else:
            c["x"] = max(0.0, min(1.0 - rw, x + dx))
            c["y"] = max(0.0, min(1.0 - rh, y + dy))
        c["align"] = "custom"
        d.apply_live()
        d.load_fields()

    def mouseReleaseEvent(self, e):
        self.drag = {}


class PipDialog(QDialog):
    """«PiP Settings» (the classic window): output + PiP 1-4, the simulated screen, full screen / manual size and place, alignment,
    width / height / margin / opacity, mute, close with the output, fades, cut, rotation, keying, «Stop this PiP», «Close»."""
    _inst = None

    def __init__(self, win, card=None):
        super().__init__(win)
        from PySide6.QtWidgets import QRadioButton, QButtonGroup, QGroupBox
        self.win = win
        T = win.T
        self.busy = False
        self.sel = 1
        self.outs = [o for o in win.outs if o.src is None]
        self.setWindowTitle(T("pip_title"))
        v = QVBoxLayout(self)
        v.setContentsMargins(12, 12, 12, 12)
        top = QHBoxLayout()
        top.addWidget(QLabel(T("ar_output")))
        self.out_cb = QComboBox()
        self.out_cb.addItems([o.name.text() for o in self.outs])
        self.out_cb.setMinimumWidth(200)
        if card in self.outs:
            self.out_cb.setCurrentIndex(self.outs.index(card))
        self.out_cb.currentIndexChanged.connect(lambda _i: self.load_fields())
        top.addWidget(self.out_cb)
        top.addSpacing(18)
        top.addWidget(QLabel("PiP:"))
        self.pip_grp = QButtonGroup(self)
        for n in range(1, 5):
            rb = QRadioButton(str(n))
            rb.setChecked(n == 1)
            self.pip_grp.addButton(rb, n)
            top.addWidget(rb)
        self.pip_grp.idToggled.connect(lambda n, on: on and self.select(n))
        top.addStretch(1)
        v.addLayout(top)
        self.sim = PipSim(self)
        v.addWidget(self.sim, 0, Qt.AlignHCenter)
        g = QGridLayout()
        g.setHorizontalSpacing(6)
        v.addLayout(g)
        self.mode_grp = QButtonGroup(self)
        for col, (key, lab) in enumerate((("full", "pip_full"), ("manual", "pip_manual"))):
            rb = QRadioButton(T(lab))
            rb.setProperty("key", key)
            self.mode_grp.addButton(rb, col)
            g.addWidget(rb, 0, col * 2, 1, 2)
        self.mode_grp.idToggled.connect(lambda _i, on: on and self.changed())
        g.addWidget(QLabel(T("pip_align")), 1, 0)
        self.align_keys = list(P.PIP_ALIGNS) + ["custom"]
        self.align_cb = QComboBox()
        self.align_cb.addItems([T("pip_a_" + a) for a in self.align_keys])
        self.align_cb.currentIndexChanged.connect(lambda _i: self.changed())
        g.addWidget(self.align_cb, 1, 1, 1, 3)
        self.sp = {}

        def spin(key, lo, hi, step=1.0, dec=0):
            s_ = QDoubleSpinBox()
            s_.setRange(lo, hi)
            s_.setSingleStep(step)
            s_.setDecimals(dec)
            s_.setFixedWidth(70)
            s_.valueChanged.connect(lambda _x: self.changed())
            self.sp[key] = s_
            return s_
        for col, (k, lbl) in enumerate((("w", "pip_w"), ("h", "pip_h"), ("margin", "pip_margin"), ("opacity", "pip_opacity"))):
            g.addWidget(QLabel(T(lbl)), 2, col * 2)
            g.addWidget(spin(k, 0, 100), 2, col * 2 + 1)
        self.mute = QCheckBox(T("pip_mute"))
        self.mute.toggled.connect(lambda _x: self.changed())
        g.addWidget(self.mute, 3, 0, 1, 2)
        self.close_main = QCheckBox(T("pip_close_main"))
        self.close_main.toggled.connect(lambda _x: self.changed())
        g.addWidget(self.close_main, 3, 2, 1, 6)
        for col, (k, lbl) in enumerate((("fade_in", "pip_fade_in"), ("fade_out", "pip_fade_out"))):
            g.addWidget(QLabel(T(lbl)), 4, col * 2)
            g.addWidget(spin(k, 0, 30, 0.5, 1), 4, col * 2 + 1)
        for col, (k, lbl) in enumerate((("crop_t", "pip_crop_t"), ("crop_b", "pip_crop_b"), ("crop_l", "pip_crop_l"), ("crop_r", "pip_crop_r"))):
            g.addWidget(QLabel(T(lbl)), 5, col * 2)
            g.addWidget(spin(k, 0, int(P.PIP_CROP_MAX * 100)), 5, col * 2 + 1)
        g.addWidget(QLabel(T("pip_rot")), 6, 0)
        rs = spin("rot", -180, 180)
        rs.setWrapping(True)
        g.addWidget(rs, 6, 1)
        rr = QHBoxLayout()
        for deg in (-90, 0, 90, 180):
            b = QPushButton(f"{deg}°")
            b.setFixedWidth(56)
            b.setFocusPolicy(Qt.NoFocus)
            b.clicked.connect(lambda _=False, d_=deg: self.sp["rot"].setValue(d_))
            rr.addWidget(b)
        rr.addStretch(1)
        g.addLayout(rr, 6, 2, 1, 6)
        kf = QGroupBox(T("pip_key"))
        kg = QGridLayout(kf)
        v.addWidget(kf)
        self.key_keys = ["none", "chroma", "luma"]
        self.key_cb = QComboBox()
        self.key_cb.addItems([T("pip_key_none"), "Chroma Key", "Luma Key"])
        self.key_cb.currentIndexChanged.connect(lambda _i: self.changed())
        kg.addWidget(self.key_cb, 0, 0)
        self.kcol = "#00ff00"
        self.kbtn = QPushButton("")
        self.kbtn.setFixedSize(56, 30)
        self.kbtn.clicked.connect(self.pick_col)
        kg.addWidget(self.kbtn, 0, 1)
        kg.addWidget(QLabel(T("pip_key_color")), 0, 2)
        for col_, (name_, hx) in enumerate((("G", "#00ff00"), ("B", "#0000ff"))):
            b = QPushButton(name_)
            b.setFixedSize(46, 30)
            b.setStyleSheet(f"background:{hx}; color:white; border:none;")
            b.clicked.connect(lambda _=False, h=hx: (setattr(self, "kcol", h), self.changed()))
            kg.addWidget(b, 0, 3 + col_)
        self.inv = QCheckBox(T("pip_luma_inv"))
        self.inv.toggled.connect(lambda _x: self.changed())
        kg.addWidget(self.inv, 0, 5, 1, 2)
        for i_, (k, lbl) in enumerate((("key_sim", "pip_key_sim"), ("key_smooth", "pip_key_smooth"), ("key_spill", "pip_key_spill"),
                                       ("luma_th", "pip_luma_th"), ("luma_soft", "pip_luma_soft"))):
            kg.addWidget(QLabel(T(lbl)), 1 + i_ // 3, (i_ % 3) * 2)
            kg.addWidget(spin(k, 0, 100), 1 + i_ // 3, (i_ % 3) * 2 + 1)
        hl = QLabel(T("pip_hint"))
        hl.setWordWrap(True)
        hl.setProperty("kind", "hint")
        hl.setFixedWidth(480)
        hl.setMinimumHeight(hl.heightForWidth(480) + 6)
        v.addWidget(hl)
        v.setSizeConstraint(QLayout.SetMinimumSize)
        bar = QHBoxLayout()
        bar.addWidget(win.kbtn("pip_stop", lambda: (self.win.pip_stop(self.cur_out(), self.sel), self.sim.update())))
        bar.addStretch(1)
        bar.addWidget(win.kbtn("btn_close", self.close))
        v.addLayout(bar)
        self.adjustSize()
        self.setMinimumSize(self.sizeHint())
        self.tm = QTimer(self)
        self.tm.timeout.connect(self.sim.update)              # (● = PiP on air)
        self.tm.start(1000)
        self.load_fields()

    def cur_out(self):
        k = self.out_cb.currentIndex()
        return self.outs[k] if 0 <= k < len(self.outs) else self.outs[0]

    def select(self, n):
        self.sel = n
        b = self.pip_grp.button(n)
        if not b.isChecked():
            b.setChecked(True)
        self.load_fields()

    def pick_col(self):
        from PySide6.QtWidgets import QColorDialog
        c = QColorDialog.getColor(QColor(self.kcol), self, self.win.T("pip_key_color"))
        if c.isValid():
            self.kcol = c.name()
            self.changed()

    def load_fields(self):
        self.busy = True
        c = self.cur_out().pip_cfg[self.sel - 1]
        self.mode_grp.button(0 if c.get("mode") == "full" else 1).setChecked(True)
        a = c.get("align", "custom")
        self.align_cb.setCurrentIndex(self.align_keys.index(a) if a in self.align_keys else len(self.align_keys) - 1)
        for k in ("w", "h", "margin", "opacity"):
            self.sp[k].setValue(round(float(c.get(k, 1.0)) * 100))
        self.mute.setChecked(bool(c.get("mute")))
        self.close_main.setChecked(bool(c.get("close_main")))
        for k in ("fade_in", "fade_out"):
            self.sp[k].setValue(float(c.get(k, 0.0) or 0.0))
        for k in ("crop_t", "crop_b", "crop_l", "crop_r"):
            self.sp[k].setValue(round(float(c.get(k, 0.0) or 0.0) * 100))
        self.sp["rot"].setValue(float(c.get("rot", 0.0) or 0.0))
        self.key_cb.setCurrentIndex(self.key_keys.index(c.get("key", "none")) if c.get("key", "none") in self.key_keys else 0)
        self.kcol = c.get("key_color", "#00ff00")
        self.kbtn.setStyleSheet(f"background:{self.kcol}; border:1px solid #888;")
        self.inv.setChecked(bool(c.get("luma_inv")))
        d0 = P.pip_default()[0]
        for k in ("key_sim", "key_smooth", "key_spill", "luma_th", "luma_soft"):
            self.sp[k].setValue(round(float(c.get(k, d0[k]) or 0.0) * 100))
        self.busy = False
        self.sim.update()

    def changed(self):
        if self.busy:
            return
        o, n = self.cur_out(), self.sel
        c = o.pip_cfg[n - 1]
        c["mode"] = "full" if self.mode_grp.checkedId() == 0 else "manual"
        c["align"] = self.align_keys[self.align_cb.currentIndex()]
        for k in ("w", "h", "margin", "opacity"):
            lo = 0.0 if k in ("margin", "opacity") else 0.02
            c[k] = max(lo, min(0.2 if k == "margin" else 1.0, self.sp[k].value() / 100.0))
        c["mute"] = self.mute.isChecked()
        c["close_main"] = self.close_main.isChecked()
        for k in ("fade_in", "fade_out"):
            c[k] = max(0.0, min(30.0, self.sp[k].value()))
        for k in ("crop_t", "crop_b", "crop_l", "crop_r"):
            c[k] = max(0.0, min(P.PIP_CROP_MAX, self.sp[k].value() / 100.0))
        c["rot"] = max(-360.0, min(360.0, self.sp["rot"].value()))
        c["key"] = self.key_keys[self.key_cb.currentIndex()]
        c["key_color"] = self.kcol
        self.kbtn.setStyleSheet(f"background:{self.kcol}; border:1px solid #888;")
        c["luma_inv"] = self.inv.isChecked()
        for k in ("key_sim", "key_smooth", "key_spill", "luma_th", "luma_soft"):
            c[k] = max(0.0, min(1.0, self.sp[k].value() / 100.0))
        self.apply_live()

    def apply_live(self):
        o = self.cur_out()
        o.apply_pip_cfg()
        o.eng._refresh()
        self.win.mark_dirty()
        self.sim.update()

    def closeEvent(self, e):
        PipDialog._inst = None
        super().closeEvent(e)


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


class TapNdiSender(P.NdiSender):
    """The NDI output of a Qt output: the classic interface's sender (NDI SDK, pacing, black when nothing plays) fed with the Output
    Tap's pictures - the output's whole picture, PiPs, countdown, transitions and transform included."""

    def __init__(self, name, tap):
        self.tap = tap
        super().__init__(name, lambda: None, lambda t=tap: t.size_value, lambda t=tap: t.fps_value)

    def _grab(self):
        s = self.tap._slot
        return s if s is not None else self._grab_black()


class TapRecSender(P.RecSender):
    """«Record» of a Qt output: the classic interface's recorder (one encoder, the output's sound) fed with the Output Tap."""

    def __init__(self, name, tap, ff, st, size, fps):
        self.tap = tap
        super().__init__(name, lambda: None, lambda t=tap: t.size_value, lambda t=tap: t.fps_value, ff, st, size, fps)

    def _grab(self):
        s = self.tap._slot
        return s if s is not None else self._grab_black()


class OutputIO:
    """What an output sends out (mixed into OutputCard): NDI output, recording and virtual camera, as in the classic interface."""

    # ---- the output's format: Resolution / fps («Original» follows the picture)
    def out_canvas(self):
        return P.parse_canvas(self.combos["res_label"].currentText())

    def out_size(self):
        c = self.out_canvas()
        if not c:                                     # «Original»: the output's screen (one steady size for streams / recordings)
            c = self._screen_size() or (1920, 1080)
        div = {"1/2": 2, "1/4": 4}.get(getattr(self, "ndi_quality", "1"), 1)
        w, h = c[0] // div, c[1] // div
        return max(16, w // 2 * 2), max(16, h // 2 * 2)

    def _screen_size(self):
        scs = QGuiApplication.screens()
        if self.screen_idx is not None and 0 <= self.screen_idx < len(scs):
            g, r = scs[self.screen_idx].geometry(), scs[self.screen_idx].devicePixelRatio()
            return int(g.width() * r), int(g.height() * r)
        return None

    def out_fps_set(self):
        return P.parse_fps(self.combos["fps_label"].currentText())

    def out_fps(self):
        f = self.out_fps_set()
        if not f:
            try:
                v = float(self.eng.m.container_fps or self.eng.m.estimated_vf_fps or 0)
            except Exception:
                v = 0.0
            f = v if 10.0 <= v <= 120.0 else 30.0
        return max(1.0, min(120.0, float(f)))

    def _fmt_changed(self, *_a):
        self.win.mark_dirty()
        if self.tap.timer.isActive():
            self.tap._retime()
            self.tap.dirty = True

    # ---- NDI output
    def ndi_cfg_get(self):
        if not isinstance(getattr(self, "ndi_cfg", None), dict):
            self.ndi_cfg = P.ndi_cfg_clean(None)
        return self.ndi_cfg

    def _ndi_missing(self, key):
        extra = list(getattr(P, "NDI_IMPORT_ERRORS", []) or [])
        return self.win.T(key) + ("\n\n" + "\n".join(extra[-3:]) if extra else "")

    def ndi_start(self, silent=False):
        if self.ndi_sender is not None:
            return True
        if np is None or not (P.NDI.available and P.NDI.init()):
            if not silent:
                QMessageBox.critical(self.win, P._ico_split(self.win.T("btn_ndi_out"))[1], self._ndi_missing("ndi_out_missing"))
            self._sync_checks()
            return False
        self.tap.use("ndi", True)
        s = TapNdiSender(self.name.text(), self.tap)
        nc = self.ndi_cfg_get()
        s.src_name, s.groups, s.lowlat = nc["name"], nc["groups"], bool(nc.get("lowlat"))
        s.force_bgr = True                            # (the tap's pictures are BGRA)
        s.start()
        self.ndi_sender = s
        self._sync_checks()
        if not silent:
            self.win.status(self.win.T("st_ndi_out_on").format(name=self.name.text()))
        self.win.mark_dirty()
        return True

    def ndi_stop(self, silent=True):
        s, self.ndi_sender = self.ndi_sender, None
        if s is not None:
            s.stop()
            self.tap.use("ndi", False)
            if not silent:
                self.win.status(self.win.T("st_ndi_out_off").format(name=self.name.text()))
        self._sync_checks()
        self.win.mark_dirty()

    def ndi_toggle(self, on=None):
        on = (self.ndi_sender is None) if on is None else on
        self.ndi_start() if on else self.ndi_stop(silent=False)

    def ndi_dialog(self):
        NdiDialog.open_for(self)

    # ---- recording
    def rec_needs_format(self):
        return not self.out_canvas() and not self.out_fps_set()

    def rec_format(self):
        c = self.out_canvas() or self._screen_size() or (1920, 1080)
        fps = self.out_fps_set()
        if not fps:
            try:
                v = float(self.eng.m.container_fps or self.eng.m.estimated_vf_fps or 0)
            except Exception:
                v = 0.0
            fps = v if 10.0 <= v <= 120.0 else (30.0 if self.eng.pip_items() else 25.0)
        return int(c[0]) // 2 * 2, int(c[1]) // 2 * 2, float(fps)

    def rec_toggle(self):
        if self.rec is not None:
            self.rec_stop()
        elif self.rec_needs_format():
            QMessageBox.critical(self.win, P._ico_split(self.win.T("btn_rec"))[1], self.win.T("rec_need_format"))
            self._sync_checks()
        else:
            RecDialog.open_for(self)

    def rec_audio_spec(self):
        """What the recording's sound follows: the output's item / position / pause, its volume (with fades) and mute."""
        it = self.eng.cur
        ff = find_ffmpeg()
        if not it or not ff or it.get("is_countdown"):
            return None
        path = it.get("path") or ""
        src, live, udp = None, False, False
        if is_live_item(it):
            ls = self.win.feeds.ls.get(it.get("id"))
            ports = getattr(ls, "udp_ports", ())
            if ls is None or getattr(ls, "mf", False) or len(ports) <= P.REC_PORT_A:
                return None
            src, live, udp = f"udp://127.0.0.1:{ports[P.REC_PORT_A]}?{P.udp_q(it)}", True, True
            path = f"{path}#g{getattr(ls, 'gen', 0)}"
        else:
            ext = os.path.splitext(path)[1].lower()
            if ext not in (P.VIDEO_EXT | P.AUDIO_EXT) or not os.path.isfile(path):
                return None
        try:
            vol = float(self.eng.m.volume or 0.0)
            muted = bool(self.eng.m.mute)
            paused = bool(self.eng.m.pause)
        except Exception:
            vol, muted, paused = 100.0, False, False
        spec = dict(path=path, src=src, ua=None, pos=float(self.eng._pos[0] or 0.0), paused=paused and not live, live=live, image=False,
                    udp=udp, ffmpeg=ff, t=time.time())
        if self.rec is not None and self.rec.st.get("amode") == "pre":
            return dict(spec, gain=1.0, fx="")
        return dict(spec, gain=0.0 if muted else max(0.0, vol / 100.0) ** 3, fx="")

    def rec_start(self, st):
        if self.rec is not None:
            return None
        ff = find_ffmpeg()
        if not ff or np is None:
            return self.win.T("rec_no_ffmpeg")
        if self.rec_needs_format():
            return self.win.T("rec_need_format")
        W, H, fps = self.rec_format()
        try:
            self.tap.use("rec", True)
            r = TapRecSender(self.name.text(), self.tap, ff, st, (W, H), fps)
            self.rec = r
            r.audio.update(self.rec_audio_spec())
            r.start()
        except Exception as exc:
            self.rec = None
            self.tap.use("rec", False)
            return str(exc)
        P.diag_log(f"record {self.name.text()} (qt): start {W}x{H} {fps:g} fps {st}")
        self._sync_checks()
        self.win.rec_tick_start()
        return None

    def rec_stop(self, ask=True):
        r, self.rec = self.rec, None
        self._sync_checks()
        if r is None:
            return
        b = self.row_btns["rec"]
        b.setText(self.win.T("rec_saving"))
        b.setEnabled(False)
        res = {}
        th = threading.Thread(target=lambda: res.__setitem__("path", r.finish()), daemon=True)
        th.start()
        tm = QTimer(self)

        def wait():
            if th.is_alive():
                return
            tm.stop()
            self.tap.use("rec", False)
            b.setEnabled(True)
            self._rec_label()
            path = res.get("path")
            if path:
                self.win.status(self.win.T("rec_saved").format(name=os.path.basename(path)))
                if ask and QMessageBox.question(self.win, P._ico_split(self.win.T("btn_rec"))[1],
                                                self.win.T("rec_saved_open").format(path=path)) == QMessageBox.StandardButton.Yes:
                    open_in_folder(path)
            elif ask:
                QMessageBox.critical(self.win, P._ico_split(self.win.T("btn_rec"))[1], self.win.T("rec_failed").format(err=r.err or "?"))
            else:
                self.win.status(self.win.T("rec_failed").format(err=r.err or "?"))
        tm.timeout.connect(wait)
        tm.start(300)

    def _rec_label(self):
        b = self.row_btns["rec"]
        th = P.THEMES[self.win.theme]
        r = self.rec
        if r is None:
            self.win._decorate(b, self.win.T("btn_rec"), "smalltext")
            b.setStyleSheet("")
            return
        e = int(r.elapsed())
        blink = int(time.monotonic() * 2) % 2 == 0
        b.setIcon(QIcon())
        b.setText(f"{'⏺' if blink else '○'} REC {e // 3600:d}:{e // 60 % 60:02d}:{e % 60:02d}")
        b.setStyleSheet(f"color:{th['RED']}; font-weight:bold;")

    # ---- virtual camera
    def vcam_name_get(self):
        nm = getattr(self, "vcam_name", None)
        nm = nm.strip() if isinstance(nm, str) and nm.strip() else (P.VCAM_NAME_WIN if int(self.num) == 1 else f"{P.VCAM_NAME_WIN} {self.num}")
        try:
            P.OWN_VCAM_NAMES.add(nm)
        except Exception:
            pass
        return nm

    def vcam_rename(self):
        T = self.win.T
        new, ok = QInputDialog.getText(self.win, T("vcam_rename_title"), T("vcam_rename_q"), text=self.vcam_name_get())
        if not ok:
            return
        new = re.sub(r'["|\r\n]', " ", new).strip()[:60]
        if not new or new == self.vcam_name_get():
            return
        if any(o is not self and o.vcam_name_get() == new for o in self.win.outs):
            self.win.status(T("vcam_name_taken").format(name=new))
            return
        self.vcam_name = new
        self.win._decorate(self.row_btns["vcam"], "◙ " + new, "smalltext")
        self.win.mark_dirty()
        if self.vcam is not None:
            self.vcam_stop()
            QTimer.singleShot(800, self.vcam_start)

    def vcam_toggle(self, on=None):
        on = (self.vcam is None) if on is None else on
        if P.IS_MAC and P._mac_major() >= 14:
            self._vcam_mac_ndi(on)
            return
        self.vcam_stop()
        if on:
            self.vcam_start()
        self._sync_checks()

    def _vcam_mac_ndi(self, on):
        """macOS 14+: no old-style camera plug-ins - the camera is this output's NDI output + NDI's own «NDI Virtual Input»."""
        T = self.win.T
        if not on:
            if getattr(self, "_vcam_ndi", False):
                self._vcam_ndi = False
                self.ndi_stop(silent=False)
            self._sync_checks()
            return
        if not P.NDI.available:
            QMessageBox.information(self.win, T("btn_vcam"), T("vcam_mac14_no_ndi"))
            self._sync_checks()
            return
        if self.ndi_sender is None:
            self._vcam_ndi = True
            self.ndi_start()
        import socket
        host = socket.gethostname().split(".")[0].upper()
        src = f"{host} ({self.ndi_cfg_get()['name'] or self.name.text()})"
        apps = [p_ for p_ in ("/Applications/NDI Virtual Input.app", "/Applications/NDI Tools/NDI Virtual Input.app",
                              os.path.expanduser("~/Applications/NDI Virtual Input.app")) if os.path.isdir(p_)]
        if apps:
            import subprocess
            try:
                subprocess.Popen(["open", apps[0]])
            except Exception:
                pass
            QMessageBox.information(self.win, T("btn_vcam"), T("vcam_mac14_ok").format(src=src))
        elif QMessageBox.question(self.win, T("btn_vcam"), T("vcam_mac14_get").format(src=src)) == QMessageBox.StandardButton.Yes:
            __import__("webbrowser").open("https://ndi.video/tools/")
        self._sync_checks()

    def vcam_start(self, silent=False):
        T, win = self.win.T, self.win
        if not P.IS_MAC:
            if np is None:
                win.status(T("vcam_need").format(lib="numpy"))
                return False
            import importlib.util
            if importlib.util.find_spec("pyvirtualcam") is None:
                win.status(T("vcam_need").format(lib="pyvirtualcam"))
                return False
        if P.IS_WIN and not P._mmpvcam_built() and not getattr(win, "_vcam_build_tried", False) and not silent:
            win._vcam_build_tried = True              # the app's own camera, one per output: compiled once (no administrator)
            if QMessageBox.question(win, T("vcam_inst_title"), T("vcam_build_ask")) == QMessageBox.StandardButton.Yes:
                self._vcam_bg(lambda prog: P._mmpvcam_build(prog) or (P._mmpvcam_remove_global() and None))
                return False
        if (P.IS_MAC or (P.IS_WIN and not getattr(win, "_vcam_asked", False))) and not P._vcam_driver_present() \
                and not P._mmpvcam_built():
            if silent or getattr(win, "_vcam_installing", False):
                return False
            if P.IS_WIN:
                win._vcam_asked = True
            if QMessageBox.question(win, T("vcam_inst_title"), T("vcam_inst_ask_win" if P.IS_WIN else "vcam_inst_ask")) \
                    != QMessageBox.StandardButton.Yes:
                if P.IS_MAC:
                    return False
                return self.vcam_start(silent)
            self._vcam_bg(P._install_vcam)
            return False
        if P.IS_MAC:
            other = next((o for o in win.outs if o is not self and o.vcam is not None), None)
            if other is not None:
                win.status(T("vcam_one_mac").format(o=other.name.text()))
                return False
        self.tap.use("vcam", True)
        v = P.VirtualCamSender(self.name.text(), lambda: None, lambda: self.tap.fps_value, self.vcam_name_get(),
                               comp_fn=lambda: None, size_fn=lambda: self.tap.size_value)
        if P.IS_WIN:
            v.clsid = P.mmpvcam_clsid(self.num)
        v.src_fn = lambda: self.tap
        v.start()
        self.vcam = v
        self._sync_checks()
        QTimer.singleShot(1200, self._vcam_poll)
        self.win.mark_dirty()
        return True

    def _vcam_bg(self, job):
        """Installs / builds the camera in the background, then starts it."""
        T, win = self.win.T, self.win
        win._vcam_installing = True
        win.status(T("st_vcam_installing"))
        res = {}

        def work():
            try:
                res["err"] = job(lambda text: res.__setitem__("msg", text))
            except Exception as exc:
                res["err"] = str(exc)[:200]
            res["done"] = True
        threading.Thread(target=work, daemon=True, name="vcam-install").start()
        tm = QTimer(self)

        def poll():
            if res.get("msg"):
                win.status(res.pop("msg"))
            if not res.get("done"):
                return
            tm.stop()
            win._vcam_installing = False
            err = res.get("err")
            if err:
                P.diag_log(f"virtual camera install: {err}")
                win.status(T("vcam_inst_fail").format(err=err))
                if err != "cancelled":
                    QMessageBox.critical(win, T("vcam_inst_title"), T("vcam_inst_fail").format(err=err))
                self._sync_checks()
                return
            win.status(T("vcam_inst_ok"))
            self.vcam_start(silent=True)
        tm.timeout.connect(poll)
        tm.start(300)

    def vcam_stop(self):
        v, self.vcam = self.vcam, None
        if v is not None:
            v.stop()
            self.tap.use("vcam", False)
            self.win.mark_dirty()

    def _vcam_poll(self):
        v = self.vcam
        if v is None:
            return
        T = self.win.T
        if v.state == "error":
            self.vcam = None
            self.tap.use("vcam", False)
            self._sync_checks()
            P.diag_log(f"virtual camera {self.name.text()}: {v.error}")
            self.win.status(T("vcam_err").format(name=self.name.text(), err=v.error))
            return
        if v.state == "waiting" and not getattr(v, "_told_wait", False):
            v._told_wait = True
            self.win.status(T("vcam_wait").format(name=self.name.text()))
        if v.state == "live" and not getattr(v, "_told", False):
            v._told = True
            self.win.status(T("vcam_on").format(name=self.name.text(), dev=v.device or "?"))
        QTimer.singleShot(1000, self._vcam_poll)

    # ---- the checkboxes follow the real state
    def _sync_checks(self):
        for k, on in ((0, self.ndi_sender is not None), (1, self.vcam is not None or getattr(self, "_vcam_ndi", False)),
                      (2, getattr(self, "vmic", None) is not None), (3, getattr(self, "_tc", None) is not None),
                      (6, self.rec is not None)):
            c = self.chks[k]
            if c.isChecked() != on:
                c.blockSignals(True)
                c.setChecked(on)
                c.blockSignals(False)

    def close_io(self):
        """The output goes away: everything it sends stops (a recording is saved)."""
        self.ndi_stop()
        self.vcam_stop()
        if self.rec is not None:
            self.rec_stop(ask=False)


def open_in_folder(path):
    import subprocess
    try:
        if sys.platform == "win32":
            subprocess.Popen(["explorer", "/select,", os.path.normpath(path)])
        elif sys.platform == "darwin":
            subprocess.Popen(["open", "-R", path])
        else:
            subprocess.Popen(["xdg-open", os.path.dirname(path) or "."])
    except Exception:
        pass


class CrossGrid(QWidget):
    """A routing grid like Dante Controller (the classic interface's canvas): column heads, row heads, a dot on every crossing
    that is on; hover lights the row / column; a click calls on_click(row, col)."""

    def __init__(self, cell=30, head_w=110, head_h=54):
        super().__init__()
        self.CELL, self.HW, self.HH = cell, head_w, head_h
        self.rows, self.cols = [], []                 # [(text, sub, colour or None)]
        self.dot = lambda r, c: None                  # -> colour of the dot or None
        self.on_click = lambda r, c: None
        self.corner = ""
        self.hover = (-1, -1)
        self.setMouseTracking(True)

    def set_data(self, rows, cols):
        self.rows, self.cols = rows, cols
        self.setFixedSize(self.HW + len(cols) * self.CELL + 2, self.HH + max(1, len(rows)) * self.CELL + 2)
        self.update()

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        C, HW, HH = self.CELL, self.HW, self.HH
        hr, hc = self.hover
        f = QFont(P.UI_FONT)
        f.setPointSize(8)
        p.setFont(f)
        p.setPen(QColor("#8a93a0"))
        p.drawText(QRectF(4, 0, HW - 6, HH - 4), Qt.AlignLeft | Qt.AlignBottom | Qt.TextWordWrap, self.corner)
        for c, (txt, sub, bg) in enumerate(self.cols):
            x = HW + c * C
            p.fillRect(QRectF(x, 0, C - 1, HH - 1), QColor("#26405e" if hc == c else (bg or "#1b2c42")))
            f.setBold(True)
            f.setPointSize(9)
            p.setFont(f)
            p.setPen(QColor("white"))
            p.drawText(QRectF(x, 0, C, HH / 2 + 4), Qt.AlignHCenter | Qt.AlignBottom, txt)
            f.setBold(False)
            f.setPointSize(7)
            p.setFont(f)
            p.setPen(QColor("#f0b429" if sub == "♪" else "#9db4cf"))
            p.drawText(QRectF(x, HH / 2 + 2, C, HH / 2 - 2), Qt.AlignHCenter | Qt.AlignTop, sub)
        f.setPointSize(9)
        p.setFont(f)
        for r, (txt, _sub, col) in enumerate(self.rows):
            y = HH + r * C
            p.fillRect(QRectF(0, y, HW - 1, C - 1), QColor("#26405e" if hr == r else "#1b2c42"))
            p.setPen(QColor(col or "white"))
            p.drawText(QRectF(8, y, HW - 10, C), Qt.AlignLeft | Qt.AlignVCenter, txt)
            for c in range(len(self.cols)):
                x = HW + c * C
                hot = hr == r or hc == c
                p.fillRect(QRectF(x, y, C - 1, C - 1), QColor("#2a2f36" if hot else ("#202328" if (r + c) % 2 else "#1a1d21")))
                d = self.dot(r, c)
                if d:
                    p.setPen(Qt.NoPen)
                    p.setBrush(QColor(d))
                    p.drawEllipse(QRectF(x + 7, y + 7, C - 15, C - 15))
        p.end()

    def _cell(self, e):
        x, y = e.position().x(), e.position().y()
        c, r = int((x - self.HW) // self.CELL), int((y - self.HH) // self.CELL)
        if x < self.HW:
            c = -1
        if y < self.HH:
            r = -1
        return (r if 0 <= r < len(self.rows) else -1), (c if 0 <= c < len(self.cols) else -1)

    def mouseMoveEvent(self, e):
        rc = self._cell(e)
        if rc != self.hover:
            self.hover = rc
            self.update()

    def leaveEvent(self, e):
        self.hover = (-1, -1)
        self.update()

    def mousePressEvent(self, e):
        r, c = self._cell(e)
        if r >= 0 and c >= 0:
            self.on_click(r, c)
            self.update()


class EqGraph(QWidget):
    """The EQ curve (and the RTA of an output under it): the chosen target solid, item + general EQ dashed."""

    def __init__(self, dlg):
        super().__init__()
        self.dlg = dlg
        self.setFixedHeight(170)
        self.peak = [-120.0] * len(P.RTA_FREQS)

    def fx(self, f):
        L, R = 34, self.width() - 8
        return L + (R - L) * math.log10(max(1.0, f) / 20.0) / 3.0

    def paintEvent(self, e):
        d = self.dlg
        th = P.THEMES[d.win.theme]
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        p.fillRect(self.rect(), QColor(th["PICKER_BG"]))
        L, R, T, B = 34, w - 8, 8, h - 18
        ER = P.EQ_RANGE
        dy = lambda db: T + (B - T) * (ER + 3 - max(-ER - 3, min(ER + 3, db))) / (2 * ER + 6)
        f = QFont(P.UI_FONT)
        f.setPointSize(7)
        p.setFont(f)
        for db in (-12, -6, 0, 6, 12):
            y = dy(db)
            pen = QPen(QColor(th["MUTED"] if db == 0 else th["LINE"]), 1, Qt.SolidLine if db == 0 else Qt.DashLine)
            p.setPen(pen)
            p.drawLine(QPointF(L, y), QPointF(R, y))
            p.setPen(QColor(th["MUTED"]))
            p.drawText(QRectF(0, y - 6, L - 4, 12), Qt.AlignRight | Qt.AlignVCenter, f"{db:+d}" if db else "0")
        for fr in (31.5, 63, 125, 250, 500, 1000, 2000, 4000, 8000, 16000):
            x = self.fx(fr)
            p.setPen(QPen(QColor(th["LINE"]), 1, Qt.DashLine))
            p.drawLine(QPointF(x, T), QPointF(x, B))
            p.setPen(QColor(th["MUTED"]))
            p.drawText(QRectF(x - 20, B + 2, 40, 14), Qt.AlignCenter, P.eq_label(fr))
        # RTA of the chosen output
        feed = d.rta.get("feed")
        if feed is not None:
            mountain = d.rta_view == "mountain"
            pts = []
            for k, (fr, db) in enumerate(zip(P.RTA_FREQS, feed.bands)):
                self.peak[k] = max(db, self.peak[k] - 0.6)
                x0, x1 = self.fx(fr * 2 ** (-1 / 6)) + (0 if mountain else 0.6), self.fx(fr * 2 ** (1 / 6)) - (0 if mountain else 0.6)
                lv = max(0.0, min(1.0, (db + 72.0) / 72.0))
                y = B - (B - T) * lv
                yp = B - (B - T) * max(0.0, min(1.0, (self.peak[k] + 72.0) / 72.0))
                col = QColor(th["GREEN"] if db < -12 else ("#f5c518" if db < -3 else th["RED"]))
                if mountain:
                    pts.append(QPointF((x0 + x1) / 2, y))
                    continue
                if lv > 0.005:
                    c2 = QColor(col)
                    c2.setAlpha(120)
                    p.fillRect(QRectF(x0, y, x1 - x0, B - y), c2)
                p.setPen(col)
                p.drawLine(QPointF(x0, yp), QPointF(x1, yp))
            if mountain and pts:
                from PySide6.QtGui import QPolygonF
                poly = QPolygonF([QPointF(pts[0].x(), B)] + pts + [QPointF(pts[-1].x(), B)])
                c2 = QColor(th["GREEN"])
                c2.setAlpha(110)
                p.setPen(QPen(QColor(th["GREEN"]), 2))
                p.setBrush(c2)
                p.drawPolygon(poly)
        gf = [20 * (1000 ** (i / 199.0)) for i in range(200)]
        cur = d.eq_of_target()
        if d.target is not None and P.eq_clean(getattr(d.win, "eq_master", None)):
            tot = [a + b for a, b in zip(P.eq_response(cur, gf), P.eq_response(d.win.eq_master, gf))]
            p.setPen(QPen(QColor(th["FG"]), 1, Qt.DashLine))
            for k in range(1, len(gf)):
                p.drawLine(QPointF(self.fx(gf[k - 1]), dy(tot[k - 1])), QPointF(self.fx(gf[k]), dy(tot[k])))
        resp = P.eq_response(cur, gf)
        p.setPen(QPen(QColor(th["ACCENT"]), 2))
        for k in range(1, len(gf)):
            p.drawLine(QPointF(self.fx(gf[k - 1]), dy(resp[k - 1])), QPointF(self.fx(gf[k]), dy(resp[k])))
        for fr, g in zip(P.EQ_FREQS, cur):
            if abs(g) >= 0.05:
                p.setBrush(QColor(th["ACCENT"]))
                p.setPen(QColor(th["FG"]))
                p.drawEllipse(QPointF(self.fx(fr), dy(g)), 3, 3)
        p.end()


class VstHostWindow(QWidget):
    """(Windows) A normal window of the app that takes the plug-in's editor window (from the editor process) inside it; closing it
    asks the editor process to close the plug-in window (its settings are kept). Not taken in after 20 s: it keeps its own."""

    def __init__(self, win, proc, name):
        super().__init__(None, Qt.Window)
        import ctypes
        import ctypes.wintypes as wt
        self.ct, self.wt = ctypes, wt
        self.u32 = u32 = ctypes.windll.user32
        u32.SetParent.argtypes = [wt.HWND, wt.HWND]
        u32.SetParent.restype = wt.HWND
        u32.GetWindowLongW.argtypes = [wt.HWND, ctypes.c_int]
        u32.SetWindowLongW.argtypes = [wt.HWND, ctypes.c_int, ctypes.c_long]
        u32.SetWindowPos.argtypes = [wt.HWND, wt.HWND, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_uint]
        self.Enum = ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)
        self.win, self.proc, self.name = win, proc, name
        self.hw, self.size, self.t0, self.closing = None, (0, 0), time.monotonic(), False
        self.setWindowTitle(f"VST — {name}")
        self.setStyleSheet("background:black;")
        self.resize(320, 200)
        self._tm = QTimer(self)
        self._tm.timeout.connect(self.tick)
        self._tm.start(150)

    def find(self):
        ct, wt, u32 = self.ct, self.wt, self.u32
        found = []

        def cb(h, _l):
            p_ = wt.DWORD()
            u32.GetWindowThreadProcessId(h, ct.byref(p_))
            if p_.value == self.proc.pid and u32.IsWindowVisible(h):
                r = wt.RECT()
                u32.GetWindowRect(h, ct.byref(r))
                if r.right - r.left > 60 and r.bottom - r.top > 40:
                    found.append((h, r.right - r.left, r.bottom - r.top))
            return True
        u32.EnumWindows(self.Enum(cb), 0)
        return max(found, key=lambda f: f[1] * f[2]) if found else None

    def client_size(self, h):
        r = self.wt.RECT()
        self.u32.GetClientRect(h, self.ct.byref(r))
        return r.right - r.left, r.bottom - r.top

    def tick(self):
        u32 = self.u32
        if self.proc.poll() is not None:
            self._tm.stop()
            self.close()
            return
        try:
            if self.hw is None:
                f = self.find()
                if f is None:
                    if time.monotonic() - self.t0 > 20:
                        self._tm.stop()
                    return
                hw = f[0]
                cw, ch = self.client_size(hw)
                style = u32.GetWindowLongW(hw, -16) & 0xFFFFFFFF
                style = (style & ~0x80000000 & ~0x00C00000 & ~0x00040000) | 0x40000000 | 0x10000000
                g = self.win.geometry()
                self.setGeometry(g.x() + 80, g.y() + 80, cw, ch)
                self.show()
                u32.SetWindowLongW(hw, -16, self.ct.c_long(style & 0x7FFFFFFF).value)
                u32.SetParent(hw, int(self.winId()))
                u32.SetWindowPos(hw, None, 0, 0, cw, ch, 0x0004 | 0x0020 | 0x0040)
                self.hw, self.size = hw, (cw, ch)
                self.raise_()
                self.activateWindow()
            elif u32.IsWindow(self.hw):
                cw, ch = self.client_size(self.hw)
                if (cw, ch) != self.size and cw > 20 and ch > 20:
                    self.size = (cw, ch)
                    self.resize(cw, ch)
        except Exception as exc:
            P.diag_log(f"qt VST editor window: {exc}")
            self._tm.stop()

    def closeEvent(self, e):
        if not self.closing:
            self.closing = True
            try:
                if self.proc.poll() is None:
                    self.proc.stdin.write("close\n")
                    self.proc.stdin.flush()
                    self.proc.stdin.close()
            except Exception:
                pass
            QTimer.singleShot(4000, lambda: self.proc.kill() if self.proc.poll() is None else None)
        e.accept()


class AudioDialog(QDialog):
    """«Audio Options» (the classic window): Hardware - the chosen output's device, source / device channels, rate, bits, the routing
    grid and the LTC timecode's grid; Effects - every item's volume and AGC, general AGC, the 12-band EQ (general or of one item)
    with the RTA of an output; VST - VST3 plug-in chains of the inputs and of the outputs. Everything applies at once."""
    _inst = None

    @classmethod
    def open_for(cls, win, card=None):
        if not win.outs:
            win.status(win.T("ar_no_outputs"))
            return
        d = cls._inst
        if d is None:
            d = cls._inst = cls(win, card)
            d.show()
        else:
            d.raise_()
            d.activateWindow()
            if card in win.outs:
                d.goto(win.outs.index(card))

    def __init__(self, win, card=None):
        super().__init__(win)
        self.win = win
        T = win.T
        self.setWindowTitle(P._ico_split(T("btn_audio_routing"))[1])
        self.resize(1400, 760)
        self.out = card if card in win.outs else win.outs[0]
        self.ar = P.ar_clean(json.loads(json.dumps(self.out.ar)))
        v = QVBoxLayout(self)
        v.setContentsMargins(8, 8, 8, 8)
        self.nb = QTabWidget()
        v.addWidget(self.nb)
        hw, fxw, vstw = QWidget(), QWidget(), QWidget()
        self.nb.addTab(hw, T("ar_tab_hw"))
        self.nb.addTab(fxw, T("ar_tab_fx"))
        self.nb.addTab(vstw, "VST")
        self._build_hw(hw)
        self._build_fx(fxw)
        self._build_vst(vstw)
        self.nb.currentChanged.connect(lambda i: self.fx_rebuild() if i == 1 else (self.vst_fill() if i == 2 else None))
        self.commit_tm = QTimer(self)
        self.commit_tm.setSingleShot(True)
        self.commit_tm.timeout.connect(self.apply)
        self.tm = QTimer(self)
        self.tm.timeout.connect(self._tick)
        self.tm.start(50)

    # ================================================================ Hardware
    def _build_hw(self, hw):
        T, win = self.win.T, self.win
        v = QVBoxLayout(hw)
        top = QHBoxLayout()
        lb = QLabel(T("ar_output"))
        lb.setStyleSheet("font-weight:bold; font-size:11pt;")
        top.addWidget(lb)
        self.out_cb = QComboBox()
        self.out_cb.setMinimumWidth(240)
        self.out_cb.addItems([o.name.text() for o in win.outs])
        self.out_cb.setCurrentIndex(win.outs.index(self.out))
        self.out_cb.activated.connect(self.goto)
        top.addWidget(self.out_cb)
        top.addStretch(1)
        v.addLayout(top)
        drow = QHBoxLayout()
        drow.addWidget(QLabel(T("ar_devices") + ":"))
        self.dev_cb = QComboBox()
        self.dev_cb.setMinimumWidth(620)
        self.dev_cb.activated.connect(self.pick_dev)
        drow.addWidget(self.dev_cb)
        b = QPushButton(T("ar_refresh"))
        b.clicked.connect(self.refresh_devices)
        drow.addWidget(b)
        drow.addStretch(1)
        v.addLayout(drow)
        self.na_lbl = QLabel("")
        self.na_lbl.setProperty("kind", "hint")
        self.na_lbl.setWordWrap(True)
        v.addWidget(self.na_lbl)
        body = QHBoxLayout()
        v.addLayout(body, 1)
        left = QVBoxLayout()
        body.addLayout(left, 1)
        bar = QHBoxLayout()
        bar.addWidget(QLabel(T("ar_src_ch")))
        self.src_cb = QComboBox()
        self.src_cb.addItems([f"{P.AR_SRC_LAYOUTS[n][0]} ({n})" for n in P.AR_SRC_LAYOUTS])
        self.src_cb.activated.connect(self.counts_changed)
        bar.addWidget(self.src_cb)
        bar.addSpacing(12)
        bar.addWidget(QLabel(T("ar_dst_ch")))
        self.dst_cb = QComboBox()
        self.dst_cb.activated.connect(self.counts_changed)
        bar.addWidget(self.dst_cb)
        bar.addSpacing(12)
        for key, fn in (("ar_identity", self.identity), ("ar_mono_all", self.mono_all), ("ar_clear", self.clear)):
            b = QPushButton(T(key))
            b.clicked.connect(fn)
            bar.addWidget(b)
        bar.addStretch(1)
        left.addLayout(bar)
        bar2 = QHBoxLayout()
        auto_t = T("ar_auto")
        bar2.addWidget(QLabel(T("ar_rate")))
        self.rate_cb = QComboBox()
        self.rate_cb.addItems([auto_t if r == 0 else f"{r / 1000:g} kHz" for r in P.AR_RATES])
        self.rate_cb.activated.connect(self.format_changed)
        bar2.addWidget(self.rate_cb)
        bar2.addSpacing(12)
        bar2.addWidget(QLabel(T("ar_bits")))
        self.bits_cb = QComboBox()
        self.bits_cb.addItems([auto_t if b_ == 0 else (f"{b_}-bit int" if b_ == 32 else f"{b_}-bit") for b_ in P.AR_BITS])
        self.bits_cb.activated.connect(self.format_changed)
        bar2.addWidget(self.bits_cb)
        bar2.addStretch(1)
        left.addLayout(bar2)
        self.dev_lbl = QLabel("")
        self.dev_lbl.setProperty("kind", "hint")
        left.addWidget(self.dev_lbl)
        self.info_lbl = QLabel("")
        self.info_lbl.setProperty("kind", "hint")
        left.addWidget(self.info_lbl)
        self.grid = CrossGrid()
        self.grid.corner = T("ar_corner")
        self.grid.dot = lambda r, c: "#2fb45a" if [r, c] in self.ar["map"] else None
        self.grid.on_click = self.grid_click
        sc = QScrollArea()
        sc.setWidget(self.grid)
        sc.setStyleSheet(f"background:{P.THEMES[win.theme]['PANEL']};")
        left.addWidget(sc, 1)
        # the LTC timecode grid (right of the routing grid)
        from PySide6.QtWidgets import QGroupBox
        tcg = QGroupBox(P._ico_split(T("btn_tc"))[1])
        tcg.setFixedWidth(430)
        tv = QVBoxLayout(tcg)
        r_ = QHBoxLayout()
        r_.addWidget(QLabel(T("tc_dev")))
        self.tc_cb = QComboBox()
        r_.addWidget(self.tc_cb, 1)
        tv.addLayout(r_)
        hl = QLabel(T("tc_grid_hint"))
        hl.setWordWrap(True)
        hl.setProperty("kind", "hint")
        tv.addWidget(hl)
        self.tc_grid = CrossGrid(26, 150, 40)
        self.tc_grid.corner = T("tc_grid_corner")
        self.tc_grid.dot = self.tc_dot
        self.tc_grid.on_click = self.tc_click
        sc2 = QScrollArea()
        sc2.setWidget(self.tc_grid)
        tv.addWidget(sc2, 1)
        body.addWidget(tcg)
        self.tc_cb.activated.connect(lambda _i: self.tc_redraw())
        self.devices = []
        self.dev_keys = []
        self.tc_names, self.tc_labels, self.tc_chans = [], [], {}
        self.refresh_devices()
        self.sync_boxes()
        self.redraw()
        self.tc_sync()

    def device_list(self):
        """[(name, description)]: mpv's own outputs (every API of this build) + the PortAudio devices."""
        try:
            lst = self.out.eng.m.audio_device_list or []
            res = [(d.get("name", ""), d.get("description", "") or d.get("name", "")) for d in lst if isinstance(d, dict) and d.get("name")]
        except Exception:
            res = []
        try:
            res += [(P.pa_dev_name(api, name), f"{name}   ({ch} ch)") for api, name, ch, _sr in P.pa_devices()]
        except Exception:
            pass
        return res

    def refresh_devices(self):
        try:
            P.pa_diag()
        except Exception:
            pass
        self.devices = self.device_list()
        self.fill_devices()
        self.out_cb.clear()
        self.out_cb.addItems([o.name.text() for o in self.win.outs])
        self.out_cb.setCurrentIndex(self.win.outs.index(self.out))
        self.tc_fill()

    def fill_devices(self):
        T = self.win.T
        groups = P.ar_group_devices(self.devices)
        have = {g[0] for g in groups}
        self.dev_keys = []
        vals = []
        for _api, label, devs in groups:
            for name, desc in devs:
                self.dev_keys.append(name)
                vals.append(f"{label}  ·  {desc}")
        self.dev_cb.clear()
        self.dev_cb.addItems(vals)
        if self.ar["dev"] in self.dev_keys:
            self.dev_cb.setCurrentIndex(self.dev_keys.index(self.ar["dev"]))
        else:
            self.dev_cb.addItem(self.ar["dev_label"] or (T("ar_default_dev") if self.ar["dev"] == "auto" else self.ar["dev"]))
            self.dev_cb.setCurrentIndex(self.dev_cb.count() - 1)
        notes = []
        if sys.platform == "win32":
            pa_names = {"winmm": "MME", "dsound": "Windows DirectSound", "wasapi": "Windows WASAPI", "wdmks": "Windows WDM-KS", "asio": "ASIO"}
            for api in P.AR_WIN_APIS:
                if api not in have and f"pa|{pa_names[api]}" not in have:
                    if api == "asio":
                        reg = P.asio_registry()
                        why = T("ar_asio_nodrv" if P.sd_mod is not None else "ar_asio_nosd")
                        if reg and P.sd_mod is not None:
                            why = T("ar_asio_reg").format(names=", ".join(reg))
                    else:
                        why = T("ar_na")
                    notes.append(f"{P.AR_API_NAMES[api]}: {why}")
        self.na_lbl.setText("   ".join(notes))
        self.na_lbl.setVisible(bool(notes))

    def pick_dev(self, i):
        if not (0 <= i < len(self.dev_keys)):
            return
        ar = self.ar
        name = self.dev_keys[i]
        desc = next((d for n, d in self.devices if n == name), name)
        ar["dev"], ar["dev_label"] = name, ("" if name == "auto" else desc)
        if name.startswith("pa|"):
            pai = P.pa_find(name)
            hint = min(pai[1], P.PA_MAX_CH) if pai else 0
            if hint:
                ar["n_dst"] = hint
                ar["map"] = [[k, k] for k in range(min(ar["n_src"], hint))]
        elif ar["n_dst"] not in P.AR_COUNTS:
            ar["n_dst"] = 2
            ar["map"] = [p for p in ar["map"] if p[0] < 2]
        self.sync_boxes()
        self.redraw()
        self.commit()

    def dst_values(self):
        ar = self.ar
        pai = P.pa_find(ar["dev"]) if ar["dev"].startswith("pa|") else None
        if pai:
            top = min(pai[1], P.PA_MAX_CH)
            return sorted({n for n in P.AR_COUNTS if n <= top} | {top, ar["n_dst"]} - {0})
        return list(P.AR_COUNTS)

    def sync_boxes(self):
        T, ar = self.win.T, self.ar
        self.src_cb.setCurrentIndex(list(P.AR_SRC_LAYOUTS).index(ar["n_src"]))
        self.rate_cb.setCurrentIndex(P.AR_RATES.index(ar.get("sr", 0)))
        self.bits_cb.setCurrentIndex(P.AR_BITS.index(ar.get("bits", 0)))
        vals = self.dst_values()
        self.dst_cb.clear()
        self.dst_cb.addItems([str(n) for n in vals])
        self.dst_cb.setCurrentText(str(ar["n_dst"]))
        label = ar["dev_label"] or (T("ar_default_dev") if ar["dev"] == "auto" else ar["dev"])
        self.dev_lbl.setText(T("ar_current").format(dev=label))
        self._info()

    def _info(self):
        T, ar = self.win.T, self.ar
        pa_r = getattr(self.out, "_pa", None) if ar["dev"].startswith("pa|") else None
        if pa_r is not None:
            txt = T("ar_pa_live").format(n=pa_r.nd, r=pa_r.sr, ms=int(pa_r.latency * 1000))
        elif ar["dev"].startswith("pa|"):
            txt = T("ar_pa_idle")
        else:
            try:
                params = self.out.eng.m.audio_out_params
            except Exception:
                params = None
            txt = (T("ar_live").format(n=params.get("channel-count", "?"), r=params.get("samplerate", "?"))
                   if isinstance(params, dict) else T("ar_idle"))
        if self.info_lbl.text() != txt:
            self.info_lbl.setText(txt)

    def redraw(self):
        T, ar = self.win.T, self.ar
        labels = P.AR_SRC_LAYOUTS[ar["n_src"]][1]
        self.grid.set_data([(f"{T('ar_ch')} {r + 1}", "", None) for r in range(ar["n_dst"])],
                           [(str(c + 1), labels[c], None) for c in range(ar["n_src"])])
        self.tc_redraw()

    def grid_click(self, r, c):
        if [r, c] in self.ar["map"]:
            self.ar["map"].remove([r, c])
        else:
            self.ar["map"].append([r, c])
        self.commit()

    def identity(self):
        self.ar["map"] = [[k, k] for k in range(min(self.ar["n_src"], self.ar["n_dst"]))]
        self.grid.update()
        self.commit()

    def mono_all(self):
        self.ar["map"] = [[d, 0] for d in range(self.ar["n_dst"])]
        self.grid.update()
        self.commit()

    def clear(self):
        self.ar["map"] = []
        self.grid.update()
        self.commit()

    def counts_changed(self, *_a):
        ar = self.ar
        ar["n_src"] = list(P.AR_SRC_LAYOUTS)[max(0, self.src_cb.currentIndex())]
        try:
            ar["n_dst"] = int(self.dst_cb.currentText())
        except ValueError:
            ar["n_dst"] = 2
        ar["map"] = [p for p in ar["map"] if p[0] < ar["n_dst"] and p[1] < ar["n_src"]]
        self.redraw()
        self.commit()

    def format_changed(self, *_a):
        self.ar["sr"] = P.AR_RATES[max(0, self.rate_cb.currentIndex())]
        self.ar["bits"] = P.AR_BITS[max(0, self.bits_cb.currentIndex())]
        self.commit()

    def goto(self, idx):
        if not (0 <= idx < len(self.win.outs)):
            return
        self.apply()
        self.out = self.win.outs[idx]
        self.out_cb.setCurrentIndex(idx)
        self.ar = P.ar_clean(json.loads(json.dumps(self.out.ar)))
        self.devices = self.device_list()
        self.fill_devices()
        self.sync_boxes()
        self.redraw()
        self.tc_sync()

    def commit(self):
        """Every change applies at once: a short pause first, so a run of clicks opens the device once."""
        self.commit_tm.start(350)

    def apply(self):
        self.commit_tm.stop()
        o = self.out
        new = P.ar_clean(json.loads(json.dumps(self.ar)))
        if new != P.ar_clean(json.loads(json.dumps(o.ar))):
            o.ar = new
            o.audio_apply()
            self.win.mark_dirty()
        self.sync_boxes()

    # -- LTC grid
    def tc_fill(self):
        T = self.win.T
        try:
            devs = P.pa_devices()
        except Exception:
            devs = []
        self.tc_names = [P.pa_dev_name(api, nm) for api, nm, _c, _sr in devs]
        self.tc_labels = [f"{nm}  ({api}, {c} ch)" for api, nm, c, _sr in devs]
        self.tc_chans = {P.pa_dev_name(api, nm): max(1, min(64, int(c or 2))) for api, nm, c, _sr in devs}
        cur = self.tc_cb.currentIndex()
        self.tc_cb.clear()
        self.tc_cb.addItems(self.tc_labels or [T("tc_grid_pick")])
        if 0 <= cur < self.tc_cb.count():
            self.tc_cb.setCurrentIndex(cur)

    def tc_dev(self):
        i = self.tc_cb.currentIndex()
        return self.tc_names[i] if 0 <= i < len(self.tc_names) else ""

    def tc_sync(self):
        c = self.out.tc_cfg or {}
        devs = [(x.tc_cfg or {}).get("dev") for x in self.win.outs]
        dev = c.get("dev") or next((d for d in devs if d), "")
        if dev in self.tc_names:
            self.tc_cb.setCurrentIndex(self.tc_names.index(dev))
        self.tc_redraw()

    def tc_used(self, dev):
        res = {}
        for o in self.win.outs:
            if str(o.ar.get("dev") or "") == dev:
                for d, _s in o.ar.get("map") or []:
                    res.setdefault(int(d), o.name.text())
        return res

    def tc_redraw(self):
        dev = self.tc_dev()
        n = self.tc_chans.get(dev, 2) if dev else 0
        snd = self.tc_used(dev) if dev else {}
        self.tc_grid.set_data([(("● " if o._tc is not None else "") + f"LTC · {o.name.text()}"[:24], "",
                                "#3ccf6e" if o._tc is not None else None) for o in self.win.outs],
                              [(str(c + 1), "♪" if c in snd else "", "#4a3a14" if c in snd else None) for c in range(n)])

    def tc_dot(self, r, c):
        if r >= len(self.win.outs):
            return None
        dev = self.tc_dev()
        cfg = self.win.outs[r].tc_cfg or {}
        if dev and cfg.get("dev") == dev and int(cfg.get("ch", 1)) - 1 == c:
            return "#f0b429" if c in self.tc_used(dev) else "#2fb45a"
        return None

    def tc_click(self, r, c):
        o = self.win.outs[r]
        dev = self.tc_dev()
        if not dev:
            return
        cfg = dict(o.tc_cfg or {})
        if cfg.get("dev") == dev and int(cfg.get("ch", 1)) - 1 == c:
            cfg["dev"] = ""
        else:
            cfg["dev"], cfg["ch"] = dev, c + 1
        o.tc_cfg = cfg
        if o._tc is not None:
            o.tc_stop()
            if cfg.get("dev"):
                err = o.tc_start()
                if err:
                    self.win.status(self.win.T("tc_err").format(err=err))
        self.win.mark_dirty()
        self.tc_redraw()

    # ================================================================ Effects
    def _build_fx(self, fxw):
        T, win = self.win.T, self.win
        self.target = None
        self.agc_names = {"": T("agc_off"), "light": T("agc_light"), "medium": T("agc_medium"), "strong": T("agc_strong")}
        v = QVBoxLayout(fxw)
        hrow = QHBoxLayout()
        lb = QLabel(T("fx_items"))
        lb.setStyleSheet("font-weight:bold; font-size:11pt;")
        hrow.addWidget(lb)
        hrow.addSpacing(30)
        hrow.addWidget(QLabel(T("fx_agc_master") + ":"))
        self.amb = QComboBox()
        self.amb.addItems(list(self.agc_names.values()))
        self.amb.setCurrentText(self.agc_names[P.agc_level(getattr(win, "agc_master", False))])
        self.amb.activated.connect(lambda _i: (setattr(win, "agc_master", next((k for k, n in self.agc_names.items()
                                                                                 if n == self.amb.currentText()), "") or False),
                                               win.fx_changed()))
        hrow.addWidget(self.amb)
        hrow.addStretch(1)
        v.addLayout(hrow)
        hl = QLabel(T("fx_hint"))
        hl.setProperty("kind", "hint")
        v.addWidget(hl)
        self.agf = QHBoxLayout()
        self.agf.addWidget(QLabel(T("agc_infl")))
        self.agw = {}
        self.agf.addStretch(1)
        v.addLayout(self.agf)
        self.items_sc = QScrollArea()
        self.items_sc.setWidgetResizable(True)
        v.addWidget(self.items_sc, 1)
        erow = QHBoxLayout()
        lb = QLabel(T("fx_eq"))
        lb.setStyleSheet("font-weight:bold; font-size:11pt;")
        erow.addWidget(lb)
        erow.addSpacing(16)
        erow.addWidget(QLabel(T("fx_target")))
        self.tgt_cb = QComboBox()
        self.tgt_cb.setMinimumWidth(360)
        self.tgt_cb.activated.connect(self.tgt_changed)
        erow.addWidget(self.tgt_cb)
        erow.addStretch(1)
        b = QPushButton(T("fx_flat"))
        b.clicked.connect(lambda: self.set_eq(None))
        erow.addWidget(b)
        v.addLayout(erow)
        rrow = QHBoxLayout()
        rrow.addWidget(QLabel(T("rta_label")))
        self.rta_cb = QComboBox()
        self.rta_cb.addItems([T("rta_off")] + [o.name.text() for o in win.outs])
        self.rta_cb.setCurrentIndex(1)
        self.rta_cb.activated.connect(lambda _i: self.rta_start())
        rrow.addWidget(self.rta_cb)
        self.rta_view = load_cfg().get("rta_view") if load_cfg().get("rta_view") in ("bars", "mountain") else "bars"
        from PySide6.QtWidgets import QRadioButton, QButtonGroup
        grp = QButtonGroup(self)
        for val, key in (("bars", "rta_bars"), ("mountain", "rta_mountain")):
            rb = QRadioButton(T(key))
            rb.setChecked(self.rta_view == val)
            rb.toggled.connect(lambda on, x=val: on and (setattr(self, "rta_view", x), save_cfg({"rta_view": x})))
            grp.addButton(rb)
            rrow.addWidget(rb)
        hl = QLabel(T("rta_hint"))
        hl.setProperty("kind", "hint")
        rrow.addWidget(hl)
        rrow.addStretch(1)
        v.addLayout(rrow)
        self.rta = {"feed": None, "out": None, "t": 0.0}
        self.eqg = EqGraph(self)
        v.addWidget(self.eqg)
        bands = QHBoxLayout()
        self.bsl, self.bval = [], []
        self.eq_lock = False
        for k, fr in enumerate(P.EQ_FREQS):
            c = QVBoxLayout()
            e = QLineEdit("0")
            e.setFixedWidth(52)
            e.setAlignment(Qt.AlignCenter)
            e.editingFinished.connect(lambda k=k, e=e: self._band_typed(k, e))
            c.addWidget(e, 0, Qt.AlignHCenter)
            sl = QSlider(Qt.Vertical)
            sl.setRange(int(-P.EQ_RANGE * 2), int(P.EQ_RANGE * 2))
            sl.setFixedHeight(120)
            sl.valueChanged.connect(lambda val, k=k: self.band_moved(k, val / 2.0))
            sl.mouseDoubleClickEvent = lambda _e, sl=sl: sl.setValue(0)
            c.addWidget(sl, 0, Qt.AlignHCenter)
            lb = QLabel(P.eq_label(fr))
            lb.setProperty("kind", "hint")
            lb.setAlignment(Qt.AlignCenter)
            c.addWidget(lb)
            bands.addLayout(c)
            self.bsl.append(sl)
            self.bval.append(e)
        v.addLayout(bands)
        self.fx_rows = {}
        QTimer.singleShot(300, self.rta_start)

    def _band_typed(self, k, e):
        try:
            g = max(-P.EQ_RANGE, min(P.EQ_RANGE, float(e.text().replace(",", ".").replace("+", ""))))
        except ValueError:
            return
        self.bsl[k].setValue(int(round(g * 2)))

    def items(self):
        return [x for x in self.win.items if not x.get("is_group")]

    def eq_of_target(self):
        return (self.target.get("eq") if self.target is not None else getattr(self.win, "eq_master", None)) or [0.0] * len(P.EQ_FREQS)

    def store(self, eq):
        eq = P.eq_clean(eq)
        if self.target is None:
            self.win.eq_master = eq
        else:
            self.target["eq"] = eq
            self.mark_rows()
        self.win.fx_changed()

    def show_eq(self):
        self.eq_lock = True
        for k, g in enumerate(self.eq_of_target()):
            self.bsl[k].setValue(int(round(g * 2)))
            self.bval[k].setText(f"{g:+.1f}" if abs(g) >= 0.05 else "0")
        self.eq_lock = False
        self.eqg.update()

    def set_eq(self, eq):
        self.store(eq)
        self.show_eq()

    def band_moved(self, k, g):
        if self.eq_lock:
            return
        self.bval[k].setText(f"{g:+.1f}" if abs(g) >= 0.05 else "0")
        eq = list(self.eq_of_target())
        eq[k] = g
        self.store(eq)
        self.eqg.update()

    def pick(self, it):
        items = self.items()
        if it is not None and it not in items:
            it = None
        self.target = it
        self.tgt_cb.setCurrentIndex(0 if it is None else 1 + items.index(it))
        self.mark_rows()
        self.show_eq()

    def tgt_changed(self, i):
        items = self.items()
        self.pick(None if i <= 0 or i - 1 >= len(items) else items[i - 1])

    def mark_rows(self):
        for it, b, *_r in self.fx_rows.values():
            on = bool(P.eq_clean(it.get("eq")))
            b.setText("EQ •" if on else "EQ")
            b.setProperty("kind", "accent" if self.target is it else "smalltext")
            b.style().unpolish(b)
            b.style().polish(b)

    def fx_rebuild(self):
        T = self.win.T
        inner = QWidget()
        g = QGridLayout(inner)
        g.setContentsMargins(0, 0, 0, 0)
        g.setVerticalSpacing(2)
        g.setColumnStretch(2, 1)
        self.fx_rows = {}
        items = self.items()
        self.tgt_cb.clear()
        self.tgt_cb.addItems([T("fx_master")] + [f"{k + 1}. {x.get('name') or os.path.basename(x.get('path') or '')}"
                                                 for k, x in enumerate(items)])
        if not items:
            hl = QLabel(T("fx_no_items"))
            hl.setProperty("kind", "hint")
            g.addWidget(hl, 0, 0)
        for k, it in enumerate(items):
            name = it.get("name") or os.path.basename(it.get("path") or "")
            n = QLabel(f"{k + 1}.")
            n.setProperty("kind", "hint")
            n.setFixedWidth(30)
            n.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
            g.addWidget(n, k, 0)
            nl = QLabel(name if len(name) <= 48 else name[:46] + "…")
            nl.setMinimumWidth(300)
            g.addWidget(nl, k, 1)
            g0 = float(it.get("gain_db") or 0.0)
            sl = QSlider(Qt.Horizontal)
            sl.setRange(-80, 24)                        # 0.5 dB steps, -40 .. +12 dB
            sl.setValue(int(round(g0 * 2)))
            lab = QLabel(f"{g0:+.1f} dB" if abs(g0) >= 0.05 else "0 dB")
            lab.setFixedWidth(70)

            def moved(val, it=it, lab=lab):
                gg = val / 2.0
                it["gain_db"] = gg
                lab.setText(f"{gg:+.1f} dB" if abs(gg) >= 0.05 else "0 dB")
                self.win.fx_changed()
                self.win.mark_dirty()
            sl.valueChanged.connect(moved)
            sl.mouseDoubleClickEvent = lambda _e, sl=sl: sl.setValue(0)
            g.addWidget(sl, k, 2)
            g.addWidget(lab, k, 3)
            g.addWidget(QLabel("AGC"), k, 4)
            acb = QComboBox()
            acb.addItems(list(self.agc_names.values()))
            acb.setCurrentText(self.agc_names[P.agc_level(it.get("agc"))])
            acb.activated.connect(lambda _i, it=it, acb=acb: (it.__setitem__("agc", next((kk for kk, nn in self.agc_names.items()
                                                                                          if nn == acb.currentText()), "") or False),
                                                             self.win.fx_changed(), self.win.mark_dirty()))
            g.addWidget(acb, k, 5)
            b = QPushButton("EQ")
            b.setFixedWidth(56)
            b.clicked.connect(lambda _=False, it=it: self.pick(it))
            g.addWidget(b, k, 6)
            self.fx_rows[id(it)] = (it, b, nl, name)
        g.setRowStretch(len(items), 1)
        self.items_sc.setWidget(inner)
        self.pick(self.target)
        self._playing_mark(True)

    def _playing_mark(self, force=False):
        on = {id(o.eng.cur) for o in self.win.outs if o.eng.cur is not None}
        for o in self.win.outs:
            for it in o.eng.pip_items().values():
                on.add(id(it))
        if not force and on == getattr(self, "_playing", None):
            return
        self._playing = on
        th = P.THEMES[self.win.theme]
        for it, _b, nl, name in self.fx_rows.values():
            p_ = id(it) in on
            nl.setText(("▶ " if p_ else "") + (name if len(name) <= 46 else name[:44] + "…"))
            nl.setStyleSheet(f"color:{th['GREEN']}; font-weight:bold;" if p_ else "")

    def _agc_meters(self):
        th = P.THEMES[self.win.theme]
        nums = [o.num for o in self.win.outs]
        if sorted(self.agw) != sorted(nums):
            for w_ in list(self.agw.values()):
                for x in w_:
                    x.deleteLater()
            self.agw = {}
            for o in self.win.outs:
                nm = QLabel(o.name.text())
                from PySide6.QtWidgets import QProgressBar
                bar = QProgressBar()
                bar.setRange(0, 100)
                bar.setTextVisible(False)
                bar.setFixedSize(70, 10)
                lb = QLabel("—")
                lb.setProperty("kind", "hint")
                lb.setFixedWidth(110)
                for x in (nm, bar, lb):
                    self.agf.insertWidget(self.agf.count() - 1, x)
                self.agw[o.num] = (nm, bar, lb)
        for o in self.win.outs:
            _nm, bar, lb = self.agw[o.num]
            v = o.agc_influence()
            if v is None:
                bar.setValue(0)
                lb.setText(self.win.T("agc_infl_off"))
                continue
            g, pct = v
            bar.setValue(int(pct))
            bar.setStyleSheet(f"QProgressBar::chunk{{background:{th['GREEN'] if pct < 40 else ('#f5c518' if pct < 75 else th['RED'])};}}")
            lb.setText(f"{g:+.1f} dB · {pct:.0f} %")

    def rta_stop(self):
        f, self.rta["feed"], self.rta["out"] = self.rta["feed"], None, None
        if f is not None:
            f.stop()

    def rta_start(self):
        self.rta_stop()
        k = self.rta_cb.currentIndex()
        outs = list(self.win.outs)
        ff = find_ffmpeg()
        if k <= 0 or k - 1 >= len(outs) or np is None or not ff:
            self.eqg.update()
            return
        o = outs[k - 1]
        f = P.RtaFeed(ff, o.audio_source, o.audio_pos)
        f.af = o.fx_for()
        f.start()
        self.rta["feed"], self.rta["out"] = f, o

    # ================================================================ VST
    def _build_vst(self, vw):
        T = self.win.T
        v = QVBoxLayout(vw)
        if not P.vst_available():
            P.VST_OK["on"] = False
            box = QHBoxLayout()
            lb = QLabel(T("vst_missing"))
            lb.setWordWrap(True)
            box.addWidget(lb, 1)
            if not P.FROZEN:
                b = QPushButton(T("vst_install"))
                b.clicked.connect(self.vst_install)
                box.addWidget(b)
            v.addLayout(box)
        else:
            P.VST_OK["on"] = True
        hl = QLabel(T("vst_hint"))
        hl.setWordWrap(True)
        hl.setProperty("kind", "hint")
        v.addWidget(hl)
        top = QHBoxLayout()
        top.addWidget(QLabel(T("vst_target")))
        self.vtgt = QComboBox()
        self.vtgt.setMinimumWidth(420)
        self.vtgt.activated.connect(lambda _i: self.vst_show())
        top.addWidget(self.vtgt)
        top.addStretch(1)
        v.addLayout(top)
        mid = QHBoxLayout()
        from PySide6.QtWidgets import QListWidget
        self.vlb = QListWidget()
        self.vlb.itemDoubleClicked.connect(lambda _i: self.vst_edit())
        mid.addWidget(self.vlb, 1)
        btns = QVBoxLayout()
        self.vadd = QPushButton(T("vst_add"))
        self.vadd.clicked.connect(self.vst_add_menu)
        btns.addWidget(self.vadd)
        for key, fn in (("vst_edit", self.vst_edit), ("vst_bypass", self.vst_bypass), ("vst_up", lambda: self.vst_move(-1)),
                        ("vst_down", lambda: self.vst_move(1)), ("vst_remove", self.vst_remove)):
            b = QPushButton(T(key))
            b.clicked.connect(fn)
            btns.addWidget(b)
        btns.addStretch(1)
        mid.addLayout(btns)
        v.addLayout(mid, 1)
        self.vstate = QLabel("")
        self.vstate.setProperty("kind", "hint")
        v.addWidget(self.vstate)
        self.vtargets = []
        self.vst_fill()

    def vst_install(self):
        T = self.win.T
        self.win.status(T("vst_installing"))
        res = {}

        def work():
            import subprocess
            r = subprocess.run([sys.executable, "-m", "pip", "install", "--disable-pip-version-check", "pedalboard"], capture_output=True,
                               text=True, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            res["ok"] = r.returncode == 0 and P.vst_available()
        th_ = threading.Thread(target=work, daemon=True)
        th_.start()
        tm = QTimer(self)

        def poll():
            if th_.is_alive():
                return
            tm.stop()
            if res.get("ok"):
                P.VST_OK["on"] = True
            self.win.status(T("vst_inst_ok" if res.get("ok") else "vst_inst_fail"))
        tm.timeout.connect(poll)
        tm.start(300)

    def vst_fill(self):
        T = self.win.T
        k = self.vtgt.currentIndex()
        self.vtargets = [("out", o) for o in self.win.outs] + [("item", it) for it in self.items()]
        labels = []
        for kind, obj in self.vtargets:
            if kind == "out":
                n = len(P.vst_clean(obj.vst))
                labels.append(f"⇉ {T('vst_t_out')}: {obj.name.text()}" + (f"  ({n})" if n else ""))
            else:
                nm = obj.get("name") or os.path.basename(obj.get("path") or "")
                n = len(P.vst_clean(obj.get("vst")))
                labels.append(f"⤓ {T('vst_t_in')}: {nm[:60]}" + (f"  ({n})" if n else ""))
        self.vtgt.clear()
        self.vtgt.addItems(labels)
        if labels:
            self.vtgt.setCurrentIndex(min(max(0, k), len(labels) - 1))
        self.vst_show()

    def vst_cur(self):
        k = self.vtgt.currentIndex()
        return self.vtargets[k] if 0 <= k < len(self.vtargets) else (None, None)

    def vst_get(self):
        kind, obj = self.vst_cur()
        if obj is None:
            return []
        return P.vst_clean(obj.vst if kind == "out" else obj.get("vst"))

    def vst_set(self, ch):
        kind, obj = self.vst_cur()
        if obj is None:
            return
        if kind == "out":
            obj.vst = ch
        else:
            obj["vst"] = ch
        self.win.mark_dirty()
        self.vst_fill()

    def vst_show(self):
        T = self.win.T
        row = self.vlb.currentRow()
        self.vlb.clear()
        for k, e in enumerate(self.vst_get()):
            self.vlb.addItem(f"{k + 1}.  {e['name']}" + (f"   — {T('vst_bypassed')}" if e["bypass"] else ""))
        if 0 <= row < self.vlb.count():
            self.vlb.setCurrentRow(row)
        kind, obj = self.vst_cur()
        if kind == "out" and getattr(obj, "_pa", None) is not None and obj._pa.chain is not None:
            self.vstate.setText(T("vst_live").format(dev=(getattr(obj, "_pa_vst_dev", None) or (None, None))[1] or obj.ar["dev"]))
        else:
            self.vstate.setText("")

    def vst_add_path(self, path):
        if not path:
            return
        ch = self.vst_get()
        if len(ch) >= 8:
            return
        ch.append({"path": path, "name": os.path.splitext(os.path.basename(path.rstrip("\\/")))[0], "state": "", "bypass": False})
        self.vst_set(P.vst_clean(ch))

    def vst_add_menu(self):
        T = self.win.T
        m = QMenu(self)
        found = P.vst_scan()
        if not found:
            a = m.addAction(T("vst_none_found"))
            a.setEnabled(False)
        for nm, pth in found[:60]:
            m.addAction(nm, lambda pp=pth: self.vst_add_path(pp))
        m.addSeparator()

        def add_file():
            d0 = next((d for d in P.VST_DIRS if d and os.path.isdir(d)), "")
            pth, _ = QFileDialog.getOpenFileName(self, T("vst_add"), d0, f"VST3 (*.vst3);;{T('ft_all')} (*.*)")
            self.vst_add_path(pth)
        m.addAction(T("vst_add_file"), add_file)
        m.exec(self.vadd.mapToGlobal(self.vadd.rect().bottomLeft()))

    def vst_sel(self):
        r = self.vlb.currentRow()
        return r if r >= 0 else None

    def vst_remove(self):
        k = self.vst_sel()
        if k is not None:
            ch = self.vst_get()
            del ch[k]
            self.vst_set(ch)

    def vst_move(self, d):
        k = self.vst_sel()
        ch = self.vst_get()
        if k is None or not (0 <= k + d < len(ch)):
            return
        ch[k], ch[k + d] = ch[k + d], ch[k]
        self.vst_set(ch)
        self.vlb.setCurrentRow(k + d)

    def vst_bypass(self):
        k = self.vst_sel()
        if k is not None:
            ch = self.vst_get()
            ch[k]["bypass"] = not ch[k]["bypass"]
            self.vst_set(ch)

    def vst_edit(self):
        """The plug-in's own window (a process of its own: a crash there never takes the app down); its state comes back."""
        import base64
        import subprocess
        import tempfile
        T = self.win.T
        k = self.vst_sel()
        ch = self.vst_get()
        if k is None or k >= len(ch):
            return
        if not P.vst_available():
            self.win.status(T("vst_missing_short"))
            return
        e = ch[k]
        kind, obj = self.vst_cur()
        sf = os.path.join(tempfile.gettempdir(), f"mmp_vst_{os.getpid()}_{int(time.time() * 1000)}.state")
        try:
            with open(sf, "wb") as fh:
                fh.write(base64.b64decode(e["state"]) if e["state"] else b"")
        except Exception:
            pass
        cmd = ([sys.executable] if P.FROZEN else [sys.executable, os.path.abspath(P.__file__)]) + ["--mmp-vst-editor", e["path"], sf]
        self.win.status(T("vst_editing").format(name=e["name"]))
        try:
            proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
        except OSError as exc:
            self.win.status(T("vst_edit_fail").format(err=str(exc)[:90]))
            return
        if P.IS_WIN:                                    # the plug-in's window inside a normal window of the app
            self._vst_host = VstHostWindow(self.win, proc, e["name"])
        res = {}

        def work():
            try:
                er = proc.stderr.read() or ""
                proc.wait(timeout=60)
                res["data"] = open(sf, "rb").read() if os.path.isfile(sf) else b""
                res["err"] = (er or "").strip()[-200:] if proc.returncode else ""
            except Exception as exc:
                res["data"], res["err"] = b"", str(exc)[:200]
            finally:
                try:
                    os.remove(sf)
                except OSError:
                    pass
        th_ = threading.Thread(target=work, daemon=True, name="vst-editor")
        th_.start()
        tm = QTimer(self.win)

        def done():
            if th_.is_alive():
                return
            tm.stop()
            if res.get("err"):
                P.diag_log(f"VST editor «{e['name']}»: {res['err']}")
                self.win.status(T("vst_edit_fail").format(err=res["err"][:90]))
                return
            tgt = P.vst_clean(obj.vst if kind == "out" else obj.get("vst"))
            for x in tgt:
                if x["path"] == e["path"] and x["state"] == e["state"]:
                    x["state"] = base64.b64encode(res["data"]).decode("ascii") if res.get("data") else x["state"]
                    break
            if kind == "out":
                obj.vst = tgt
            else:
                obj["vst"] = tgt
            self.win.mark_dirty()
            self.win.status(T("vst_edit_ok").format(name=e["name"]))
            if AudioDialog._inst is self:
                self.vst_show()
        tm.timeout.connect(done)
        tm.start(300)

    # ================================================================
    def _tick(self):
        self.eqg.update() if self.rta["feed"] is not None and self.nb.currentIndex() == 1 else None
        self._n = getattr(self, "_n", 0) + 1
        if self._n % 5 == 0:
            if self.nb.currentIndex() == 0:
                self._info()
            elif self.nb.currentIndex() == 1:
                self._agc_meters()
                self._playing_mark()
                f, o = self.rta["feed"], self.rta["out"]
                if f is not None and o is not None and o in self.win.outs:
                    af = o.fx_for()
                    if af != f.af:
                        f.af, f.dec_src = af, None

    def closeEvent(self, e):
        self.apply()
        self.rta_stop()
        self.tm.stop()
        AudioDialog._inst = None
        super().closeEvent(e)


class NdiDialog(QDialog):
    """«NDI Output…» (the classic window): on / off, source name (and how it is seen on the network), groups, format, colour, low
    latency, quality, what is being sent now; Apply / OK / Cancel."""
    _open = {}

    @classmethod
    def open_for(cls, card):
        d = cls._open.get(id(card))
        if d is not None:
            d.raise_()
            d.activateWindow()
            return
        d = cls._open[id(card)] = cls(card)
        d.show()

    def __init__(self, card):
        super().__init__(card.win)
        from PySide6.QtWidgets import QRadioButton, QButtonGroup
        import socket
        self.card, win = card, card.win
        T = win.T
        self.host = socket.gethostname().split(".")[0].upper()
        cfg = dict(card.ndi_cfg_get())
        self.setWindowTitle(T("ndi_dlg_title").format(name=card.name.text()))
        g = QGridLayout(self)
        g.setContentsMargins(14, 14, 14, 14)
        g.setVerticalSpacing(4)
        self.on = QCheckBox(T("ndi_dlg_on"))
        self.on.setChecked(card.ndi_sender is not None)
        g.addWidget(self.on, 0, 0, 1, 2)
        g.addWidget(QLabel(T("ndi_dlg_name")), 1, 0)
        self.name = QLineEdit(cfg["name"])
        self.name.setMinimumWidth(260)
        g.addWidget(self.name, 1, 1)
        self.seen = QLabel()
        self.seen.setProperty("kind", "hint")
        g.addWidget(self.seen, 2, 1)
        self.name.textChanged.connect(self._seen)
        self._seen()
        g.addWidget(QLabel(T("ndi_dlg_groups")), 3, 0)
        self.groups = QLineEdit(cfg["groups"])
        g.addWidget(self.groups, 3, 1)
        hl = QLabel(T("ndi_dlg_groups_hint"))
        hl.setProperty("kind", "hint")
        g.addWidget(hl, 4, 1)

        def radios(row, label, pairs, cur):
            g.addWidget(QLabel(T(label)), row, 0, Qt.AlignTop)
            box = QVBoxLayout()
            grp = QButtonGroup(self)
            for val, key in pairs:
                rb = QRadioButton(T(key))
                rb.setProperty("val", val)
                rb.setChecked(val == cur)
                grp.addButton(rb)
                box.addWidget(rb)
            g.addLayout(box, row, 1)
            return grp, box
        self.fmt, fbox = radios(5, "ndi_dlg_fmt", (("hb", "ndi_fmt_hb"), ("hx3", "ndi_fmt_hx3")),
                                cfg["fmt"] if (cfg["fmt"] != "hx3" or P.ndi_hx3_ok()) else "hb")
        if not P.ndi_hx3_ok():
            self.fmt.buttons()[1].setEnabled(False)
        hl = QLabel(T("ndi_hx3_note"))
        hl.setWordWrap(True)
        hl.setFixedWidth(330)
        hl.setMinimumHeight(hl.heightForWidth(330) + 6)
        hl.setProperty("kind", "hint")
        fbox.addWidget(hl)
        self.col, _b = radios(6, "ndi_dlg_color", (("auto", "ndi_col_auto"), ("bgra", "ndi_col_bgra")), cfg["color"])
        self.ll = QCheckBox(T("ndi_low_lat"))
        self.ll.setChecked(bool(cfg.get("lowlat")))
        g.addWidget(self.ll, 7, 1)
        hl = QLabel(T("ndi_low_lat_out_hint"))
        hl.setWordWrap(True)
        hl.setFixedWidth(330)
        hl.setMinimumHeight(hl.heightForWidth(330) + 6)
        hl.setProperty("kind", "hint")
        g.addWidget(hl, 8, 1)
        g.addWidget(QLabel(T("ndi_quality")), 9, 0)
        self.q = QComboBox()
        self.q.addItems(["1", "1/2", "1/4"])
        self.q.setCurrentText(getattr(card, "ndi_quality", "1"))
        self.q.setFixedWidth(90)
        g.addWidget(self.q, 9, 1)
        hl = QLabel(T("ndi_quality_hint"))
        hl.setProperty("kind", "hint")
        g.addWidget(hl, 10, 1)
        self.stat = QLabel()
        self.stat.setWordWrap(True)
        self.stat.setFixedWidth(420)
        self.stat.setMinimumHeight(44)
        self.stat.setProperty("kind", "hint")
        g.addWidget(self.stat, 11, 0, 1, 2)
        bar = QHBoxLayout()
        bar.addStretch(1)
        for key, fn in (("btn_apply", lambda: self.apply_(False)), (None, self.apply_), ("yt_btn_cancel", self.close)):
            b = QPushButton(T(key) if key else "OK")
            b.clicked.connect(fn)
            bar.addWidget(b)
        g.addLayout(bar, 12, 0, 1, 2)
        g.setSizeConstraint(QLayout.SetFixedSize)
        self.tm = QTimer(self)
        self.tm.timeout.connect(self._tick)
        self.tm.start(1000)
        self._tick()

    def _seen(self):
        self.seen.setText(self.card.win.T("ndi_dlg_seen_as").format(full=f"{self.host} ({self.name.text().strip() or self.card.name.text()})"))

    def _tick(self):
        T, s = self.card.win.T, self.card.ndi_sender
        if s is None:
            self.stat.setText(T("ndi_dlg_off"))
            return
        sz = s.size_value or (0, 0)
        self.stat.setText(T("ndi_dlg_now").format(name=f"{self.host} ({getattr(s, 'src_name', '') or self.card.name.text()})", w=sz[0],
                                                  h=sz[1], fps=f"{s.fps_value:g}", mode="Qt (GPU)",
                                                  what=T("ndi_dlg_img") if s.sending else T("ndi_dlg_black"),
                                                  lib=("libndi (ctypes)" if isinstance(P.ndi, P.NdiCtypes) else "ndi-python")))

    def apply_(self, close=True):
        card = self.card
        pick = lambda grp, d: next((b.property("val") for b in grp.buttons() if b.isChecked()), d)
        new = P.ndi_cfg_clean({"name": self.name.text(), "groups": self.groups.text(), "fmt": pick(self.fmt, "hb"),
                               "color": pick(self.col, "auto"), "lowlat": self.ll.isChecked()})
        changed = new != card.ndi_cfg_get()
        card.ndi_cfg = new
        if self.q.currentText() != getattr(card, "ndi_quality", "1"):
            card.ndi_quality = self.q.currentText()
            card.tap.dirty = True
        if self.on.isChecked() and card.ndi_sender is None:
            card.ndi_start()
        elif not self.on.isChecked() and card.ndi_sender is not None:
            card.ndi_stop(silent=False)
        elif changed and card.ndi_sender is not None:
            card.ndi_stop()
            card.ndi_start(silent=True)
        card.win.mark_dirty()
        if close:
            self.close()

    def closeEvent(self, e):
        NdiDialog._open.pop(id(self.card), None)
        super().closeEvent(e)


class RecDialog(QDialog):
    """«Record» (the classic window): the output's size / fps, format, bitrates, folder, encoder, preset, sound, the REC checkbox."""
    _open = {}

    @classmethod
    def open_for(cls, card):
        d = cls._open.get(id(card))
        if d is not None:
            d.raise_()
            d.activateWindow()
            return
        d = cls._open[id(card)] = cls(card)
        d.show()

    def __init__(self, card):
        super().__init__(card.win)
        self.card, win = card, card.win
        T = win.T
        if not find_ffmpeg() or np is None:
            QMessageBox.critical(win, P._ico_split(T("btn_rec"))[1], T("rec_no_ffmpeg"))
            QTimer.singleShot(0, self.close)
        st = P.rec_settings_clean(load_cfg().get("rec"))
        self.setWindowTitle(f"{card.name.text()} — {T('rec_title')}")
        g = QGridLayout(self)
        g.setContentsMargins(14, 14, 14, 14)
        self.fmt_keys = list(P.REC_FORMATS)
        W, H, fps = card.rec_format()
        g.addWidget(QLabel(T("rec_from_out")), 0, 0)
        lb = QLabel(f"{W} × {H} · {fps:g} fps")
        lb.setStyleSheet("font-weight:bold;")
        g.addWidget(lb, 0, 1, 1, 2)

        def combo(row, key, items, cur):
            g.addWidget(QLabel(T(key)), row, 0)
            cb = QComboBox()
            cb.addItems(items)
            cb.setCurrentIndex(cur)
            cb.setMinimumWidth(260)
            g.addWidget(cb, row, 1, 1, 2)
            return cb
        self.cbf = combo(1, "rec_fmt", [P.REC_FORMATS[k][0] for k in self.fmt_keys], self.fmt_keys.index(st["fmt"]))
        self.cbv = combo(2, "rec_vbr", [f"{x} Mbps" for x in P.REC_VBR], P.REC_VBR.index(st["vbr"]))
        self.cba = combo(3, "rec_abr", [f"{x} kbps" for x in P.REC_ABR], P.REC_ABR.index(st["abr"]))
        g.addWidget(QLabel(T("rec_dir")), 4, 0)
        self.dir = QLineEdit(st["dir"])
        g.addWidget(self.dir, 4, 1)
        b = QPushButton("…")
        b.setFixedWidth(32)
        b.clicked.connect(self._browse)
        g.addWidget(b, 4, 2)
        enc_now = ", ".join((P.HW.get("enc") or {}).values())

        def enc_label(k):
            if k == "auto":
                return T("rec_enc_auto").format(enc=enc_now or T("rec_enc_cpu_short"))
            if k == "cpu":
                return T("rec_enc_cpu")
            return P.REC_ENC_LABEL[k] + ("  ✓" if P.hw_enc_name(k, "h264") in (P.HW.get("enc") or {}).values() else "")
        self.cbe = combo(5, "rec_enc", [enc_label(k) for k in P.REC_ENCS], P.REC_ENCS.index(st["enc"]))
        self.cbp = combo(6, "rec_preset", [T("rec_pr_" + k) for k in P.REC_PRESETS], P.REC_PRESETS.index(st["preset"]))
        self.cbm = combo(7, "rec_amode", [T("rec_post"), T("rec_pre")], 0 if st["amode"] == "post" else 1)
        self.hint = QLabel()
        self.hint.setWordWrap(True)
        self.hint.setFixedWidth(390)
        self.hint.setMinimumHeight(self.hint.heightForWidth(390) + 6)
        self.hint.setProperty("kind", "hint")
        g.addWidget(self.hint, 8, 0, 1, 3)
        self.cbf.currentIndexChanged.connect(self._fmt_changed)
        self._fmt_changed()
        bar = QHBoxLayout()
        self.chk = QCheckBox(T("rec_chk"))
        self.chk.setChecked(card.rec is not None)
        self.chk.toggled.connect(self._toggle)
        bar.addWidget(self.chk)
        self.st = QLabel()
        self.st.setProperty("kind", "hint")
        bar.addWidget(self.st)
        bar.addStretch(1)
        bar.addWidget(win.kbtn("btn_close", self.close))
        g.addLayout(bar, 9, 0, 1, 3)
        g.setSizeConstraint(QLayout.SetFixedSize)
        self.tm = QTimer(self)
        self.tm.timeout.connect(self._refresh)
        self.tm.start(500)

    def _browse(self):
        d = QFileDialog.getExistingDirectory(self, "", self.dir.text() if os.path.isdir(self.dir.text()) else os.path.expanduser("~"))
        if d:
            self.dir.setText(d)

    def _fmt_changed(self, *_a):
        _l, _c, vc, ac = P.REC_FORMATS[self.fmt_keys[self.cbf.currentIndex()]]
        v = vc in ("h264", "h265")
        for cb in (self.cbv, self.cbe, self.cbp):
            cb.setEnabled(v)
        self.cba.setEnabled(ac in ("aac", "mp3"))
        T = self.card.win.T
        self.hint.setText(T("rec_hint") + ("\n" + T("rec_hint_pcm") if ac == "pcm" else ""))
        self.hint.setMinimumHeight(self.hint.heightForWidth(390) + 6)

    def _start(self):
        T = self.card.win.T
        new = P.rec_settings_clean({"fmt": self.fmt_keys[self.cbf.currentIndex()], "vbr": P.REC_VBR[self.cbv.currentIndex()],
                                    "abr": P.REC_ABR[self.cba.currentIndex()], "dir": self.dir.text().strip(),
                                    "amode": "post" if self.cbm.currentIndex() <= 0 else "pre",
                                    "enc": P.REC_ENCS[max(0, self.cbe.currentIndex())],
                                    "preset": P.REC_PRESETS[max(0, self.cbp.currentIndex())]})
        vc_ = P.REC_FORMATS[new["fmt"]][2]
        if vc_ in ("h264", "h265") and new["enc"] not in ("auto", "cpu"):
            name = P.hw_enc_name(new["enc"], vc_)
            QApplication.setOverrideCursor(Qt.WaitCursor)
            try:
                ok, err = P.hw_enc_check(find_ffmpeg(), name)
            finally:
                QApplication.restoreOverrideCursor()
            if not ok:
                why = " | ".join(x for x in err.strip().splitlines() if x.strip())[-400:]
                QMessageBox.critical(self, P._ico_split(T("btn_rec"))[1],
                                     T("rec_enc_fail").format(enc=f"{P.REC_ENC_LABEL[new['enc']]} ({name})", err=why or "?"))
                return False
        save_cfg({"rec": new})
        err = self.card.rec_start(new)
        if err:
            QMessageBox.critical(self, P._ico_split(T("btn_rec"))[1], err)
            return False
        return True

    def _toggle(self, on):
        if on:
            if not self.card.row_btns["rec"].isEnabled() or not self._start():
                self.chk.blockSignals(True)
                self.chk.setChecked(False)
                self.chk.blockSignals(False)
        elif self.card.rec is not None:
            self.card.rec_stop()

    def _refresh(self):
        r = self.card.rec
        if self.chk.isChecked() != (r is not None):
            self.chk.blockSignals(True)
            self.chk.setChecked(r is not None)
            self.chk.blockSignals(False)
        self.st.setText("" if r is None else self.card.win.T("rec_running").format(t=P.fmt_duration(int(r.elapsed()))))

    def closeEvent(self, e):
        RecDialog._open.pop(id(self.card), None)
        super().closeEvent(e)


class TapRtmpStreamer(P.RtmpStreamer):
    """«Live Stream» of a Qt output (RTMP / SRT / MPEG2-TS / LAN): the classic interface's streamer fed with the Output Tap."""

    def __init__(self, ffmpeg, cfg, tap, audio=None):
        self.tap = tap
        super().__init__(ffmpeg, cfg, lambda: None, lambda t=tap: t.size_value, audio)

    def _grab(self):
        s = self.tap._slot
        if s is None:
            return None
        f = s[0]
        return f.shape[1], f.shape[0], f


class TapSt2110Sender(P.St2110Sender):
    """«10 bits (ST 2110)» of a Qt output: the classic interface's sender fed with the Output Tap."""

    def __init__(self, name, tap, ff, cfg, size, fps, sdp):
        self.tap = tap
        super().__init__(name, lambda: None, lambda t=tap: t.size_value, lambda t=tap: t.fps_value, ff, cfg, size, fps, sdp)

    def _grab(self):
        s = self.tap._slot
        return s if s is not None else self._grab_black()


class OutputIO2:
    """Live Stream, virtual microphone, LTC timecode, ST 2110 and DMX of an output (mixed into OutputCard)."""

    # ---- what the output plays, for the sound followers (Live Stream «Output audio», virtual microphone)
    def audio_source(self):
        it = self.eng.cur
        if it is None or it.get("is_countdown") or it.get("is_slideshow") or is_live_item(it):
            return None
        path = it.get("path") or ""
        if os.path.isfile(path) and os.path.splitext(path)[1].lower() in (P.VIDEO_EXT | P.AUDIO_EXT):
            return path
        return None

    def audio_pos(self):
        try:
            return self.eng.m.time_pos, bool(self.eng.m.pause)
        except Exception:
            return None, False

    # ---- Live Stream
    def rtmp_live(self, k=None):
        sts = self.rtmps if k is None else [self.rtmps[k]]
        return any(st is not None and st.state in ("starting", "live") for st in sts)

    def rtmp_ui(self):
        b = self.row_btns["rtmp"]
        live = self.rtmp_live()
        n = sum(1 for k in range(P.RTMP_TABS) if self.rtmp_live(k))
        warn = bool(live and any(st is not None and st.unstable for st in self.rtmps) and int(time.monotonic() * 3) % 2 == 0)
        txt = ("● " if live else "") + P._ico_split(self.win.T("btn_rtmp_out"))[1] + (f" ×{n}" if n > 1 else "")
        if b.text() != txt:
            b.setText(txt)
        b.setStyleSheet("color:#f0b429; font-weight:bold;" if warn else
                        f"color:{P.THEMES[self.win.theme]['RED']}; font-weight:bold;" if live else "")

    def rtmp_start(self, k=0):
        T = self.win.T
        ff = find_ffmpeg()
        if not ff:
            self.win.status(T("ss_conv_noff"))
            return False
        cfg = dict(P.rtmp_clean(self.rtmp_cfgs[k]), kind=P.STREAM_KINDS[k])
        if not P.rtmp_target(cfg):
            self.win.status(T("rt_need_url").format(name=self.rtmp_cfgs[k].get("name") or P.STREAM_TAB_NAMES[k]))
            return False
        self.rtmp_stop(k)
        feed = P.RtmpAudioFeed(ff, self.audio_source, self.audio_pos, cfg["asr"]) if cfg["adev"] == P.RTMP_AUDIO_OUT else None
        self.tap.use(f"rtmp{k}", True)
        st = TapRtmpStreamer(ff, cfg, self.tap, feed)
        self.rtmps[k] = st
        st.start()
        self.rtmp_ui()
        self.win.io_tick_start()
        return True

    def rtmp_stop(self, k=None):
        for j in (range(P.RTMP_TABS) if k is None else [k]):
            st, self.rtmps[j] = self.rtmps[j], None
            if st is not None:
                st.stop()
                self.tap.use(f"rtmp{j}", False)
        self.rtmp_ui()

    def rtmp_menu(self):
        T = self.win.T
        m = QMenu(self)
        tabs = self.rtmp_cfgs
        ready = [k for k in range(P.RTMP_TABS) if tabs[k].get("in_all", True) and P.rtmp_target(dict(tabs[k], kind=P.STREAM_KINDS[k]))]
        if self.rtmp_live():
            m.addAction("■ " + T("ls_stop_all"), lambda: self.rtmp_stop())
        else:
            a = m.addAction("▶ " + T("ls_start_all"), lambda: [self.rtmp_start(k) for k in ready])
            a.setEnabled(bool(ready))
        m.addSeparator()
        for k in range(P.RTMP_TABS):
            nm = tabs[k].get("name") or P.STREAM_TAB_NAMES[k]
            if self.rtmp_live(k):
                m.addAction(T("ls_stop_n").format(n=nm), lambda kk=k: self.rtmp_stop(kk))
            else:
                ok = bool(P.rtmp_target(dict(tabs[k], kind=P.STREAM_KINDS[k])))
                m.addAction(T("ls_start_n").format(n=nm) + ("" if ok else "  " + T("ls_not_set")),
                            (lambda kk=k: self.rtmp_start(kk)) if ok else (lambda kk=k: RtmpDialog.open_for(self, kk)))
        m.addSeparator()
        m.addAction(T("ls_settings"), lambda: RtmpDialog.open_for(self))
        b = self.row_btns["rtmp"]
        m.exec(b.mapToGlobal(b.rect().bottomLeft()))

    # ---- virtual microphone (Windows: the app's own DirectShow filter)
    def vmic_name_get(self):
        nm = getattr(self, "vmic_name", None)
        if isinstance(nm, str) and nm.strip():
            return nm.strip()
        return re.sub(r'["|\r\n]', " ", f"MMP - {self.name.text()} Audio").strip()[:60]

    def vmic_toggle(self, on=None):
        on = (self.vmic is None) if on is None else on
        self.vmic_stop()
        if on:
            self.vmic_start()
        self._sync_checks()

    def vmic_start(self, silent=False):
        T, win = self.win.T, self.win
        if not P.IS_WIN:
            if not silent:
                win.status(T("vmic_win_only"))
            return False
        ff = find_ffmpeg()
        if not ff:
            win.status(T("ss_conv_noff"))
            return False
        if not P._mmpvcam_built():
            if silent or getattr(win, "_vcam_build_tried", False):
                return False
            win._vcam_build_tried = True
            if QMessageBox.question(win, T("vcam_inst_title"), T("vcam_build_ask")) != QMessageBox.StandardButton.Yes:
                return False

            def job(prog):
                return P._mmpvcam_build(prog)
            self._vcam_bg(job, after=lambda: self.vmic_start(silent=True))
            return False
        v = P.VirtualMicSender(ff, self.audio_source, self.audio_pos, P.mmpvmic_clsid(self.num), self.vmic_name_get(), self.name.text())
        v.cfg = P.vmic_cfg_clean(getattr(self, "vmic_cfg", None))
        v.start()
        self.vmic = v
        self._sync_checks()
        QTimer.singleShot(1500, self._vmic_poll)
        win.mark_dirty()
        return True

    def vmic_stop(self):
        v, self.vmic = self.vmic, None
        if v is not None:
            v.stop()
            self.win.mark_dirty()

    def _vmic_poll(self):
        v = self.vmic
        if v is None:
            return
        T = self.win.T
        if v.state == "error":
            self.vmic = None
            self._sync_checks()
            P.diag_log(f"virtual microphone {self.name.text()}: {v.error}")
            self.win.status(T("vmic_err").format(name=self.name.text(), err=v.error))
            return
        v.cfg = P.vmic_cfg_clean(getattr(self, "vmic_cfg", None))
        if v.state == "live" and not getattr(v, "_told", False):
            v._told = True
            self.win.status(T("vmic_on").format(name=self.name.text(), dev=v.want))
        QTimer.singleShot(1000, self._vmic_poll)

    def vmic_rename(self):
        T = self.win.T
        new, ok = QInputDialog.getText(self.win, T("vmic_rename_title"), T("vmic_rename_q"), text=self.vmic_name_get())
        if not ok:
            return
        new = re.sub(r'["|\r\n]', " ", new).strip()[:60]
        if not new or new == self.vmic_name_get():
            return
        if any(o is not self and o.vmic_name_get() == new for o in self.win.outs):
            self.win.status(T("vcam_name_taken").format(name=new))
            return
        self.vmic_name = new
        self.win._decorate(self.row_btns["vmic"], "🎤 " + new, "smalltext")
        self.win.mark_dirty()
        if self.vmic is not None:
            self.vmic_stop()
            QTimer.singleShot(800, self.vmic_start)

    # ---- LTC timecode: the list's time (Σ) on one channel of an audio device
    def list_time(self):
        """(position s within this output's list, total s): the items before the one playing + where that one is."""
        items = [it for it in self.win.items if not it.get("is_group") and it.get("output") == self.num]
        total = sum(item_len(it) for it in items)
        cur = self.eng.cur
        if cur is None or cur not in items:
            return None, total
        before = 0.0
        for it in items:
            if it is cur:
                break
            before += item_len(it)
        return before + max(0.0, float(self.eng._pos[0] or 0.0) - float(cur.get("in") or 0.0)), total

    def tc_clock_update(self):
        pos, _tot = self.list_time()
        try:
            paused = bool(self.eng.m.pause)
            sp = float(self.eng.m.speed or 1.0)
        except Exception:
            paused, sp = True, 1.0
        playing = pos is not None and not paused
        cfg = self.tc_cfg or {}
        run = playing or (pos is not None and not cfg.get("only_play", True))
        self._tc_clock = (pos, time.monotonic(), playing, sp, run)
        if cfg.get("auto"):
            self._tc_auto(pos is not None and not paused)
        self.tc_label()

    def _tc_auto(self, playing):
        g = self._tc
        if g is None and playing:
            if time.time() < getattr(self, "_tc_auto_retry", 0.0):
                return
            err = self.tc_start()
            if err:
                self._tc_auto_retry = time.time() + 10
            else:
                self._tc_auto_on = True
        elif g is not None and getattr(self, "_tc_auto_on", False) and self.eng.cur is None:
            self._tc_auto_on = False
            self.tc_stop()

    def _tc_clock_fn(self):
        def fn():
            c = self._tc_clock
            if not c or c[0] is None or not c[4]:
                return None, False
            pos, t0, playing, sp, _run = c
            return pos + ((time.monotonic() - t0) * sp if playing else 0.0), True
        return fn

    def tc_start(self):
        self.tc_stop()
        cfg = self.tc_cfg or {}
        T = self.win.T
        if P.sd_mod is None or np is None:
            return T("tc_need")
        got = P.pa_find(cfg.get("dev") or "")
        if got is None:
            return T("tc_no_dev")
        idx, nch, sr = got
        ch = int(cfg.get("ch", 1)) - 1
        if ch >= nch:
            return T("tc_bad_ch").format(n=nch)
        kind = cfg.get("fps") if cfg.get("fps") in P.LTC_RATES else "25"
        self.tc_clock_update()
        try:
            self._tc = P.LtcGen(idx, max(ch + 1, min(nch, 2)) if ch < 2 else ch + 1, ch, sr, kind, float(cfg.get("level", -12)),
                                P.ltc_parse(cfg.get("start", "00:00:00:00"), kind), self._tc_clock_fn()).start()
        except Exception as exc:
            self._tc = None
            P.diag_log(f"{self.name.text()}: timecode failed ({exc})")
            return str(exc)[:200]
        P.diag_log(f"{self.name.text()}: LTC {kind} on {cfg.get('dev')} channel {ch + 1}")
        self.win.io_tick_start()
        self.tc_label()
        return ""

    def tc_stop(self):
        self._tc_auto_on = False
        g, self._tc = self._tc, None
        if g is not None:
            g.stop()
        self.tc_label()

    def tc_toggle(self, on=None):
        on = (self._tc is None) if on is None else on
        if on:
            cfg = self.tc_cfg or {}
            if not cfg.get("dev"):
                self._sync_checks()
                TimecodeDialog.open_for(self)
                return
            err = self.tc_start()
            self.tc_cfg = dict(cfg, on=not err)
            if err:
                self.win.status(self.win.T("tc_err").format(err=err))
        else:
            self.tc_cfg = dict(self.tc_cfg or {}, on=False)
            self.tc_stop()
        self._sync_checks()
        self.win.mark_dirty()

    def tc_label(self):
        g = self._tc
        txt = P._ico_split(self.win.T("btn_tc"))[1]
        if g is not None and g.last:
            txt += "  " + ":".join(f"{v:02d}" for v in g.last)
        b = self.row_btns["tc"]
        if b.text() != txt:
            b.setText(txt)
        # Σ: the list's time belongs to the timecode (shown only with it on, as the classic interface)
        if g is None:
            self.tot.setText("")
        else:
            lp, lt = self.list_time()
            self.tot.setText(f"Σ {fmt_t(lp)} / {fmt_t(lt)}" if lp is not None else f"Σ —:— / {fmt_t(lt)}")
        if (g is not None) != self.chks[3].isChecked():
            self._sync_checks()

    # ---- ST 2110 («Bits: 10 bits»)
    def st_cfg_get(self):
        if not isinstance(getattr(self, "st_cfg", None), dict):
            self.st_cfg = P.st2110_clean(None, self.num)
        return self.st_cfg

    def st_needs_format(self):
        return not (self.out_canvas() and self.out_fps_set())

    def st_sdp_path(self):
        d = os.path.join(P.app_data_dir(), "st2110")
        return os.path.join(d, re.sub(r"[^\w\- ]+", "_", self.name.text()).strip().replace(" ", "_") + ".sdp")

    def on_depth(self, i):
        T = self.win.T
        cb = self.combos["depth_label"]
        if i <= 0:
            self.st_stop(silent=False)
            return
        if self._st is not None:
            return
        if self.st_needs_format():
            cb.setCurrentIndex(0)
            QMessageBox.critical(self.win, T("depth_label"), T("st_need_format"))
            return
        cb.setCurrentIndex(0)
        St2110Dialog(self, starting=True).exec()

    def st_start(self, silent=False):
        T = self.win.T
        if self._st is not None:
            return
        ff = find_ffmpeg()
        if not ff or np is None:
            if not silent:
                QMessageBox.critical(self.win, T("depth_label"), T("rec_no_ffmpeg"))
            return
        if self.st_needs_format():
            if not silent:
                QMessageBox.critical(self.win, T("depth_label"), T("st_need_format"))
            return
        (w, h), fps = self.out_canvas(), float(self.out_fps_set())
        cfg = self.st_cfg_get()
        sdp = self.st_sdp_path()
        os.makedirs(os.path.dirname(sdp), exist_ok=True)
        self.tap.use("st2110", True)
        snd = TapSt2110Sender(self.name.text(), self.tap, ff, cfg, (w, h), fps, sdp)
        snd.audio.update(self.rec_audio_spec())
        snd.start()
        self._st = snd
        cb = self.combos["depth_label"]
        cb.blockSignals(True)
        cb.setCurrentIndex(1)
        cb.blockSignals(False)
        P.diag_log(f"st2110 {self.name.text()} (qt): start {w}x{h} {fps:g} fps -> {cfg['ip']}:{cfg['port']}")
        self.win.status(T("st_on").format(name=self.name.text(), ip=cfg["ip"], port=cfg["port"]))
        self.win.io_tick_start()
        self.win.mark_dirty()

    def st_stop(self, silent=True):
        snd, self._st = self._st, None
        if snd is not None:
            threading.Thread(target=snd.finish, daemon=True).start()
            self.tap.use("st2110", False)
            P.diag_log(f"st2110 {self.name.text()}: stop")
            if not silent:
                self.win.status(self.win.T("st_off").format(name=self.name.text()))
        cb = self.combos["depth_label"]
        if cb.currentIndex() != 0:
            cb.blockSignals(True)
            cb.setCurrentIndex(0)
            cb.blockSignals(False)

    # ---- DMX / Art-Net
    def dmx_frame(self):
        """For the Art-Net thread: the output's picture now (RGB, top-down, at most ~960 x 540) or None."""
        if self.eng.cur is None and self.eng.testpat is None:
            return None
        s = self.tap._slot
        if s is None:
            return None
        if s[0] is getattr(self, "_dmx_src", None):
            return self._dmx_ret
        f = s[0]
        k = max(1, -(-f.shape[1] // 960), -(-f.shape[0] // 540))
        self._dmx_src, self._dmx_ret = f, np.ascontiguousarray(f[::k, ::k, 2::-1])
        return self._dmx_ret

    def dmx_apply(self):
        cfg = P.dmx_clean(self.dmx)
        self.dmx = cfg
        mp = self._dmx
        if cfg["on"] and np is not None:
            if mp is None or mp.stop_ev.is_set():
                self.tap.use("dmx", True)
                self._dmx = P.ArtNetMapper(cfg, self.dmx_frame, name=f"dmx-{self.num}").start()
                P.diag_log(f"{self.name.text()}: DMX / Art-Net on -> {cfg['dest']}:{cfg['port']} ({len(cfg['fixtures'])} fixtures)")
            else:
                mp.cfg = cfg
        elif mp is not None:
            mp.cfg = cfg
            mp.stop()
            self._dmx = None
            self.tap.use("dmx", False)
        self.win._decorate(self.dmx_btn, "DMX" + (" •" if cfg["on"] else ""), "icon")
        self.win.mark_dirty()

    def dmx_stop(self):
        mp, self._dmx = self._dmx, None
        if mp is not None:
            mp.stop()
            self.tap.use("dmx", False)

    def close_io2(self):
        self.rtmp_stop()
        self.vmic_stop()
        self.tc_stop()
        self.dmx_stop()
        snd, self._st = self._st, None
        if snd is not None:
            try:
                snd.finish()
            except Exception:
                pass


def item_len(it):
    """Seconds an item plays (its IN-OUT part); 0 for groups, live inputs and items of unknown length."""
    if it.get("is_group") or is_live_item(it) or it.get("is_capture") or it.get("is_ndi") or it.get("is_rtmp"):
        return 0.0
    d = float(it.get("dur") or 0.0)
    end = float(it.get("out") or 0.0) or d
    return max(0.0, end - float(it.get("in") or 0.0))


class RtmpDialog(QDialog):
    """«Live Stream» settings (the classic window): one tab per destination - 3 × RTMP, SRT, MPEG2-TS, Stream to LAN - with its
    name, «Stream on», «in Start All», the destination, codec, resolution, fps, bitrates, GOP, preset, profile, CBR, zero latency,
    the sound source; the state of each stream (connecting / on air with time, bitrate, speed, frames)."""
    _open = {}

    @classmethod
    def open_for(cls, card, tab=None):
        d = cls._open.get(id(card))
        if d is None:
            d = cls._open[id(card)] = cls(card)
            d.show()
        else:
            d.raise_()
            d.activateWindow()
        if tab is not None:
            d.nb.setCurrentIndex(tab)

    def __init__(self, card):
        super().__init__(card.win)
        self.card, win = card, card.win
        T = win.T
        self.setWindowTitle(T("rt_title").format(name=card.name.text()))
        v = QVBoxLayout(self)
        v.setContentsMargins(8, 8, 8, 8)
        self.nb = QTabWidget()
        v.addWidget(self.nb)
        self.none_lbl, self.aout_lbl = T("rt_silence"), T("rt_aout")
        self.devs = [self.none_lbl, self.aout_lbl] + P.rtmp_audio_devices(find_ffmpeg())
        self.codec_names = {c: (T("ls_codec_auto") if c == "auto" else n) for c, n in P.STREAM_CODECS.items()}
        self.tabs = []
        for k in range(P.RTMP_TABS):
            self._build(k)
        self.nb.setCurrentIndex(next((k for k in range(P.RTMP_TABS) if card.rtmp_live(k)), 0))
        self.tm = QTimer(self)
        self.tm.timeout.connect(self._refresh)
        self.tm.start(500)
        self._refresh()

    def _build(self, k):
        T, card = self.card.win.T, self.card
        kind = P.STREAM_KINDS[k]
        cfg = card.rtmp_cfgs[k]
        body = QWidget()
        self.nb.addTab(body, cfg.get("name") or P.STREAM_TAB_NAMES[k])
        g = QGridLayout(body)
        g.setContentsMargins(12, 12, 12, 12)
        g.setVerticalSpacing(4)
        g.setColumnStretch(1, 1)
        g.setColumnStretch(3, 1)
        row = [0]

        def nxt():
            row[0] += 1
            return row[0] - 1
        w = {}

        def lab(r, col, key):
            g.addWidget(QLabel(T(key)), r, col)

        def combo(r, col, key, name, values, cur, editable=True, span=1):
            lab(r, col, key)
            c = QComboBox()
            c.setEditable(editable)
            c.addItems([str(x) for x in values])
            c.setCurrentText(str(cur))
            g.addWidget(c, r, col + 1, 1, span)
            w[name] = c
            return c

        def entry(key, name, cur, pw=False, span=3):
            r = nxt()
            lab(r, 0, key)
            e = QLineEdit(str(cur))
            if pw:
                e.setEchoMode(QLineEdit.Password)
            g.addWidget(e, r, 1, 1, span)
            w[name] = e
            return e, r
        top = QHBoxLayout()
        on = QCheckBox(T("rt_on"))
        on.setChecked(card.rtmp_live(k))
        top.addWidget(on)
        top.addStretch(1)
        ia = QCheckBox(T("ls_in_all"))
        ia.setChecked(cfg.get("in_all", True))
        top.addWidget(ia)
        g.addLayout(top, nxt(), 0, 1, 4)
        status = QLabel("")
        status.setProperty("kind", "hint")
        status.setWordWrap(True)
        g.addWidget(status, nxt(), 0, 1, 4)
        ne, _r = entry("rt_tab_name", "name", cfg.get("name") or P.STREAM_TAB_NAMES[k], span=2)
        ne.textChanged.connect(lambda s, i=k: self.nb.setTabText(i, s.strip()[:40] or P.STREAM_TAB_NAMES[i]))

        def sep():
            f = QFrame()
            f.setFrameShape(QFrame.Shape.HLine)
            g.addWidget(f, nxt(), 0, 1, 4)
        sep()
        lan = None
        if kind == "rtmp":
            sv = combo(nxt(), 0, "rt_server", "server", list(P.RTMP_SERVERS), cfg["server"], editable=False)
            ue, _r = entry("rt_url", "url", cfg["url"])
            ke, r = entry("rt_key", "key", cfg["key"], pw=True, span=2)
            sk = QCheckBox(T("rt_show_key"))
            sk.toggled.connect(lambda s_, e_=ke: e_.setEchoMode(QLineEdit.Normal if s_ else QLineEdit.Password))
            g.addWidget(sk, r, 3)
            sv.currentTextChanged.connect(lambda s_, u_=ue: P.RTMP_SERVERS.get(s_) and u_.setText(P.RTMP_SERVERS[s_]))
        elif kind == "srt":
            entry("ls_srt_url", "srt_url", cfg["srt_url"])
            r = nxt()
            combo(r, 0, "ls_srt_mode", "srt_mode", ["caller", "listener"], cfg.get("srt_mode", "caller"), editable=False)
            combo(r, 2, "ls_latency", "latency", ["80", "120", "200", "500", "1000", "2000"], cfg["latency"])
            entry("ls_pass", "passphrase", cfg["passphrase"], pw=True, span=2)
            entry("ls_streamid", "streamid", cfg["streamid"], span=2)
        elif kind == "ts":
            entry("ls_ts_url", "ts_url", cfg["ts_url"])
            hl = QLabel(T("ls_ts_hint"))
            hl.setWordWrap(True)
            hl.setProperty("kind", "hint")
            g.addWidget(hl, nxt(), 0, 1, 4)
        else:
            combo(nxt(), 0, "ls_lan_port", "lan_port", ["8090", "8080", "8000", "9000"], cfg["lan_port"])
            lan = QLabel("")
            lan.setStyleSheet(f"color:{P.THEMES[card.win.theme]['ACCENT']};")
            lan.setCursor(Qt.PointingHandCursor)
            lan.setWordWrap(True)
            lan.mousePressEvent = lambda _e, kk=k: __import__("webbrowser").open(
                P.LanHlsServer.urls(int(card.rtmp_cfgs[kk].get("lan_port", 8090)))[0])
            g.addWidget(lan, nxt(), 0, 1, 4)
            hl = QLabel(T("ls_lan_hint"))
            hl.setWordWrap(True)
            hl.setProperty("kind", "hint")
            g.addWidget(hl, nxt(), 0, 1, 4)
        sep()
        r = nxt()
        if kind == "ts":
            lab(r, 0, "ls_codec")
            g.addWidget(QLabel(T("ls_ts_codec")), r, 1, 1, 3)
        else:
            combo(r, 0, "ls_codec", "codec", list(self.codec_names.values()),
                  self.codec_names.get(cfg.get("codec", "auto"), self.codec_names["auto"]), editable=False, span=3)
        r = nxt()
        combo(r, 0, "rt_res", "res", P.RTMP_RESOLUTIONS, cfg["res"])
        combo(r, 2, "rt_fps", "fps", ["24", "25", "30", "50", "60"], f"{float(cfg['fps']):g}")
        r = nxt()
        combo(r, 0, "rt_vbr", "vbr", ["1500", "2500", "4500", "6000", "8000", "12000"], cfg["vbr"])
        flags = {}
        if kind != "ts":
            combo(r, 2, "rt_gop", "gop", ["1", "2", "4"], f"{float(cfg['gop']):g}")
            r = nxt()
            combo(r, 0, "rt_preset", "preset", P.RTMP_X264, cfg["preset"], editable=False)
            combo(r, 2, "rt_profile", "profile", P.RTMP_PROFILES, cfg["profile"], editable=False)
            fl = QHBoxLayout()
            fl.setSpacing(16)
            for key, lb in (("cbr", "rt_cbr"), ("zerolat", "rt_zerolat")):
                c = QCheckBox(T(lb))
                c.setChecked(bool(cfg[key]))
                fl.addWidget(c)
                flags[key] = c
            fl.addStretch(1)
            g.addLayout(fl, nxt(), 0, 1, 4)
        sep()
        adev = self.none_lbl if not cfg["adev"] else self.aout_lbl if cfg["adev"] == P.RTMP_AUDIO_OUT else cfg["adev"]
        combo(nxt(), 0, "rt_adev", "adev", self.devs, adev, editable=False, span=3)
        r = nxt()
        combo(r, 0, "rt_abr", "abr", ["96", "128", "160", "192", "256", "320"], cfg["abr"])
        combo(r, 2, "rt_asr", "asr", ["44100", "48000"], cfg["asr"])
        hl = QLabel(T("rt_hint"))
        hl.setWordWrap(True)
        hl.setFixedWidth(560)
        hl.setMinimumHeight(hl.heightForWidth(560) + 6)
        hl.setProperty("kind", "hint")
        g.addWidget(hl, nxt(), 0, 1, 4)
        g.setRowStretch(row[0], 1)

        def collect():
            def num(x, d):
                try:
                    return float(str(x).replace(",", "."))
                except ValueError:
                    return d
            gt = lambda n, d="": (w[n].currentText() if isinstance(w[n], QComboBox) else w[n].text()) if n in w else d
            res = gt("res").strip()
            ad = gt("adev")
            c = P.rtmp_clean({"server": gt("server", cfg["server"]), "url": gt("url", cfg["url"]), "key": gt("key", cfg["key"]),
                              "res": "Output" if res.lower().startswith("output") else res,
                              "fps": num(gt("fps"), 30), "vbr": int(num(gt("vbr"), 4500)), "gop": num(gt("gop", "2"), 2),
                              "preset": gt("preset", cfg["preset"]), "profile": gt("profile", cfg["profile"]),
                              "cbr": flags["cbr"].isChecked() if "cbr" in flags else cfg["cbr"],
                              "zerolat": flags["zerolat"].isChecked() if "zerolat" in flags else cfg["zerolat"],
                              "abr": int(num(gt("abr"), 160)), "asr": int(num(gt("asr"), 44100)),
                              "adev": "" if ad == self.none_lbl else P.RTMP_AUDIO_OUT if ad == self.aout_lbl else ad,
                              "codec": next((c_ for c_, n_ in self.codec_names.items() if n_ == gt("codec")), cfg.get("codec", "auto")),
                              "kind": kind, "in_all": ia.isChecked(), "srt_url": gt("srt_url", cfg["srt_url"]),
                              "srt_mode": gt("srt_mode", cfg.get("srt_mode", "caller")), "latency": int(num(gt("latency", cfg["latency"]), 200)),
                              "passphrase": gt("passphrase", cfg["passphrase"]), "streamid": gt("streamid", cfg["streamid"]),
                              "ts_url": gt("ts_url", cfg["ts_url"]), "lan_port": int(num(gt("lan_port", cfg["lan_port"]), 8090))})
            c["name"] = gt("name").strip()[:40] or P.STREAM_TAB_NAMES[k]
            card.rtmp_cfgs[k] = c
            return c

        def toggle(v_):
            collect()
            if v_:
                if not card.rtmp_start(k):
                    on.blockSignals(True)
                    on.setChecked(False)
                    on.blockSignals(False)
            else:
                card.rtmp_stop(k)
            card.win.mark_dirty()
        on.toggled.connect(toggle)
        self.tabs.append({"collect": collect, "on": on, "status": status, "k": k, "lan": lan})

    def _refresh(self):
        T, card = self.card.win.T, self.card
        for t in self.tabs:
            k = t["k"]
            st = card.rtmps[k]
            live = card.rtmp_live(k)
            if t["on"].isChecked() != live:
                t["on"].blockSignals(True)
                t["on"].setChecked(live)
                t["on"].blockSignals(False)
            if st is None:
                t["status"].setText(T("rt_idle"))
            elif st.state == "starting":
                t["status"].setText(T("rt_connecting"))
            elif st.state == "live":
                up = int(time.monotonic() - st.stats["t0"])
                t["status"].setText(T("rt_live").format(t=P.fmt_duration(up), br=st.stats["bitrate"] or "-", sp=st.stats["speed"] or "-",
                                                         fr=st.stats["frames"]))
            if t["lan"] is not None:
                port = int(card.rtmp_cfgs[k].get("lan_port", 8090))
                t["lan"].setText(("● " if live else "") + "   ".join(P.LanHlsServer.urls(port)))

    def closeEvent(self, e):
        for t in self.tabs:
            t["collect"]()
        self.card.win.mark_dirty()
        RtmpDialog._open.pop(id(self.card), None)
        super().closeEvent(e)


class TimecodeDialog(QDialog):
    """«Timecode (LTC)» (the classic window): device and channel, fps, level, start timecode, only while playing, auto play, the
    LTC now and Σ, Start / Stop / Close. (The classic interface picks the device / channel in Audio Options › Hardware: here,
    until that window is in Qt, they are chosen in this window.)"""
    _open = {}

    @classmethod
    def open_for(cls, card):
        d = cls._open.get(id(card))
        if d is not None:
            d.raise_()
            d.activateWindow()
            return
        d = cls._open[id(card)] = cls(card)
        d.show()

    def __init__(self, card):
        super().__init__(card.win)
        self.card, win = card, card.win
        T = win.T
        cfg = dict(card.tc_cfg or {})
        self.setWindowTitle(f"{card.name.text()} — Timecode (LTC)")
        g = QGridLayout(self)
        g.setContentsMargins(12, 12, 12, 12)

        def hint(text, row):
            hl = QLabel(text)
            hl.setWordWrap(True)
            hl.setFixedWidth(470)
            hl.setMinimumHeight(hl.heightForWidth(470) + 6)
            hl.setProperty("kind", "hint")
            g.addWidget(hl, row, 0, 1, 3)
        hint(T("tc_hint"), 0)
        self.names, self.labels = self._devs()
        labels = self.labels
        g.addWidget(QLabel(T("tc_route")), 1, 0)
        self.route = QLabel("")
        self.route.setWordWrap(True)
        self.route.setFixedWidth(260)
        g.addWidget(self.route, 1, 1)
        b = QPushButton(T("tc_route_btn"))
        b.clicked.connect(lambda: AudioDialog.open_for(win, card))
        g.addWidget(b, 1, 2)
        hl = QLabel(T("tc_route_hint"))
        hl.setProperty("kind", "hint")
        g.addWidget(hl, 2, 0, 1, 3)
        g.addWidget(QLabel(T("tc_fps")), 3, 0)
        self.fps = QComboBox()
        self.fps.addItems(list(P.LTC_RATES))
        self.fps.setCurrentText(cfg.get("fps", "25") if cfg.get("fps") in P.LTC_RATES else "25")
        g.addWidget(self.fps, 3, 1)
        g.addWidget(QLabel(T("tc_level")), 4, 0)
        self.lvl = QSpinBox()
        self.lvl.setRange(-30, 0)
        self.lvl.setValue(int(cfg.get("level", -12)))
        g.addWidget(self.lvl, 4, 1)
        g.addWidget(QLabel(T("tc_start")), 5, 0)
        self.start = QLineEdit(cfg.get("start", "00:00:00:00"))
        self.start.setFixedWidth(110)
        g.addWidget(self.start, 5, 1)
        self.only = QCheckBox(T("tc_only_play"))
        self.only.setChecked(cfg.get("only_play", True))
        g.addWidget(self.only, 6, 0, 1, 2)
        self.auto = QCheckBox(T("tc_auto"))
        self.auto.setChecked(bool(cfg.get("auto")))
        self.auto.setToolTip(T("tc_auto_tip"))
        self.auto.toggled.connect(lambda v_: (setattr(card, "tc_cfg", dict(card.tc_cfg or {}, auto=bool(v_))), card.win.io_tick_start()))
        g.addWidget(self.auto, 6, 2)
        self.info = QLabel("")
        self.info.setProperty("kind", "time")
        g.addWidget(self.info, 7, 0, 1, 3)
        self.msg = QLabel("")
        self.msg.setProperty("kind", "hint")
        self.msg.setWordWrap(True)
        g.addWidget(self.msg, 8, 0, 1, 3)
        bar = QHBoxLayout()
        bar.addWidget(win.kbtn("tc_go", self._start, "accent"))
        bar.addWidget(win.kbtn("tc_stop_b", self._stop))
        bar.addStretch(1)
        bar.addWidget(win.kbtn("btn_close", self.close))
        g.addLayout(bar, 9, 0, 1, 3)
        if not labels:
            self.msg.setText(T("tc_need") if P.sd_mod is None else T("tc_no_dev"))
        g.setSizeConstraint(QLayout.SetFixedSize)
        self.tm = QTimer(self)
        self.tm.timeout.connect(self._tick)
        self.tm.start(100)

    def _devs(self):
        T = self.card.win.T
        try:
            devs = P.pa_devices()
        except Exception:
            devs = []
        taken = [(str((o.audio or {}).get("dev") or ""), o.name.text()) for o in self.card.win.outs if getattr(o, "audio", None)]

        def in_use(api, nm):
            key = P.pa_dev_name(api, nm)
            return next((on for d, on in taken if d and d == key), None)
        names = [P.pa_dev_name(api, nm) for api, nm, _c, _sr in devs]
        labels = [f"{nm}  ({api}, {c} ch)" + (f"  — {T('tc_in_use').format(o=in_use(api, nm))}" if in_use(api, nm) else "")
                  for api, nm, c, _sr in devs]
        return names, labels

    def _read(self):
        cur = dict(self.card.tc_cfg or {})                   # device and channel: set in Audio Options › Hardware
        return {"dev": cur.get("dev", ""), "ch": cur.get("ch", 1),
                "fps": self.fps.currentText() if self.fps.currentText() in P.LTC_RATES else "25", "level": self.lvl.value(),
                "only_play": self.only.isChecked(), "auto": self.auto.isChecked(), "start": self.start.text().strip() or "00:00:00:00"}

    def _start(self):
        c = self.card
        c.tc_cfg = dict(self._read(), on=True)
        err = c.tc_start()
        if err:
            c.tc_cfg["on"] = False
        self.msg.setText(err or self.card.win.T("tc_running"))
        c._sync_checks()
        c.win.mark_dirty()

    def _stop(self):
        c = self.card
        c.tc_cfg = dict(self._read(), on=False)
        c.tc_stop()
        self.msg.setText(self.card.win.T("tc_stopped"))
        c._sync_checks()
        c.win.mark_dirty()

    def _tick(self):
        g = self.card._tc
        pos, tot = self.card.list_time()
        tctxt = ":".join(f"{v:02d}" for v in g.last) if (g is not None and g.last) else "--:--:--:--"
        self.info.setText(f"LTC {tctxt}     Σ {P.fmt_duration(pos or 0.0)} / {P.fmt_duration(tot)}")
        tc_ = self.card.tc_cfg or {}
        dl = next((lab for n_, lab in zip(self.names, self.labels) if n_ == tc_.get("dev")), "") if tc_.get("dev") else ""
        rt = f"{dl.split('  —')[0]} · {self.card.win.T('tc_ch')} {tc_.get('ch', 1)}" if dl else self.card.win.T("tc_no_dev")
        if self.route.text() != rt:
            self.route.setText(rt)

    def closeEvent(self, e):
        c = self.card
        c.tc_cfg = dict(self._read(), on=c._tc is not None)
        c.win.mark_dirty()
        TimecodeDialog._open.pop(id(c), None)
        super().closeEvent(e)


class St2110Dialog(QDialog):
    """ST 2110 options of an output (the classic window): destination, ports, sound, TTL, network card, the bandwidth."""

    def __init__(self, card, starting=False):
        super().__init__(card.win)
        self.card, self.starting = card, starting
        T = card.win.T
        cfg = dict(card.st_cfg_get())
        self.setWindowTitle(T("st_dlg_title").format(name=card.name.text()))
        g = QGridLayout(self)
        g.setContentsMargins(14, 14, 14, 14)
        hl = QLabel(T("st_dlg_intro"))
        hl.setWordWrap(True)
        hl.setFixedWidth(440)
        hl.setMinimumHeight(hl.heightForWidth(440) + 6)
        hl.setProperty("kind", "hint")
        g.addWidget(hl, 0, 0, 1, 3)
        self.vs = {}
        rows = (("ip", "st_dlg_ip", 140), ("port", "st_dlg_port", 80), ("aport", "st_dlg_aport", 80), ("ttl", "st_dlg_ttl", 60),
                ("iface", "st_dlg_iface", 140))
        for k, (key, lab, wd) in enumerate(rows, start=1):
            g.addWidget(QLabel(T(lab)), k, 0)
            e = QLineEdit(str(cfg[key]))
            e.setFixedWidth(wd)
            g.addWidget(e, k, 1)
            self.vs[key] = e
        self.aud = QCheckBox(T("st_dlg_audio"))
        self.aud.setChecked(bool(cfg["audio"]))
        g.addWidget(self.aud, len(rows) + 1, 0, 1, 2)
        self.info = QLabel()
        self.info.setWordWrap(True)
        self.info.setFixedWidth(440)
        self.info.setProperty("kind", "hint")
        g.addWidget(self.info, len(rows) + 2, 0, 1, 3)
        self.aud.toggled.connect(self._upd)
        self._upd()
        bar = QHBoxLayout()
        bar.addStretch(1)
        b = QPushButton(T("st_dlg_start") if starting else "OK")
        b.clicked.connect(self._ok)
        bar.addWidget(b)
        b = QPushButton(T("yt_btn_cancel"))
        b.clicked.connect(self.reject)
        bar.addWidget(b)
        g.addLayout(bar, len(rows) + 3, 0, 1, 3)
        g.setSizeConstraint(QLayout.SetFixedSize)

    def _upd(self, *_a):
        T, c = self.card.win.T, self.card
        sz, fps = c.out_canvas(), c.out_fps_set()
        if sz and fps:
            mb = P.st2110_mbps(sz, fps, self.aud.isChecked())
            self.info.setText(T("st_dlg_rate").format(w=sz[0], h=sz[1], fps=f"{fps:g}", mb=f"{mb:,.0f}".replace(",", " "),
                                                      warn=T("st_dlg_gbe") if mb > 950 else "", sdp=c.st_sdp_path()))
            self.info.setMinimumHeight(self.info.heightForWidth(440) + 6)

    def _ok(self):
        c = self.card
        c.st_cfg = P.st2110_clean({k: e.text() for k, e in self.vs.items()} | {"audio": self.aud.isChecked()}, c.num)
        self.accept()
        if self.starting or c._st is not None:
            c.st_stop()
            c.st_start()
        c.win.mark_dirty()


class DmxScreen(QWidget):
    """The DMX window's simulated screen: the output's own picture, the fixtures over it with the colours sent to each cell
    (drag = move, corner of the selected one = resize, click = select)."""

    def __init__(self, dlg):
        super().__init__(dlg)
        self.dlg = dlg
        self.drag = None
        self.setMinimumSize(560, 320)
        self.setCursor(Qt.CrossCursor)
        self.img = None

    def geo(self):
        c = self.dlg.card
        sz = c.out_size()
        ar = sz[0] / max(1, sz[1])
        cw, ch = self.width(), self.height()
        sw = min(cw - 20, (ch - 20) * ar)
        sh = sw / ar
        return (cw - sw) / 2, (ch - sh) / 2, sw, sh

    def paintEvent(self, e):
        d = self.dlg
        cfg, th = d.cfg, P.THEMES[d.card.win.theme]
        p = QPainter(self)
        p.fillRect(self.rect(), QColor("black"))
        x0, y0, sw, sh = self.geo()
        p.setPen(QPen(QColor(th["MUTED"]), 2))
        p.drawRect(QRectF(x0 - 2, y0 - 2, sw + 4, sh + 4))
        s = d.card.tap._slot
        if s is not None and d.card.eng.cur is not None:
            f = s[0]
            if self.img is None or self.img[0] is not f:
                self.img = (f, QImage(f.data, f.shape[1], f.shape[0], f.strides[0], QImage.Format_RGB32))
            p.setRenderHint(QPainter.SmoothPixmapTransform)
            p.drawImage(QRectF(x0, y0, sw, sh), self.img[1])
        mp = d.card._dmx
        colors = mp.colors if mp is not None else {}
        f8 = QFont(P.UI_FONT)
        f8.setPointSize(8)
        f8.setBold(True)
        p.setFont(f8)
        for k, fx in enumerate(cfg["fixtures"]):
            fx0, fy0 = x0 + fx["x"] * sw, y0 + fx["y"] * sh
            fx1, fy1 = fx0 + fx["w"] * sw, fy0 + fx["h"] * sh
            cells = colors.get(k)
            if cells is not None and fx["cols"] * fx["rows"] <= 600:
                cw_, ch_ = (fx1 - fx0) / fx["cols"], (fy1 - fy0) / fx["rows"]
                for j in range(fx["rows"]):
                    for i in range(fx["cols"]):
                        r_, g_, b_ = (int(max(0, min(255, v))) for v in cells[j * fx["cols"] + i])
                        rc = QRectF(fx0 + i * cw_, fy0 + j * ch_, cw_, ch_)
                        p.fillRect(rc, QColor(r_, g_, b_))
                        if fx["cols"] * fx["rows"] > 1:
                            p.setPen(QPen(QColor("#333333"), 1))
                            p.drawRect(rc)
            sel = k == d.sel
            col = QColor(th["ACCENT"] if sel else ("#ffffff" if fx.get("on", True) else "#777777"))
            p.setPen(QPen(col, 2 if sel else 1))
            p.setBrush(Qt.NoBrush)
            p.drawRect(QRectF(fx0, fy0, fx1 - fx0, fy1 - fy0))
            p.drawText(QPointF(fx0 + 3, fy0 + 12), f"{fx['name']}  {fx['univ']}.{fx['addr']}")
            if sel:
                p.fillRect(QRectF(fx1 - 7, fy1 - 7, 8, 8), col)
        p.end()

    def hit(self, x, y):
        d = self.dlg
        x0, y0, sw, sh = self.geo()
        for k in range(len(d.cfg["fixtures"]) - 1, -1, -1):
            f = d.cfg["fixtures"][k]
            fx0, fy0 = x0 + f["x"] * sw, y0 + f["y"] * sh
            fx1, fy1 = fx0 + f["w"] * sw, fy0 + f["h"] * sh
            if fx1 - 10 <= x <= fx1 + 3 and fy1 - 10 <= y <= fy1 + 3 and k == d.sel:
                return k, "size"
            if fx0 <= x <= fx1 and fy0 <= y <= fy1:
                return k, "move"
        return None, None

    def mousePressEvent(self, e):
        d = self.dlg
        x, y = e.position().x(), e.position().y()
        k, what = self.hit(x, y)
        d.select(k)
        self.drag = (what, x, y, dict(d.cfg["fixtures"][k])) if k is not None else None

    def mouseMoveEvent(self, e):
        d = self.dlg
        if not self.drag or d.sel is None:
            return
        what, sx, sy, f0 = self.drag
        _x0, _y0, sw, sh = self.geo()
        dx, dy = (e.position().x() - sx) / sw, (e.position().y() - sy) / sh
        f = d.cfg["fixtures"][d.sel]
        if what == "move":
            f["x"], f["y"] = round(f0["x"] + dx, 4), round(f0["y"] + dy, 4)
        else:
            f["w"], f["h"] = round(max(0.005, f0["w"] + dx), 4), round(max(0.005, f0["h"] + dy), 4)
        self.update()

    def mouseReleaseEvent(self, e):
        if self.drag is not None:
            self.drag = None
            self.dlg.push()


class DmxDialog(QDialog):
    """«DMX / Art-Net» (the classic window): fixtures over a simulated screen with the output's picture; the colours under them go
    out as Art-Net - network card, destination (broadcast), port, fps, master, ArtSync, 512-channel packets, what happens without a
    picture; the fixtures (universe, address, mode incl. moving heads, cells, gain, gamma, colour / cell order, active)."""
    _open = {}

    @classmethod
    def open_for(cls, card):
        d = cls._open.get(id(card))
        if d is not None:
            d.raise_()
            d.activateWindow()
            return
        d = cls._open[id(card)] = cls(card)
        d.show()

    def __init__(self, card):
        super().__init__(card.win)
        from PySide6.QtWidgets import QGroupBox
        self.card, win = card, card.win
        T = win.T
        self.cfg = P.dmx_clean(card.dmx)
        card.dmx = self.cfg
        self.sel, self.lock = None, False
        self.setWindowTitle(f"{card.name.text()} — DMX / Art-Net")
        self.resize(1180, 760)
        self.setMinimumSize(980, 640)
        h = QHBoxLayout(self)
        left = QVBoxLayout()
        h.addLayout(left, 1)
        hl = QLabel(T("dmx_hint"))
        hl.setWordWrap(True)
        hl.setProperty("kind", "hint")
        left.addWidget(hl)
        self.scr = DmxScreen(self)
        left.addWidget(self.scr, 1)
        right = QVBoxLayout()
        rw = QWidget()
        rw.setFixedWidth(450)
        rw.setLayout(right)
        h.addWidget(rw)
        cfg = self.cfg
        gen = QGroupBox("Art-Net")
        g = QGridLayout(gen)
        right.addWidget(gen)
        self.v_on = QCheckBox(T("dmx_on"))
        self.v_on.setChecked(cfg["on"])
        self.v_on.toggled.connect(lambda v_: (cfg.__setitem__("on", bool(v_)), self.push()))
        g.addWidget(self.v_on, 0, 0, 1, 3)
        self.ifs = P.local_ipv4()
        g.addWidget(QLabel(T("dmx_iface")), 1, 0)
        self.v_if = QComboBox()
        self.v_if.addItems([T("dmx_if_all")] + [lab for _ip, lab, _m in self.ifs])
        self.v_if.setCurrentIndex(next((i + 1 for i, (ip, _l, _m) in enumerate(self.ifs) if ip == cfg["iface"]), 0))
        self.v_if.currentIndexChanged.connect(self.gen_changed)
        g.addWidget(self.v_if, 1, 1, 1, 2)
        g.addWidget(QLabel(T("dmx_dest")), 2, 0)
        self.v_dest = QLineEdit(cfg["dest"])
        self.v_dest.editingFinished.connect(self.gen_changed)
        g.addWidget(self.v_dest, 2, 1)
        b = QPushButton(T("sync_broadcast"))
        b.clicked.connect(self._bcast)
        g.addWidget(b, 2, 2)
        g.addWidget(QLabel(T("dmx_port")), 3, 0)
        self.v_port = QSpinBox()
        self.v_port.setRange(1, 65535)
        self.v_port.setValue(int(cfg["port"]))
        self.v_port.valueChanged.connect(self.gen_changed)
        g.addWidget(self.v_port, 3, 1)
        g.addWidget(QLabel("FPS"), 4, 0)
        self.v_fps = QSpinBox()
        self.v_fps.setRange(1, 60)
        self.v_fps.setValue(int(cfg["fps"]))
        self.v_fps.valueChanged.connect(self.gen_changed)
        g.addWidget(self.v_fps, 4, 1)
        g.addWidget(QLabel(T("dmx_master")), 5, 0)
        self.v_m = QSlider(Qt.Orientation.Horizontal)
        self.v_m.setRange(0, 100)
        self.v_m.setValue(int(cfg["master"]))
        self.v_ms = QSpinBox()
        self.v_ms.setRange(0, 100)
        self.v_ms.setValue(int(cfg["master"]))
        self.v_m.valueChanged.connect(self.v_ms.setValue)
        self.v_ms.valueChanged.connect(self.v_m.setValue)
        self.v_ms.valueChanged.connect(self.gen_changed)
        g.addWidget(self.v_m, 5, 1)
        g.addWidget(self.v_ms, 5, 2)
        self.v_sync = QCheckBox("ArtSync")
        self.v_sync.setChecked(cfg["sync"])
        self.v_sync.toggled.connect(self.gen_changed)
        g.addWidget(self.v_sync, 6, 0)
        self.v_full = QCheckBox(T("dmx_full"))
        self.v_full.setChecked(cfg["full"])
        self.v_full.toggled.connect(self.gen_changed)
        g.addWidget(self.v_full, 6, 1, 1, 2)
        g.addWidget(QLabel(T("dmx_stop")), 7, 0)
        self.v_stop = QComboBox()
        self.v_stop.addItems([T("dmx_stop_black"), T("dmx_stop_hold")])
        self.v_stop.setCurrentIndex(1 if cfg["stop"] == "hold" else 0)
        self.v_stop.currentIndexChanged.connect(self.gen_changed)
        g.addWidget(self.v_stop, 7, 1, 1, 2)
        fxf = QGroupBox(T("dmx_fixtures"))
        fv = QVBoxLayout(fxf)
        right.addWidget(fxf, 1)
        self.tv = QTableWidget(0, 5)
        self.tv.setHorizontalHeaderLabels([T("dmx_name"), T("dmx_univ"), T("dmx_addr"), T("dmx_mode"), T("dmx_cells")])
        self.tv.verticalHeader().setVisible(False)
        self.tv.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.tv.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.tv.setSelectionMode(QAbstractItemView.SingleSelection)
        self.tv.setFixedHeight(140)
        from PySide6.QtWidgets import QHeaderView
        hh = self.tv.horizontalHeader()
        hh.setSectionResizeMode(0, QHeaderView.Stretch)
        for i_ in range(1, 5):
            hh.setSectionResizeMode(i_, QHeaderView.ResizeToContents)
        self.tv.itemSelectionChanged.connect(lambda: self.select(self.tv.currentRow() if self.tv.selectedItems() else None, False))
        fv.addWidget(self.tv)
        fb = QHBoxLayout()
        for key, fn in (("dmx_add", self.add_fx), ("dmx_dup", self.dup_fx), ("dmx_del", self.del_fx)):
            b = QPushButton(P._ico_split(T(key))[1].lstrip("＋ ") if key != "dmx_add" else T(key))
            b.clicked.connect(fn)
            fb.addWidget(b)
        fb.addStretch(1)
        fv.addLayout(fb)
        pg = QGridLayout()
        fv.addLayout(pg)
        self.pv = {}
        rows_ = [("name", "dmx_name"), ("univ", "dmx_univ"), ("addr", "dmx_addr"), ("cols", "dmx_cols"), ("rows", "dmx_rows"),
                 ("gain", "dmx_gain"), ("gamma", "Gamma")]
        for r_, (key, lab) in enumerate(rows_):
            rr, cc = (0, 0) if key == "name" else ((r_ + 1) // 2, ((r_ + 1) % 2) * 2)
            pg.addWidget(QLabel(T(lab) if lab.startswith("dmx_") else lab), rr, cc)
            e = QLineEdit()
            e.editingFinished.connect(self.prop_changed)
            pg.addWidget(e, rr, cc + 1, 1, 3 if key == "name" else 1)
            self.pv[key] = e
        r0 = (len(rows_) + 1) // 2 + 1
        self.mode_names = {m: T("dmx_m_" + m) for m in P.DMX_MODES}
        self.pix_names = {p_: T("dmx_p_" + p_) for p_ in P.DMX_PIX_ORDERS}
        self.cbm, self.cbo, self.cbp = QComboBox(), QComboBox(), QComboBox()
        self.cbm.addItems(list(self.mode_names.values()))
        self.cbo.addItems(list(P.DMX_ORDERS))
        self.cbp.addItems(list(self.pix_names.values()))
        for k, (lab, cb) in enumerate((("dmx_mode", self.cbm), ("dmx_order", self.cbo), ("dmx_pix", self.cbp))):
            pg.addWidget(QLabel(T(lab)), r0 + k, 0)
            pg.addWidget(cb, r0 + k, 1, 1, 3)
            cb.activated.connect(lambda _i: self.prop_changed())
        self.pv_on = QCheckBox(T("dmx_fx_on"))
        self.pv_on.toggled.connect(lambda _v: self.prop_changed())
        pg.addWidget(self.pv_on, r0 + 3, 1, 1, 3)
        self.info = QLabel("")
        self.info.setProperty("kind", "hint")
        self.info.setWordWrap(True)
        pg.addWidget(self.info, r0 + 4, 0, 1, 4)
        self.rbf = QGroupBox(T("dmx_rb_title"))
        rg = QGridLayout(self.rbf)
        self.rbv = {}
        for i_, (k_, _d) in enumerate(P.DMX_RB_KEYS):
            rg.addWidget(QLabel(T("dmx_rb_" + k_)), i_, 0)
            sl = QSlider(Qt.Orientation.Horizontal)
            sl.setRange(0, 1000)
            lb = QLabel("")
            lb.setFixedWidth(46)
            sl.valueChanged.connect(lambda v_, l_=lb: l_.setText(f"{v_ / 10:.0f} %"))
            sl.valueChanged.connect(lambda _v: self.rb_changed())
            rg.addWidget(sl, i_, 1)
            rg.addWidget(lb, i_, 2)
            self.rbv[k_] = sl
        rg.addWidget(QLabel(T("dmx_rb_color")), len(P.DMX_RB_KEYS), 0)
        self.rb_cnames = {"cmy": T("dmx_rb_cmy"), "white": T("dmx_rb_white")}
        self.rbc = QComboBox()
        self.rbc.addItems(list(self.rb_cnames.values()))
        self.rbc.activated.connect(lambda _i: self.rb_changed())
        rg.addWidget(self.rbc, len(P.DMX_RB_KEYS), 1, 1, 2)
        pg.addWidget(self.rbf, r0 + 5, 0, 1, 4)
        self.rbf.hide()
        self.status = QLabel("")
        self.status.setProperty("kind", "hint")
        self.status.setWordWrap(True)
        right.addWidget(self.status)
        card.tap.use("dmxview", True)
        self.fill_list()
        self.tm = QTimer(self)
        self.tm.timeout.connect(self._tick)
        self.tm.start(33)

    def push(self):
        self.card.dmx = P.dmx_clean(self.cfg)
        self.cfg.update(self.card.dmx)
        self.card.dmx_apply()

    def _bcast(self):
        i = self.v_if.currentIndex() - 1
        ip = self.ifs[i] if 0 <= i < len(self.ifs) else None
        self.v_dest.setText(P.dmx_broadcast(ip[0], ip[2]) if ip else "255.255.255.255")
        self.gen_changed()

    def gen_changed(self, *_a):
        if self.lock:
            return
        cfg = self.cfg
        i = self.v_if.currentIndex() - 1
        cfg["iface"] = self.ifs[i][0] if 0 <= i < len(self.ifs) else "0.0.0.0"
        d = self.v_dest.text().strip()
        if re.fullmatch(r"\d{1,3}(\.\d{1,3}){3}", d):
            cfg["dest"] = d
        cfg["port"], cfg["fps"], cfg["master"] = self.v_port.value(), self.v_fps.value(), self.v_ms.value()
        cfg["sync"], cfg["full"] = self.v_sync.isChecked(), self.v_full.isChecked()
        cfg["stop"] = "hold" if self.v_stop.currentIndex() == 1 else "black"
        self.push()

    def end_of(self, k):
        f = self.cfg["fixtures"][k]
        cells = P.dmx_layout(self.cfg["fixtures"])[k]
        if not cells:
            return f["univ"], f["addr"]
        u, c = cells[-1]
        return u, c + P.DMX_MODES[f["mode"]]

    def fill_list(self):
        self.lock = True
        fx = self.cfg["fixtures"]
        self.tv.setRowCount(len(fx))
        for k, f in enumerate(fx):
            for c, val in enumerate((("" if f.get("on", True) else "⏸ ") + f["name"], f["univ"], f["addr"], f["mode"].upper(),
                                     f"{f['cols']}×{f['rows']}")):
                it = QTableWidgetItem(str(val))
                if c:
                    it.setTextAlignment(Qt.AlignCenter)
                self.tv.setItem(k, c, it)
        if self.sel is not None and self.sel < len(fx):
            self.tv.selectRow(self.sel)
        else:
            self.tv.clearSelection()
        self.lock = False
        self.show_props()

    def select(self, k, sync_table=True):
        if self.lock:
            return
        self.sel = k
        if sync_table:
            self.lock = True
            if k is None:
                self.tv.clearSelection()
            else:
                self.tv.selectRow(k)
            self.lock = False
        self.show_props()
        self.scr.update()

    def show_props(self):
        T = self.card.win.T
        k = self.sel
        self.lock = True
        if k is None or k >= len(self.cfg["fixtures"]):
            for e in self.pv.values():
                e.setText("")
            self.info.setText(T("dmx_none_sel"))
            self.rbf.hide()
        else:
            f = self.cfg["fixtures"][k]
            for key in ("name", "univ", "addr", "cols", "rows", "gain"):
                self.pv[key].setText(str(f[key]))
            self.pv["gamma"].setText(f"{f['gamma']:g}")
            self.cbm.setCurrentText(self.mode_names[f["mode"]])
            self.cbo.setCurrentText(f["order"])
            self.cbp.setCurrentText(self.pix_names[f["pix"]])
            self.pv_on.setChecked(f.get("on", True))
            eu, ec = self.end_of(k)
            self.info.setText(T("dmx_uses").format(n=P.dmx_fixture_channels(f), u=f["univ"], a=f["addr"], eu=eu, ec=ec))
            if f["mode"] in P.DMX_ROBOTS:
                rb = P.dmx_rb_clean(f.get("rb"))
                for kk, _d in P.DMX_RB_KEYS:
                    self.rbv[kk].setValue(int(round(rb[kk] * 10)))
                self.rbc.setCurrentText(self.rb_cnames[rb["color"]])
                self.rbf.show()
            else:
                self.rbf.hide()
        self.lock = False

    def prop_changed(self):
        k = self.sel
        if self.lock or k is None or k >= len(self.cfg["fixtures"]):
            return
        f = dict(self.cfg["fixtures"][k])
        f["name"] = self.pv["name"].text() or f["name"]
        for key in ("univ", "addr", "cols", "rows", "gain"):
            try:
                f[key] = int(float(self.pv[key].text()))
            except ValueError:
                pass
        try:
            f["gamma"] = float(self.pv["gamma"].text().replace(",", "."))
        except ValueError:
            pass
        f["mode"] = next((m for m, n in self.mode_names.items() if n == self.cbm.currentText()), f["mode"])
        f["order"] = self.cbo.currentText() if self.cbo.currentText() in P.DMX_ORDERS else f["order"]
        f["pix"] = next((p_ for p_, n in self.pix_names.items() if n == self.cbp.currentText()), f["pix"])
        f["on"] = self.pv_on.isChecked()
        self.cfg["fixtures"][k] = P.dmx_fixture_clean(f, k + 1)
        self.push()
        self.fill_list()
        self.scr.update()

    def rb_changed(self):
        k = self.sel
        if self.lock or k is None or k >= len(self.cfg["fixtures"]):
            return
        f = self.cfg["fixtures"][k]
        rb = dict(f.get("rb") or {})
        for kk, _d in P.DMX_RB_KEYS:
            rb[kk] = round(self.rbv[kk].value() / 10.0, 1)
        rb["color"] = next((c for c, n in self.rb_cnames.items() if n == self.rbc.currentText()), rb.get("color", "cmy"))
        f["rb"] = P.dmx_rb_clean(rb)
        self.push()

    def next_addr(self):
        if not self.cfg["fixtures"]:
            return 0, 1
        eu, ec = self.end_of(len(self.cfg["fixtures"]) - 1)
        return (eu, ec + 1) if ec < 512 else (eu + 1, 1)

    def add_fx(self):
        u, a = self.next_addr()
        k = len(self.cfg["fixtures"]) + 1
        f = P.dmx_fixture_default(k, addr=a, univ=u)
        f["x"], f["y"] = 0.02 + 0.16 * ((k - 1) % 6), 0.02 + 0.2 * (((k - 1) // 6) % 5)
        f["w"], f["h"] = 0.14, 0.17
        self.cfg["fixtures"].append(f)
        self.sel = len(self.cfg["fixtures"]) - 1
        self.push()
        self.fill_list()
        self.scr.update()

    def dup_fx(self):
        k = self.sel
        if k is None or k >= len(self.cfg["fixtures"]):
            return
        f = dict(self.cfg["fixtures"][k])
        u, a = self.next_addr()
        f.update(name=f["name"] + " +", univ=u, addr=a, x=min(0.95, f["x"] + 0.03), y=min(0.95, f["y"] + 0.03))
        self.cfg["fixtures"].append(P.dmx_fixture_clean(f, len(self.cfg["fixtures"]) + 1))
        self.sel = len(self.cfg["fixtures"]) - 1
        self.push()
        self.fill_list()
        self.scr.update()

    def del_fx(self):
        k = self.sel
        if k is None or k >= len(self.cfg["fixtures"]):
            return
        del self.cfg["fixtures"][k]
        self.sel = None if not self.cfg["fixtures"] else min(k, len(self.cfg["fixtures"]) - 1)
        self.push()
        self.fill_list()
        self.scr.update()

    def keyPressEvent(self, e):
        if e.key() == Qt.Key_Delete and not isinstance(QApplication.focusWidget(), (QLineEdit, QComboBox, QSpinBox)):
            self.del_fx()
            return
        super().keyPressEvent(e)

    def _tick(self):
        T, cfg, mp = self.card.win.T, self.cfg, self.card._dmx
        if self.scr.drag is None:
            self.scr.update()
        if not cfg["on"]:
            self.status.setText(T("dmx_st_off"))
        elif mp is None:
            self.status.setText(T("dmx_st_nonp") if np is None else "…")
        elif mp.err:
            self.status.setText(T("dmx_st_err").format(err=mp.err))
        else:
            self.status.setText(T("dmx_st_on").format(u=mp.status or "0", d=cfg["dest"], p=cfg["port"], n=mp.sent))

    def closeEvent(self, e):
        self.tm.stop()
        self.card.tap.use("dmxview", False)
        DmxDialog._open.pop(id(self.card), None)
        super().closeEvent(e)


class VuSlider(QSlider):
    """The output's volume (0-100) drawn as the classic interface's meter: the level of each channel inside the track (green /
    yellow / red at -12 / -3 dBFS, grey while muted) and the volume handle over it."""

    def __init__(self, card):
        super().__init__(Qt.Horizontal)
        self.card = card
        self.lv = [0.0, 0.0]
        self.muted = False
        self.setRange(0, 100)
        self.setFixedHeight(18)
        self.setCursor(Qt.PointingHandCursor)

    def paintEvent(self, e):
        th = P.THEMES[self.card.win.theme]
        p = QPainter(self)
        w = max(10, self.width())
        x0, tw = 4, w - 8
        p.fillRect(QRectF(x0 - 1, 2, tw + 2, 12), QColor(th["PICKER_BG"]))
        zones = ((0.0, 0.8, "#7a7f88"), (0.8, 0.95, "#9aa0a8"), (0.95, 1.0, "#babfc6")) if self.muted else \
            ((0.0, 0.8, th["GREEN"]), (0.8, 0.95, "#f5c518"), (0.95, 1.0, th["RED"]))
        for k, y0 in ((0, 3), (1, 9)):
            x = self.lv[k] * tw
            for lo, hi, col in zones:
                a, b = lo * tw, min(x, hi * tw)
                if b > a:
                    p.fillRect(QRectF(x0 + a, y0, b - a, 4), QColor(col))
        hx = x0 + tw * max(0, min(100, self.value())) / 100.0
        hc = QColor("#8a8f98" if self.muted else th["ACCENT"])
        p.fillRect(QRectF(x0 - 1, 7, hx - x0 + 1, 2), hc)
        p.setPen(QPen(QColor(th["FG"]), 1))
        p.setBrush(hc)
        p.drawRect(QRectF(hx - 3, 0.5, 6, 16))
        p.end()

    def _set_from(self, x):
        tw = max(1, self.width() - 8)
        self.setValue(int(round(max(0.0, min(1.0, (x - 4) / tw)) * 100)))

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            self._set_from(e.position().x())

    def mouseMoveEvent(self, e):
        if e.buttons() & Qt.LeftButton:
            self._set_from(e.position().x())


class OutputAudio:
    """An output's sound (mixed into OutputCard), as the classic interface: the device and its channel routing (mpv's own
    outputs, or PortAudio: ASIO / WASAPI / MME / DirectSound / WDM-KS), sample rate and bits, the item's volume / EQ / AGC + the
    general EQ / AGC as ffmpeg filters, VST3 plug-ins (through the PortAudio engine) and the VU meter."""

    # ---- what applies now
    def fx_for(self):
        it = self.eng.cur or {}
        if it.get("is_group"):
            it = {}
        win = self.win
        lv = P.agc_level(it.get("agc")) or P.agc_level(getattr(win, "agc_master", False))
        return P.fx_chain(it.get("gain_db", 0.0), it.get("eq"), getattr(win, "eq_master", None), lv)

    def vst_chain(self):
        it = self.eng.cur
        it_ch = P.vst_clean(it.get("vst")) if it is not None and not it.get("is_group") else []
        return [e for e in it_ch + P.vst_clean(getattr(self, "vst", None)) if not e["bypass"]]

    def pa_dev(self):
        dev = self.ar["dev"]
        if dev.startswith("pa|"):
            return dev
        if not self.vst_chain() or P.sd_mod is None or not P.VST_OK["on"]:
            return None
        cached = getattr(self, "_pa_vst_dev", None)
        if cached and cached[0] == dev:
            return cached[1]
        desc = ""
        try:
            for d in self.eng.m.audio_device_list or []:
                if d.get("name") == dev:
                    desc = d.get("description") or ""
        except Exception:
            pass
        pd = P.pa_equiv(dev, desc)
        self._pa_vst_dev = (dev, pd)
        if pd:
            P.diag_log(f"{self.name.text()}: VST plug-ins on -> PortAudio engine on «{pd}» (same speaker as {dev or 'auto'})")
        return pd

    def ar_label(self):
        return P.ar_summary(self.ar, self.win.T("ar_default_dev"))

    # ---- applying
    def audio_apply(self):
        """The output's routing (device, channels, matrix, rate, bits) + its effects to its player (or to PortAudio)."""
        self.audio_lbl.setText(self.ar_label())
        m = self.eng.m
        ar = self.ar
        if self.pa_dev():
            self.pa_start()
            return
        self.pa_stop()
        self._pa_vst_dev = None
        try:
            self.audio_dev = ar["dev"] or "auto"
            for e in [self.eng] + [pp["eng"] for pp in self.eng.pips.values()]:
                e.m.audio_device = self.audio_dev
            nd = ar["n_dst"]
            if P.ar_is_default(ar) or (nd == 2 and not ar["map"]):
                m.audio_channels = "auto"
            else:
                m.audio_channels = P.ar_dst_layout(nd) if nd in P.AR_SRC_LAYOUTS else f"unknown{nd}"
            fx = self.fx_for()
            spec = P.ar_af_spec(ar, False, fx)
            m.command("af", "set", (spec + "," if spec else "") + P.VU_AF)
            self._af_key = (id(m), fx, json.dumps(ar, sort_keys=True))
            m.audio_samplerate = int(ar.get("sr") or 0)
            m.audio_format = {16: "s16", 24: "s24", 32: "s32"}.get(int(ar.get("bits") or 0), "no")
            m.volume_gain = 0.0
        except Exception as exc:
            P.diag_log(f"audio routing {self.name.text()} (qt): could not apply ({exc})")

    def fx_sync(self, force=False):
        """The filters follow the item playing (its volume / EQ / AGC), the general EQ / AGC and the routing."""
        if self.pa_dev():
            return
        m = self.eng.m
        fx = self.fx_for()
        key = (id(m), fx, json.dumps(self.ar, sort_keys=True))
        if not force and getattr(self, "_af_key", None) == key:
            return
        self._af_key = key
        try:
            spec = P.ar_af_spec(self.ar, False, fx)
            m.command("af", "set", (spec + "," if spec else "") + P.VU_AF)
        except Exception as exc:
            P.diag_log(f"{self.name.text()}: audio effects not applied ({exc})")

    # ---- PortAudio engine
    def pa_stop(self):
        r, self._pa = getattr(self, "_pa", None), None
        self._pa_key = None
        if r is not None:
            r.close()

    def pa_start(self):
        T = self.win.T
        ar = self.ar
        pdev = self.pa_dev() or ar["dev"]
        info = P.pa_find(pdev)
        ff = find_ffmpeg()
        if info is None or not ff or P.sd_mod is None:
            P.diag_log(f"audio routing {self.name.text()}: PortAudio device '{pdev}' not available -> mpv plays normally")
            self.pa_stop()
            self.win.status(T("ar_pa_missing"))
            return
        idx, maxch, sr = info
        if ar["n_dst"] > maxch:
            ar["n_dst"] = maxch
            ar["map"] = [p for p in ar["map"] if p[0] < maxch]
        key = (pdev, ar["n_src"], ar["n_dst"], tuple(map(tuple, ar["map"])), ar.get("sr", 0), ar.get("bits", 0))
        if getattr(self, "_pa", None) is None or self._pa_key != key:
            self.pa_stop()
            try:
                ar_use = dict(ar, agc=False)
                if not ar_use["map"]:
                    ar_use["map"] = [[k, k] for k in range(min(ar["n_src"], ar["n_dst"]))]
                self._pa = P.PaRouter(ff, idx, sr, ar_use, self.name.text())
                self._pa_key = key
                P.diag_log(f"audio routing {self.name.text()} (qt): PortAudio '{ar['dev']}' {ar['n_src']}->{ar['n_dst']} ch @ {self._pa.sr} Hz")
            except Exception as exc:
                self._pa = None
                P.diag_log(f"audio routing {self.name.text()}: PortAudio stream failed ({exc}) -> mpv plays normally")
                self.win.status(T("ar_pa_failed").format(err=str(exc)[:80]))
                return
        self._pa_fb = None
        if getattr(self, "_pa_tm", None) is None:
            self._pa_tm = QTimer(self)
            self._pa_tm.timeout.connect(self._pa_tick)
        self._pa_tm.start(250)

    def _pa_tick(self):
        r = getattr(self, "_pa", None)
        if r is None or not self.pa_dev():
            self._pa_tm.stop()
            if r is not None:
                self.audio_apply()                    # (VST plug-ins gone: back to mpv's own sound)
            return
        m = self.eng.m
        try:
            src = self.audio_source()
            if src is None:
                if self._pa_fb is not True:
                    self._pa_fb = True                # nothing the engine can decode: mpv plays this one itself
                    m.command("af", "set", (lambda s_: (s_ + "," if s_ else "") + P.VU_AF)(P.ar_af_spec(P.ar_default(), False, self.fx_for())))
                r.update(None, 0.0, False, 0.0)
            else:
                if self._pa_fb is not False:
                    self._pa_fb = False
                    m.command("af", "set", "lavfi=graph=%8%volume=0")     # mpv keeps the clock and the picture, the sound goes to the device
                muted = self.mute.isChecked() or bool((self.eng.cur or {}).get("mute"))
                gain = 0.0 if muted else (self.vol.value() / 100.0) ** 3 * max(0.0, min(1.0, self.eng.opacity))
                fx = self.fx_for()
                if r.fx != fx:
                    with r.lock:
                        r.fx = fx
                        r.cur_src = None
                pos, paused = self.audio_pos()
                r.update(src, float(pos or 0.0) - self.adelay.value() / 1000.0, paused, gain, False)
        except Exception as exc:
            P.diag_log(f"audio routing {self.name.text()}: tick failed ({exc})")

    def vst_tick(self):
        want = bool(self.pa_dev())
        have = getattr(self, "_pa", None) is not None
        if want != have and not self.ar["dev"].startswith("pa|") and time.monotonic() - getattr(self, "_vst_apply_t", 0.0) > 5.0:
            self._vst_apply_t = time.monotonic()
            self.audio_apply()
        r = getattr(self, "_pa", None)
        if r is None:
            return
        chain = self.vst_chain()
        sig = P.vst_sig(chain)
        if r.chain_sig == sig or getattr(r, "_vst_building", None) == sig:
            return
        r._vst_building = sig

        def build(r=r, chain=chain, sig=sig, name=self.name.text()):
            try:
                board = P.VstLoader.board(chain, "pa" + str(id(r))) if chain else None
            except Exception as exc:
                board = None
                P.diag_log(f"{name}: VST chain failed ({exc})")
            if getattr(r, "_vst_building", None) == sig:
                r.chain, r.chain_sig = board, sig
        threading.Thread(target=build, daemon=True, name="vst-load").start()

    # ---- VU meter: jumps up at once, falls back ~20 dB/s (like a desk meter)
    def vu_level(self):
        r = getattr(self, "_pa", None)
        if r is not None and self.pa_dev():
            v = getattr(r, "vu", None)
            if not v or time.monotonic() - v[2] > 0.3:
                return 0.0, 0.0
            return v[0], v[1]
        m = self.eng.m
        try:
            if self.eng.cur is None or m.pause:
                return 0.0, 0.0
            md = m._get_property("af-metadata/vu") or {}
        except Exception:
            return 0.0, 0.0
        if not isinstance(md, dict):
            return 0.0, 0.0
        try:
            self._agc_post = (float(md.get("lavfi.astats.Overall.RMS_level")), time.monotonic())
        except (TypeError, ValueError):
            pass
        res = []
        for ch in ("1", "2"):
            try:
                db = float(md.get(f"lavfi.astats.{ch}.Peak_level", md.get("lavfi.astats.1.Peak_level")))
                res.append(10 ** (db / 20.0) if db > -120 else 0.0)
            except (TypeError, ValueError):
                res.append(0.0)
        try:
            g = max(0.0, float(m.volume or 0.0) / 100.0) ** 3
        except Exception:
            g = 1.0
        return res[0] * g, res[1] * g

    def vu_tick(self):
        lv = self.vu_level()
        now = time.monotonic()
        dt = min(0.5, now - getattr(self, "_vu_t", now))
        self._vu_t = now
        v = self.vol
        changed = False
        for k in (0, 1):
            pos = 0.0 if lv[k] <= 0.001 else max(0.0, min(1.0, (20 * math.log10(lv[k]) + 60.0) / 60.0))
            new = pos if pos >= v.lv[k] else max(pos, v.lv[k] - dt * 20.0 / 60.0)
            if abs(new - v.lv[k]) > 0.002:
                v.lv[k] = new
                changed = True
        muted = self.mute.isChecked() or bool((self.eng.cur or {}).get("mute"))
        if muted != v.muted:
            v.muted, changed = muted, True
        if changed:
            v.update()

    def agc_influence(self):
        """(gain dB the AGC applies now, influence %) of the output, or None (no AGC on what it plays)."""
        if "acompressor=" not in self.fx_for() or self.pa_dev():
            return None
        try:
            md = self.eng.m._get_property("af-metadata/agcin") or {}
            pre = float(md.get("lavfi.astats.Overall.RMS_level"))
        except Exception:
            return None
        post, t = getattr(self, "_agc_post", (None, 0.0))
        try:
            paused = bool(self.eng.m.pause)
        except Exception:
            paused = True
        if post is None or time.monotonic() - t > 1.0 or paused:
            return 0.0, 0.0
        g = 0.0 if (pre < -70 or post < -90) else max(-30.0, min(30.0, post - pre))
        sm = getattr(self, "_agc_sm", 0.0) * 0.6 + g * 0.4
        self._agc_sm = sm
        return sm, min(100.0, abs(sm) / 24.0 * 100.0)


# ---------------------------------------------------------------------------------------------------------------- outputs
class OutputCard(QFrame, OutputIO, OutputIO2, OutputAudio):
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
        self.arrow.setToolTip(T("tip_collapse"))
        sel.addWidget(self.arrow)
        sel.addSpacing(4)
        self.swatch = QPushButton()
        self.swatch.setFixedSize(20, 22)
        self.swatch.setStyleSheet(f"background:{color};")
        self.swatch.setCursor(Qt.PointingHandCursor)
        self.swatch.setToolTip(T("out_color_tip"))
        self.swatch.clicked.connect(lambda: win.out_color_menu(self))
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
        self.xf_btn = win.ibtn("transform", "icon", lambda: TransformDialog.open_for(self), P._ico_split(T("xf_title"))[1])
        tl.addWidget(self.xf_btn)
        self.dmx_btn = win.ibtn("palette", "icon", lambda: DmxDialog.open_for(self), "DMX")
        self.dmx_btn.setToolTip(T("dmx_tip"))
        tl.addWidget(self.dmx_btn)
        self.tp_btn = win.kbtn("btn_testpat", self.toggle_testpat, "icon")
        self.tp_btn.setToolTip(T("tp_tip"))
        tl.addWidget(self.tp_btn)
        tl.addStretch(1)
        lay.addWidget(self.tools)
        # volume (a compact slider, centred) + its box + Mute
        vr = QHBoxLayout()
        vr.addStretch(1)
        vl = win.lbl("out_vol_lbl", "hint")
        vr.addWidget(vl)
        vr.addSpacing(6)
        self.ar, self.vst, self._pa = P.ar_default(), [], None
        self.vol = VuSlider(self)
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
            if key == "depth_label":
                cb.activated.connect(lambda i: self.on_depth(i))
                cb.setContextMenuPolicy(Qt.CustomContextMenu)
                cb.customContextMenuRequested.connect(lambda _p: St2110Dialog(self).exec())
            elif ed:
                cb.currentTextChanged.connect(self._fmt_changed)
            fl.addWidget(cb)
            fl.addSpacing(3)
            self.combos[key] = cb
        fl.addWidget(win.lbl("adelay_label", "hint"))
        self.adelay = QSpinBox()
        self.adelay.setToolTip(T("adelay_tip"))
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
        self.xtype.setToolTip(T("xfade_label"))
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
        self.row_btns = {}
        self.ndi_sender = self.rec = self.vcam = None
        self.ndi_cfg, self.ndi_quality, self.vcam_name = P.ndi_cfg_clean(None), "1", None
        self.tap = OutputTap(self)
        QTimer.singleShot(0, lambda: self.src is None and self.audio_apply())     # (the meter's measurement + the routing)
        self.rtmp_cfgs, self.rtmps = P.rtmp_tabs_clean(None), [None] * P.RTMP_TABS
        self.vmic = self.vmic_name = None
        self.vmic_cfg, self.tc_cfg, self._tc, self._tc_clock = P.vmic_cfg_clean(None), {}, None, None
        self.st_cfg, self._st = None, None
        self.dmx, self._dmx = P.dmx_clean(None), None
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
            rk = ("ndi", "vcam", "vmic", "tc", "stats", "mouse", "rtmp", "rec")[len(self.row_btns)]
            self.row_btns[rk] = b
            b.clicked.connect({"ndi": lambda: self.ndi_dialog(), "rec": lambda: self.rec_toggle(),
                               "vcam": lambda: self.vcam_toggle(), "stats": lambda: self.chks[4].toggle(),
                               "mouse": lambda: self.chks[5].toggle(), "vmic": lambda: self.vmic_toggle(),
                               "tc": lambda: self.tc_toggle(), "rtmp": lambda: self.rtmp_menu()}.get(rk, win.todo))
            h.addWidget(b)
            if edit:
                h.addWidget(win.ibtn("edit", "icon", {"vcam": lambda: self.vcam_rename(), "vmic": lambda: self.vmic_rename(),
                                                      "tc": lambda: TimecodeDialog.open_for(self)}.get(rk, win.todo)))
            h.addStretch(1)
            cl.addLayout(h)
            tips = {"ndi": ("ndi_q_tip", "ndi_opts_tip", None), "vmic": ("vmic_tip", None, "vmic_rename_tip"),
                    "vcam": (None, None, "vcam_rename_tip"), "tc": ("tc_tip", None, "tc_edit_tip"), "stats": ("stats_tip", None, None),
                    "mouse": ("show_mouse_tip", None, None), "rec": ("rec_chk_tip", None, None)}.get(rk)
            if tips:                                    # (the classic interface's hover texts)
                if tips[0] and kind == "chk":
                    self.chks[-1].setToolTip(T(tips[0]))
                if tips[1]:
                    b.setToolTip(T(tips[1]))
                if tips[2] and edit:
                    h.itemAt(h.count() - 2).widget().setToolTip(T(tips[2]))
            if rk == "ndi":                             # right click on the NDI box: its quality (1 · 1/2 · 1/4)
                c_ = self.chks[-1]
                c_.setContextMenuPolicy(Qt.CustomContextMenu)
                c_.customContextMenuRequested.connect(lambda pos, c_=c_: self._ndi_q_menu(c_.mapToGlobal(pos)))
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
        self.tot = QLabel("")                         # (Σ: the list's time, shown while the LTC timecode is on)
        self.tot.setToolTip(T("tip_list_total"))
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
            b.setToolTip(T("tip_" + key))
            br.addWidget(b)
            self.btns[key] = b
        br.addSpacing(5)
        for txt, d, tip in (("⇤◆", -1, "mk_prev_tip"), ("◆⇥", 1, "mk_next_tip")):     # the item's markers
            b = win.ibtn(None, "small", lambda d=d: win.out_marker_jump(self, d), txt)
            b.setToolTip(T(tip))
            br.addWidget(b)
        br.addSpacing(8)
        b_big = win.ibtn("fullscreen", "small", self._big_monitor)      # (the classic «Bigger window» of the output's picture)
        b_big.setToolTip(T("tip_big_mon"))
        br.addWidget(b_big)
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
            elif k == 0:
                c.toggled.connect(lambda v: self.ndi_toggle(v))
            elif k == 1:
                c.toggled.connect(lambda v: self.vcam_toggle(v))
            elif k == 2:
                c.toggled.connect(lambda v: self.vmic_toggle(v))
            elif k == 3:
                c.toggled.connect(lambda v: self.tc_toggle(v))
            elif k == 6:
                c.toggled.connect(lambda v: (self.rec_toggle() if (v and self.rec is None) or (not v and self.rec is not None) else None,
                                             self._sync_checks()))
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
        self.audio_lbl.mousePressEvent = lambda _e: AudioDialog.open_for(self.win, self)
        self.audio_lbl.setCursor(Qt.PointingHandCursor)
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
        self.ndi_cfg = P.ndi_cfg_clean(spec.get("ndi_cfg"))
        if spec.get("ndi_quality") in ("1", "1/2", "1/4"):
            self.ndi_quality = spec["ndi_quality"]
        if isinstance(spec.get("vcam_name"), str) and spec["vcam_name"].strip():
            self.vcam_name = spec["vcam_name"].strip()[:60]
            self.win._decorate(self.row_btns["vcam"], "◙ " + self.vcam_name, "smalltext")
        self.st_cfg = P.st2110_clean(spec.get("st2110"), self.num)
        if spec.get("rtmp") is not None:
            old = self.rtmp_cfgs
            self.rtmp_cfgs = P.rtmp_tabs_clean(spec.get("rtmp"))
            for k, c in enumerate(self.rtmp_cfgs):           # (the stream keys are not in shows: the ones typed stay)
                if not c.get("key") and k < len(old) and old[k].get("key"):
                    c["key"] = old[k]["key"]
        self.vmic_cfg = P.vmic_cfg_clean(spec.get("vmic_cfg"))
        mn = spec.get("vmic_name")
        if isinstance(mn, str) and mn.strip():
            self.vmic_name = re.sub(r'["|\r\n]', " ", mn).strip()[:60]
            self.win._decorate(self.row_btns["vmic"], "🎤 " + self.vmic_name, "smalltext")
        if isinstance(spec.get("timecode"), dict):
            tcc = spec["timecode"]
            self.tc_cfg = {k: tcc[k] for k in ("dev", "ch", "fps", "level", "start", "only_play", "on", "auto") if k in tcc}
            if self.tc_cfg.get("on") and self.src is None:
                QTimer.singleShot(700, lambda: self.tc_start())
            elif self.tc_cfg.get("auto"):
                QTimer.singleShot(700, self.win.io_tick_start)
        if isinstance(spec.get("dmx"), dict):
            self.dmx = P.dmx_clean(spec["dmx"])
            if self.src is None:
                QTimer.singleShot(800, self.dmx_apply)
        if spec.get("vmic") is True and self.src is None:
            QTimer.singleShot(1000, lambda: self.vmic_start(silent=True))
        if spec.get("ndi") is True and self.src is None:      # (saved on: on again, as the classic interface)
            QTimer.singleShot(600, lambda: self.ndi_start(silent=True))
        if spec.get("vcam") is True and self.src is None:
            QTimer.singleShot(900, lambda: self.vcam_start(silent=True))
        self.ar = P.ar_clean(spec.get("audio") if isinstance(spec.get("audio"), dict) else None)
        self.vst = P.vst_clean(spec.get("vst"))
        self.audio_apply()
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
                     "show_mouse": self.chks[5].isChecked(),
                     "resolution": self.out_canvas() and self.combos["res_label"].currentText().strip() or "",
                     "fps": self.out_fps_set() and self.combos["fps_label"].currentText().strip() or "",
                     "ndi": self.ndi_sender is not None and not getattr(self, "_vcam_ndi", False), "vcam": self.vcam is not None,
                     "ndi_cfg": self.ndi_cfg_get(), "ndi_quality": self.ndi_quality, "vcam_name": getattr(self, "vcam_name", None) or "",
                     "st2110": self.st_cfg_get(), "rtmp": [{k: v for k, v in c.items() if k != "key"} for c in self.rtmp_cfgs],
                     "vmic": self.vmic is not None, "vmic_name": self.vmic_name or "", "vmic_cfg": dict(self.vmic_cfg or {}),
                     "dmx": P.dmx_clean(self.dmx), "timecode": dict(self.tc_cfg or {})})
        spec["audio"] = P.ar_clean(json.loads(json.dumps(self.ar)))
        spec["vst"] = P.vst_clean(self.vst)
        spec["split"] = self.src.num if self.src is not None else None
        scs = QGuiApplication.screens()
        spec["screen"] = qt_screen_geo(scs[self.screen_idx]) if self.screen_idx is not None and 0 <= self.screen_idx < len(scs) else None
        return spec

    def set_xf(self, xf):
        self.xf = xf
        if getattr(self, "xf_btn", None) is not None:
            self.xf_btn.setText(P._ico_split(self.win.T("xf_title"))[1] + ("" if P.xf_is_default(xf) else " •"))
        self.eng.xf = None if P.xf_is_default(xf) else xf
        self.eng._refresh()
        self.win.mark_dirty() if hasattr(self, "spec") else None

    def apply_pip_cfg(self):
        for n, pp in self.eng.pips.items():
            c = self.pip_cfg[n - 1]
            pp["rect"] = tuple(P.pip_rect(c))
            pp["eng"].item_alpha = float(c.get("opacity", 1.0))
            pp["xf"] = P.pip_xf(c)
            try:
                pp["eng"].m.mute = bool(c.get("mute") or self.mute.isChecked())
            except Exception:
                pass
        self.eng._refresh()

    def toggle_testpat(self):
        """The Test pattern button: its menu (the classic interface's patterns, ✓ the one on, «Off»)."""
        T = self.win.T
        m = QMenu(self)
        cur = self.eng.testpat
        for mode in P.TP_MODES:
            if mode is None:
                m.addSeparator()
                continue
            m.addAction(("✓  " if cur == mode else "     ") + T("tp_" + mode), lambda md=mode: self.set_testpat(md))
        m.addSeparator()
        a = m.addAction("     " + T("tp_off"), lambda: self.set_testpat(None))
        a.setEnabled(cur is not None)
        m.exec(self.tp_btn.mapToGlobal(self.tp_btn.rect().bottomLeft()))

    def set_testpat(self, mode):
        self.eng.testpat = mode
        self.eng.tp_label, self.eng.tp_t0 = self.name.text(), time.monotonic()
        self.win._decorate(self.tp_btn, self.win.T("btn_testpat") + (" •" if mode else ""), "icon")
        self.eng._refresh()
        if self.screen_win is not None:
            try:
                self.screen_win.update()
            except Exception:
                pass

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
        """The output's picture in a bigger window of its own (the classic «Bigger window»), optionally always on top."""
        w = getattr(self, "_big", None)
        if w is not None and w.isVisible():
            w.raise_()
            w.activateWindow()
            return
        T = self.win.T
        top = bool(load_cfg().get("big_ontop", False))
        w = QWidget(None, Qt.Window | (Qt.WindowStaysOnTopHint if top else Qt.Widget))
        w.setWindowTitle(f"{self.name.text()} — {T('big_title')}")
        w.setMinimumSize(320, 180)
        w.setStyleSheet("background:black;")
        lay = QVBoxLayout(w)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)
        v = VideoView(self.eng, "")
        lay.addWidget(v, 1)
        bar = QHBoxLayout()
        bar.setContentsMargins(8, 2, 8, 2)
        bar.addStretch(1)
        cb = QCheckBox(T("big_ontop"))
        cb.setStyleSheet("color:#c8d6e8; background:#10161f;")
        cb.setChecked(top)

        def ontop(on):
            save_cfg({"big_ontop": bool(on)})
            g = w.geometry()
            w.setWindowFlag(Qt.WindowStaysOnTopHint, bool(on))
            w.setGeometry(g)
            w.show()
        cb.toggled.connect(ontop)
        bar.addWidget(cb)
        bw = QWidget()
        bw.setStyleSheet("background:#10161f;")
        bw.setLayout(bar)
        lay.addWidget(bw)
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
        if self.src is not None:                        # (a split shows what it copies)
            self.screen.setText(self.win.t("split_pick", n=self.src.name.text()) + "  ▾")
        elif self.screen_idx is not None and 0 <= self.screen_idx < len(scs):
            self.screen.setText(self.win.screen_label(self.screen_idx, scs[self.screen_idx], short=True) + "  ▾")
        else:
            self.screen.setText(self.win.T("screen_none") + "  ▾")

    def _screen_menu(self):
        return self.win.out_screen_menu(self)

    def _ndi_q_menu(self, gpos):
        m = QMenu(self)
        for qv in ("1", "1/2", "1/4"):
            m.addAction(("✓  " if getattr(self, "ndi_quality", "1") == qv else "     ") + f"{self.win.T('quality_label')} {qv}",
                        lambda v=qv: (setattr(self, "ndi_quality", v), setattr(self.tap, "dirty", True), self.win.mark_dirty()))
        m.exec(gpos)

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
        self.pa_stop()
        self.close_io2()
        self.ndi_stop()
        self.vcam_stop()
        r, self.rec = self.rec, None
        if r is not None:                              # (the app / output closes: the recording is saved now)
            try:
                r.finish()
            except Exception:
                pass
        if self.screen_win is not None:
            self.screen_win.close_()
        try:
            self.eng.views.remove(self.view)
        except ValueError:
            pass
        if self.src is None:
            self.eng.close()


# ---------------------------------------------------------------------------------------------------------------- list
def dropped_paths(md):
    """Local files of a drop; a link or text (YouTube, Spotify, a stream) comes as one «\0text:» entry."""
    paths = [u.toLocalFile() for u in md.urls() if u.isLocalFile()] if md.hasUrls() else []
    if paths:
        return paths
    txt = md.text() if md.hasText() else " ".join(u.toString() for u in md.urls())
    return ["\0text:" + txt] if txt.strip() else []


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
        if e.mimeData().hasUrls() or e.mimeData().hasText():
            e.acceptProposedAction()
        else:
            super().dragEnterEvent(e)

    dragMoveEvent = dragEnterEvent

    def dropEvent(self, e):
        if e.mimeData().hasUrls() or e.mimeData().hasText():
            self.files_dropped.emit(dropped_paths(e.mimeData()))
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
        if e.mimeData().hasUrls() or e.mimeData().hasText():
            e.acceptProposedAction()

    dragMoveEvent = dragEnterEvent

    def dropEvent(self, e):
        if e.mimeData().hasUrls() or e.mimeData().hasText():
            self.files_dropped.emit(dropped_paths(e.mimeData()))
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
    raw["countdown"] = ({k: (P.tp_save(v) if k == "tp" and isinstance(v, dict) else v) for k, v in it["cd"].items()
                         if k not in ("running", "acc", "t0") and not k.startswith("_")}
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
            m.addAction("▶  " + self.win.T("sc_in_pla"), lambda: self.win.ly_play(self.o, LY_ROWS[r], st["cells"][key]))
            m.addAction("■  " + self.win.T("sc_in_sto"), lambda: self.win.ly_stop(self.o, LY_ROWS[r]))
            m.addSeparator()
            m.addAction(self.win.T("ly_clear_cell"), lambda: (st["cells"].pop(key, None), self.win.mark_dirty(), self.canvas.update()))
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

    def __init__(self, app=None):
        super().__init__()
        self.ls = {}
        self.app = app                                # (CdaSource reads its texts through app.t)

    def start(self, it):
        iid = it["id"]
        if iid in self.ls:
            return self.ls[iid]
        ff = find_ffmpeg()
        if not ff and not it.get("is_countdown") and self.app is not None and hasattr(self.app, "ffmpeg_missing") \
                and not str(iid).startswith("_"):
            self.app.ffmpeg_missing(it)                # (a live input needs ffmpeg: downloaded once, then the input starts)
        notify = lambda _l, i=iid: self.changed.emit(i)
        listener = None
        try:
            if it.get("is_countdown"):
                listener = P.CdaSource(self.app, it)
                listener.fps = 30.0
            elif it.get("is_ndi"):
                if P.NDI.available and ff:
                    listener = P.NdiReceiver(ff, it["ndi_source"], it.get("ndi_low_bw"), P.free_udp_ports(P.UDP_PORTS), notify)
            elif it.get("is_rtmp"):
                if ff:
                    listener = P.RtmpListener(ff, it["name"], it["rtmp_port"], P.free_udp_ports(P.UDP_PORTS), notify)
            elif it.get("is_slideshow"):
                if ff:
                    listener = P.SlideshowRunner(ff, it.get("ss"), [], notify, os.path.join(P.app_data_dir(), "player_cache"))
            elif it.get("is_capture"):
                cap = P.cap_clean(it.get("cap"))
                if cap is None:
                    return None
                k = cap["kind"]
                if k == "web" and ff and str(cap.get("vc") or "").startswith("p:"):
                    srv = self.app.vc(start=True) if self.app is not None else None
                    if srv is None:
                        return None
                    listener = P.VCParticipantSource(ff, srv, cap["vc"][2:], P.free_udp_ports(P.UDP_PORTS), notify)
                elif k == "spotify" and ff:
                    listener = P.SpotifyWebSource(ff, cap, P.free_udp_ports(P.UDP_PORTS), notify,
                                                  os.path.join(os.path.expanduser("~"), ".leitor_spotify_browser"))
                elif k == "web" and ff and cap.get("url") and not cap.get("vc"):
                    w_, h_ = (int(x) for x in cap["size"].split("x"))
                    listener = P.SpotifyWebSource(ff, cap, P.free_udp_ports(P.UDP_PORTS), notify,
                                                  os.path.join(P.app_data_dir(), "player_cache", "browser", cap["pid"]),
                                                  url=cap["url"], size=(w_, h_), fps=int(cap["fps"]), web=True)
                elif k == "isf":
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
        if it.get("is_slideshow"):
            return True                                # (the slideshow driver puts the slides on the players)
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
        if (it.get("is_ndi") and it.get("ndi_lowlat")) or str((it.get("cap") or {}).get("vc") or "").startswith("p:"):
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
class TriggerEngine:
    """Triggers (automations, the classic interface's engine): WHEN something is in a STATE -> an ACTION (with delay). Checked every
    0.2 s; saved in the show («triggers», the same format), and as lists of their own (.mmptriggers)."""

    def tg(self, key, **kw):
        txt = P.TRG_TXT.get(self.lang, P.TRG_TXT["en"]).get(key) or P.TRG_TXT["en"].get(key, key)
        return txt.format(**kw) if kw else txt

    def trg_list(self):
        return self.__dict__.setdefault("triggers", [])

    def trg_item(self, uid):
        return next((x for x in self.items if not x.get("is_group") and str(x.get("uid") or "") == str(uid)), None) if uid else None

    def trg_out(self, num):
        num = str(num).split(":")[0]                            # («1:p2» = PiP 2 of output 1)
        return next((o for o in self.outs if o.src is None and str(o.num) == num), None)

    @staticmethod
    def trg_pip_n(ref):
        m = re.fullmatch(r"\d+:p([1-4])", str(ref or ""))
        return int(m.group(1)) if m else None

    @staticmethod
    def trg_secs(val):
        """«90», «1:30», «1:02:03», «-30», «+1:00» -> seconds."""
        v = str(val or "").strip().replace(",", ".")
        sign = -1.0 if v.startswith("-") else 1.0
        v = v.lstrip("+-")
        parts = v.split(":")
        if not v or len(parts) > 3:
            raise ValueError("time?")
        secs = 0.0
        for p_ in parts:
            secs = secs * 60 + float(p_ or 0)
        return sign * secs

    @staticmethod
    def trg_out_on(o):
        return o.screen_win is not None

    @staticmethod
    def _eng_state(e):
        """(playing, paused) of an output's player."""
        if e.cur is None:
            return False, False
        if e.synth is not None or e.cd_item is not None:
            return True, False
        try:
            paused, idle = bool(e.m.pause), bool(e.m.idle_active)
        except Exception:
            return False, False
        return (not paused and not idle), (paused and not idle)

    def trg_item_state(self, it):
        """(playing, paused, pos, dur) of an item on the outputs (the first output that has it)."""
        for o in self.outs:
            if o.src is None and o.eng.cur is it:
                playing, paused = self._eng_state(o.eng)
                pos, d0 = o.eng._pos
                dur = float(it.get("out") or d0 or it.get("dur") or 0.0)
                return playing, paused, float(pos or 0.0), dur
        return False, False, None, None

    def trg_conds(self, tr, now):
        w, st = tr["when"], tr["state"]
        if w == "item":
            it = self.trg_item(tr["ref"])
            if it is None:
                return False
            playing, paused, pos, dur = self.trg_item_state(it)
            mem = tr.setdefault("_mem", {})
            ppos, pdur, was = mem.get("pos"), mem.get("dur"), mem.get("playing", False)
            mem["pos"], mem["dur"], mem["playing"] = pos, dur, playing
            if st == "playing":
                return playing
            if st == "paused":
                return paused
            if st == "stopped":
                return not playing and not paused
            if st == "ended":
                return bool(was and not playing and not paused and ppos is not None and pdur and ppos >= pdur - 1.5)
            if st == "marker":
                try:
                    k = int(float(tr["value"])) - 1
                    mt = (it.get("marks") or [])[k]["t"]
                except (ValueError, IndexError, KeyError, TypeError):
                    return False
                return bool(playing and pos is not None and ppos is not None and ppos < mt <= pos and pos - ppos < 2.0)
            if st == "remaining":
                try:
                    n = float(tr["value"])
                except ValueError:
                    return False
                return bool(playing and pos is not None and dur and (dur - pos) <= n)
            return False
        if w == "output":
            o = self.trg_out(tr["ref"])
            if o is None:
                return False
            playing, paused = self._eng_state(o.eng)
            muted = o.mute.isChecked()
            rec = o.rec is not None
            stream = o.rtmp_live()
            on = self.trg_out_on(o)
            return {"on": on, "off": not on, "playing": playing, "paused": paused, "stopped": not playing and not paused,
                    "muted": muted, "unmuted": not muted, "rec_on": rec, "rec_off": not rec,
                    "stream_on": stream, "stream_off": not stream}.get(st, False)
        if w == "countdown":
            it = self.trg_item(tr["ref"])
            cd = (it or {}).get("cd") if it is not None and it.get("is_countdown") else None
            if not cd:
                return False
            left, done = P.cd_value(cd, time.monotonic())
            if st == "cd_zero":
                return bool(done)
            if st == "cd_started":
                return bool(cd.get("running"))
            if st == "cd_paused":
                return not cd.get("running") and not done and P.cd_elapsed(cd, time.monotonic()) > 0
            try:
                v = str(tr["value"]).strip()
                at = self.trg_secs(v) if ":" in v else float(v.replace(",", ".")) * 60.0
            except ValueError:
                return False
            if cd.get("mode") == "up":
                return left >= at
            return 0 < left <= at + 1e-6 or (done and at <= 0)
        if w == "live":
            it = self.trg_item(tr["ref"])
            live = it is not None and self.feeds.live(it)
            return live if st == "signal_on" else (it is not None and not live)
        return None

    def trg_tick(self):
        boot = self.__dict__.setdefault("_trg_boot", time.time())
        if not self.__dict__.get("_trg_started") and time.time() - boot > 3.0:
            self._trg_started = True                           # «App start»: once the app (and its show) is ready
            for tr in list(self.trg_list()):
                if tr.get("on") and tr["when"] == "start":
                    self.trg_fire(tr)
        trs = self.trg_list()
        now = time.time()
        prev = self.__dict__.get("_trg_t") or now
        self._trg_t = now
        if not trs:
            return
        lt_prev, lt_now = time.localtime(prev), time.localtime(now)
        sod = lambda lt: lt.tm_hour * 3600 + lt.tm_min * 60 + lt.tm_sec
        for tr in list(trs):
            if not tr.get("on"):
                tr.pop("_last_c", None)
                tr.pop("_next", None)
                continue
            w, st = tr["when"], tr["state"]
            fire = False
            try:
                if w == "time":
                    tgt = P.trg_parse_time(tr["value"])
                    a, b = sod(lt_prev), sod(lt_now)
                    crossed = tgt is not None and ((a < tgt <= b) if b >= a else (tgt > a or tgt <= b))
                    wd = lt_now.tm_wday
                    day_ok = {"daily": True, "weekdays": wd < 5, "weekend": wd >= 5}.get(st, st == P.TRG_STATES["time"][3 + wd])
                    fire = crossed and day_ok
                elif w == "date":
                    ts = P.trg_parse_date(tr["value"])
                    fire = ts is not None and prev < ts <= now
                elif w == "interval":
                    try:
                        n = max(0.5, float(tr["value"]))
                    except ValueError:
                        n = 0
                    if n:
                        nxt = tr.get("_next")
                        if nxt is None or nxt - now > n:
                            tr["_next"] = now + n
                        elif now >= nxt:
                            tr["_next"] = nxt + n if now - nxt < n else now + n
                            busy = any(o.src is None and self._eng_state(o.eng)[0] for o in self.outs)
                            fire = {"always": True, "any_playing": busy, "none_playing": not busy}.get(st, True)
                else:
                    c = self.trg_conds(tr, now)
                    if c is not None:
                        last = tr.get("_last_c")
                        tr["_last_c"] = bool(c)
                        fire = bool(c) and last is False      # (the first look only learns the state)
            except Exception as exc:
                P.diag_log(f"trigger {tr.get('name') or tr['id']}: {exc}")
                fire = False
            if fire:
                self.trg_fire(tr)

    def trg_fire(self, tr, test=False):
        tr["_fired_at"] = time.time()
        if tr.get("once") and not test:
            tr["on"] = False
        delay = float(tr.get("delay") or 0)
        if delay > 0 and not test:
            QTimer.singleShot(int(delay * 1000), lambda: self.trg_do(tr))
        else:
            self.trg_do(tr)
        if not test:
            for other in self.trg_list():
                if other is not tr and other.get("on") and other["when"] == "trigger" and str(other["ref"]) == str(tr["id"]):
                    QTimer.singleShot(1, lambda o=other: self.trg_fire(o))
        self.trg_win_refresh()

    def trg_do(self, tr):
        a, ref, val = tr["action"], tr["aref"], tr["aval"]
        kind = P.TRG_ACT_REF.get(a)
        name = tr.get("name") or self.trg_desc(tr)
        P.diag_log(f"trigger «{name}» -> {a} {ref} {val}".strip())
        try:
            o = self.trg_out(ref) if kind in ("output", "pip", "pipstate") else None
            it = self.trg_item(ref) if kind == "item" else None
            if kind == "output" and o is None:
                raise ValueError("output?")
            if kind == "item" and it is None:
                raise ValueError("item?")
            pn = self.trg_pip_n(ref) if kind in ("output", "pip") else None
            if kind == "pip" and (o is None or pn is None):
                raise ValueError("PiP?")
            cdi = None
            if kind == "countdown":
                cdi = self.trg_item(ref)
                if cdi is None or not cdi.get("is_countdown"):
                    raise ValueError("countdown?")
            m_ = None
            if kind == "pipstate":
                m_ = re.fullmatch(r"(\d+):p([1-4]):(full|manual)", str(ref or ""))
                if o is None or m_ is None:
                    raise ValueError("PiP?")
                pn = int(m_.group(2))
            pp = o.eng.pips.get(pn) if (o is not None and pn) else None
            deck = pp["eng"] if (pp is not None and pp.get("item") is not None) else None
            vol = lambda: max(0.0, min(100.0, float(val.replace(",", ".").replace("%", "") or 0)))
            if a == "pip_state":
                o.pip_cfg[pn - 1]["mode"] = m_.group(3)
                o.apply_pip_cfg()
                if PipDialog._inst is not None:
                    PipDialog._inst.load_fields()
            elif a == "pip_play":
                k = int(float(val.strip() or 0)) - 1
                if not (0 <= k < len(self.items)) or self.items[k].get("is_group"):
                    raise ValueError("item nº?")
                self.pip_play(o, self.items[k], pn)
            elif a == "pip_stop" or (a == "out_stop" and pn):
                if deck is not None:
                    self.pip_stop(o, pn)
            elif pn and a in ("out_play", "out_pause"):
                if deck is not None:
                    deck.m.pause = a == "out_pause"
            elif pn and a in ("out_mute", "out_unmute"):
                o.pip_cfg[pn - 1]["mute"] = a == "out_mute"
                o.apply_pip_cfg()
            elif pn and a == "out_volume":
                if deck is not None:
                    deck.m.volume = vol()
            elif a in ("cd_start", "cd_pause", "cd_reset"):
                self.cd_control(cdi, a[3:])
            elif a == "cd_set":
                self.cd_control(cdi, "total", self.trg_secs(val))
            elif a == "cd_add":
                self.cd_control(cdi, "shift", self.trg_secs(val))
            elif a == "play_item":
                self.play_item(it)
            elif a == "stop_item":
                for x in self.outs:
                    if x.src is None and x.eng.cur is it:
                        self.stop_output(x)
            elif a == "preview_item":
                r = self.items.index(it)
                self.table.setCurrentCell(r, 2)
                self._select(r)
            elif a == "out_play":
                playing, paused = self._eng_state(o.eng)
                if paused:
                    o.eng.m.pause = False
                elif not playing:
                    o._play_pause()
            elif a == "out_pause":
                if self._eng_state(o.eng)[0] and o.eng.synth is None:
                    o.eng.m.pause = True
            elif a == "out_stop":
                self.stop_output(o)
            elif a in ("out_next", "out_prev"):
                self.step(o, 1 if a == "out_next" else -1)
            elif a in ("out_on", "out_off"):
                if self.trg_out_on(o) != (a == "out_on"):
                    o.on_btn.setChecked(a == "out_on")
            elif a in ("out_mute", "out_unmute"):
                o.mute.setChecked(a == "out_mute")
            elif a == "out_volume":
                o.vol.setValue(int(round(vol())))
            elif a == "out_seek":
                if o.eng.cur is not None:
                    o.eng.seek(max(0.0, float(val.replace(",", ".") or 0)))
            elif a == "rec_start":
                if o.rec is None:
                    err = o.rec_start(P.rec_settings_clean(load_cfg().get("rec")))
                    if err:
                        raise RuntimeError(err)
            elif a == "rec_stop":
                if o.rec is not None:
                    o.rec_stop(ask=False)
            elif a == "stream_start":
                for k in range(P.RTMP_TABS):
                    c_ = o.rtmp_cfgs[k]
                    if c_.get("in_all", True) and P.rtmp_target(dict(c_, kind=P.STREAM_KINDS[k])) and not o.rtmp_live(k):
                        o.rtmp_start(k)
            elif a == "stream_stop":
                o.rtmp_stop()
            elif a in ("ndi_on", "ndi_off"):
                o.ndi_toggle(a == "ndi_on")
            elif a == "play_all":
                self.play_all()
            elif a == "pause_all":
                self.pause_all()
            elif a == "stop_all":
                self.stop_all()
            elif a in ("blackout_on", "blackout_off"):
                self.blackout(a == "blackout_on")
            elif a in ("mv_on", "mv_off"):
                if a == "mv_on":
                    self.mv_start()
                else:
                    self.mv_stop()
            elif a in ("co_on", "co_off"):
                (self.co_start if a == "co_on" else self.co_stop)()
            elif a in ("trigger_on", "trigger_off"):
                for t2 in self.trg_list():
                    if str(t2["id"]) == str(ref):
                        t2["on"] = a == "trigger_on"
            elif a == "run":
                if val.strip():
                    import subprocess
                    subprocess.Popen(val, shell=True, **({"creationflags": 0x08000000} if P.IS_WIN else {}))
            elif a == "http":
                if val.strip():
                    def get(u=val.strip()):
                        try:
                            urllib.request.urlopen(u, timeout=10).read(1024)
                        except Exception as exc:
                            P.diag_log(f"trigger «{name}»: HTTP {u} failed ({exc})")
                    threading.Thread(target=get, daemon=True).start()
            elif a == "shortcut":
                fn = self._sc_fn(ref) if ref else None
                if fn is None:
                    raise ValueError("shortcut?")
                fn()
            self.status(self.tg("fired", n=name, a=self.tg("a_" + a)))
        except Exception as exc:
            P.diag_log(f"trigger «{name}» failed: {exc}")
            self.status(self.tg("err", n=name, e=str(exc)[:80]))
        self.trg_win_refresh()

    # ---- names shown in the window
    def trg_ref_options(self, kind):
        if kind in ("item", "live"):
            res = []
            for k, it in enumerate(self.items):
                if it.get("is_group") or (kind == "live" and not is_live_item(it)):
                    continue
                if not it.get("uid"):
                    it["uid"] = os.urandom(5).hex()
                res.append((it["uid"], f"{k + 1}. {it.get('name') or os.path.basename(str(it.get('path') or ''))}"))
            return res
        outs = [o for o in self.outs if o.src is None]
        if kind in ("output", "pip"):
            res = [] if kind == "pip" else [(str(o.num), o.name.text()) for o in outs]
            for o in outs:
                res += [(f"{o.num}:p{n}", f"{o.name.text()} · PiP {n}") for n in range(1, 5)]
            return res
        if kind == "pipstate":
            return [(f"{o.num}:p{n}:{m}", f"{o.name.text()} · PiP {n} · {self.tg('ps_' + m)}") for o in outs for n in range(1, 5)
                    for m in ("full", "manual")]
        if kind == "countdown":
            res = []
            for k, it in enumerate(self.items):
                if it.get("is_countdown"):
                    if not it.get("uid"):
                        it["uid"] = os.urandom(5).hex()
                    res.append((it["uid"], f"{k + 1}. {it.get('name') or 'Countdown'}"))
            return res
        if kind == "trigger":
            return [(str(t["id"]), f"#{t['id']} {t.get('name') or self.trg_desc(t)}") for t in self.trg_list()]
        if kind == "shortcut":
            return [(a, self.t("sc_a_" + a)) for a in P.SC_ACTIONS]
        return []

    def trg_ref_label(self, kind, ref):
        return next((lab for v, lab in self.trg_ref_options(kind) if v == str(ref)), str(ref) if ref else "—")

    def trg_desc(self, tr):
        w = tr["when"]
        if w == "output":
            return self.trg_ref_label(w, tr["ref"])
        if w in ("item", "live", "trigger", "countdown"):
            return self.tg("w_" + w) + " " + self.trg_ref_label(w, tr["ref"])
        return self.tg("w_" + w) + (f" {tr['value']}" if tr["value"] and w != "start" else "")

    def trg_state_txt(self, tr):
        st = self.tg("s_" + tr["state"])
        if ((tr["when"] == "item" and tr["state"] in ("marker", "remaining")) or tr["state"] == "cd_at") and tr["value"]:
            st += f" {tr['value']}"
        return st

    def trg_action_txt(self, tr):
        a = tr["action"]
        txt = self.tg("a_" + a)
        k = P.TRG_ACT_REF.get(a)
        if k:
            txt += " · " + self.trg_ref_label(k, tr["aref"])
        if a in P.TRG_ACT_VAL and tr["aval"]:
            txt += f" · {tr['aval'][:40]}"
        return txt

    def trg_win_refresh(self):
        d = TriggersDialog._inst
        if d is not None:
            d.refresh()

    def open_triggers(self):
        d = TriggersDialog._inst
        if d is not None:
            d.raise_()
            d.activateWindow()
            return
        d = TriggersDialog._inst = TriggersDialog(self)
        d.show()


class TriggersDialog(QDialog):
    """«Automations» (the classic Triggers window): the list on top, the editor of the selected trigger under it."""
    _inst = None

    def __init__(self, win):
        super().__init__(win)
        self.win = win
        tg = win.tg
        self.trs = win.trg_list()
        self.sel = None
        self.loading = False
        self.setWindowTitle(tg("title"))
        self.resize(1220, 660)
        self.setMinimumSize(980, 540)
        v = QVBoxLayout(self)
        v.setContentsMargins(10, 10, 10, 10)
        hl = QLabel(tg("hint"))
        hl.setWordWrap(True)
        hl.setProperty("kind", "hint")
        v.addWidget(hl)
        self.cols = ("on", "name", "when", "state", "action", "delay", "last")
        self.tv = QTableWidget(0, len(self.cols))
        self.tv.setHorizontalHeaderLabels([tg("c_" + c) for c in self.cols])
        self.tv.verticalHeader().setVisible(False)
        self.tv.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.tv.setSelectionMode(QAbstractItemView.SingleSelection)
        self.tv.setEditTriggers(QAbstractItemView.NoEditTriggers)
        hh = self.tv.horizontalHeader()
        for k, wd in enumerate((60, 150, 230, 170, 290, 70, 110)):
            self.tv.setColumnWidth(k, wd)
        hh.setSectionResizeMode(2, QHeaderView.Stretch)
        hh.setSectionResizeMode(4, QHeaderView.Stretch)
        self.tv.itemSelectionChanged.connect(self.on_select)
        self.tv.cellClicked.connect(self.cell_clicked)
        v.addWidget(self.tv, 1)
        btns = QHBoxLayout()
        strip = lambda t_: t_.lstrip("＋▶ ").strip()
        for ic, txt, fn, acc in (("add", strip(tg("add")), self.add, True), ("content_copy", tg("dup"), self.dup, False),
                                 ("delete", tg("del"), self.delete, False), ("arrow_upward", "", lambda: self.move(-1), False),
                                 ("arrow_downward", "", lambda: self.move(1), False), ("play_arrow", strip(tg("test")), self.test, False)):
            b = win.ibtn(ic, "accent" if acc else "", fn, txt)
            if txt:
                b.setMinimumWidth(b.fontMetrics().horizontalAdvance(txt) + 56)
            else:
                b.setFixedWidth(34)
            btns.addWidget(b)
        btns.addStretch(1)
        for ic, txt, fn in (("save", tg("save"), self.save_list), ("folder_open", tg("load"), lambda: self.load_list()),
                            ("close", tg("close"), self.close)):
            btns.addWidget(win.ibtn(ic, "", fn, txt))
        v.addLayout(btns)
        from PySide6.QtWidgets import QGroupBox, QDoubleSpinBox
        self.ed = QGroupBox("")
        ev = QVBoxLayout(self.ed)
        self.empty = QLabel(tg("none_sel"))
        self.empty.setProperty("kind", "hint")
        ev.addWidget(self.empty)
        self.rows = QWidget()
        rv = QVBoxLayout(self.rows)
        rv.setContentsMargins(0, 0, 0, 0)
        r0 = QHBoxLayout()
        self.c_on = QCheckBox(tg("on"))
        self.c_on.toggled.connect(lambda _x: self.put())
        r0.addWidget(self.c_on)
        r0.addSpacing(14)
        r0.addWidget(QLabel(tg("name")))
        self.e_name = QLineEdit()
        self.e_name.setFixedWidth(240)
        self.e_name.textEdited.connect(lambda _x: self.put())
        r0.addWidget(self.e_name)
        r0.addSpacing(14)
        self.c_once = QCheckBox(tg("once"))
        self.c_once.toggled.connect(lambda _x: self.put())
        r0.addWidget(self.c_once)
        r0.addStretch(1)
        rv.addLayout(r0)

        def combo(w_, items=()):
            cb = QComboBox()
            cb.setMinimumWidth(w_)
            cb.addItems(list(items))
            cb.activated.connect(lambda _i: self.put())
            return cb

        def lab(t_, w_=None):
            lb = QLabel(t_)
            if w_:
                lb.setFixedWidth(w_)
            return lb
        r1 = QHBoxLayout()
        r1.addWidget(lab(tg("when"), 70))
        self.cb_when = combo(170, [tg("w_" + k) for k in P.TRG_WHEN])
        r1.addWidget(self.cb_when)
        r1.addSpacing(10)
        r1.addWidget(lab(tg("ref")))
        self.cb_ref = combo(220)
        r1.addWidget(self.cb_ref)
        r1.addSpacing(10)
        r1.addWidget(lab(tg("state")))
        self.cb_state = combo(200)
        r1.addWidget(self.cb_state)
        r1.addSpacing(10)
        self.lb_val = lab(tg("value"))
        r1.addWidget(self.lb_val)
        self.e_val = QLineEdit()
        self.e_val.setFixedWidth(160)
        self.e_val.textEdited.connect(lambda _x: self.put())
        r1.addWidget(self.e_val)
        r1.addStretch(1)
        rv.addLayout(r1)
        r2 = QHBoxLayout()
        r2.addWidget(lab(tg("action"), 70))
        self.cb_act = combo(240, [tg("a_" + k) for k in P.TRG_ACTIONS])
        r2.addWidget(self.cb_act)
        r2.addSpacing(10)
        r2.addWidget(lab(tg("aref")))
        self.cb_aref = combo(210)
        r2.addWidget(self.cb_aref)
        r2.addSpacing(10)
        self.lb_aval = lab(tg("aval"))
        r2.addWidget(self.lb_aval)
        self.e_aval = QLineEdit()
        self.e_aval.setFixedWidth(190)
        self.e_aval.textEdited.connect(lambda _x: self.put())
        r2.addWidget(self.e_aval)
        r2.addSpacing(10)
        r2.addWidget(lab(tg("delay")))
        self.sp_delay = QDoubleSpinBox()
        self.sp_delay.setRange(0, 86400)
        self.sp_delay.setSingleStep(0.5)
        self.sp_delay.setDecimals(1)
        self.sp_delay.setFixedWidth(80)
        self.sp_delay.valueChanged.connect(lambda _x: self.put())
        r2.addWidget(self.sp_delay)
        r2.addStretch(1)
        rv.addLayout(r2)
        ev.addWidget(self.rows)
        v.addWidget(self.ed)
        self.refs = {"ref": [], "aref": []}
        self.tm = QTimer(self)
        self.tm.timeout.connect(self.refresh)
        self.tm.start(1000)
        self.pick(self.trs[0]["id"] if self.trs else None)

    def cur(self):
        return next((t for t in self.trs if t["id"] == self.sel), None)

    def refresh(self):
        win = self.win
        ids = [t["id"] for t in self.trs]
        if self.tv.rowCount() != len(ids):
            self.tv.setRowCount(len(ids))
        for r, t in enumerate(self.trs):
            last = time.strftime("%H:%M:%S", time.localtime(t["_fired_at"])) if t.get("_fired_at") else ""
            vals = ("☑" if t.get("on") else "☐", t.get("name") or "", win.trg_desc(t), win.trg_state_txt(t),
                    win.trg_action_txt(t), f"{t['delay']:g} s" if t.get("delay") else "", last)
            for c, val in enumerate(vals):
                cell = self.tv.item(r, c)
                if cell is None:
                    cell = QTableWidgetItem(val)
                    if c in (0, 5, 6):
                        cell.setTextAlignment(Qt.AlignCenter)
                    self.tv.setItem(r, c, cell)
                elif cell.text() != val:
                    cell.setText(val)
            self.tv.item(r, 0).setData(Qt.UserRole, t["id"])
        if self.sel in ids:
            r = ids.index(self.sel)
            if self.tv.currentRow() != r:
                self.tv.blockSignals(True)
                self.tv.selectRow(r)
                self.tv.blockSignals(False)

    def on_select(self):
        r = self.tv.currentRow()
        self.sel = self.trs[r]["id"] if 0 <= r < len(self.trs) else None
        self.load(self.cur())

    def cell_clicked(self, r, c):
        if c == 0 and 0 <= r < len(self.trs):
            t = self.trs[r]
            t["on"] = not t.get("on")
            t.pop("_last_c", None)
            self.win.mark_dirty()
            self.refresh()
            if t["id"] == self.sel:
                self.load(t)

    def fill_combos(self, t):
        win, tg = self.win, self.win.tg
        when = t["when"]
        self.cb_state.clear()
        self.cb_state.addItems([tg("s_" + s) for s in P.TRG_STATES[when]])
        kind = when if when in ("item", "output", "live", "trigger", "countdown") else None
        self.refs["ref"] = win.trg_ref_options(kind) if kind else []
        if kind == "trigger":
            self.refs["ref"] = [r for r in self.refs["ref"] if r[0] != str(t["id"])]
        self.cb_ref.clear()
        self.cb_ref.addItems([lab for _v, lab in self.refs["ref"]])
        self.cb_ref.setEnabled(bool(kind))
        ak = P.TRG_ACT_REF.get(t["action"])
        self.refs["aref"] = win.trg_ref_options(ak) if ak else []
        self.cb_aref.clear()
        self.cb_aref.addItems([lab for _v, lab in self.refs["aref"]])
        self.cb_aref.setEnabled(bool(ak))
        needs_val = when in ("time", "date", "interval") or (when == "item" and t["state"] in ("marker", "remaining")) \
            or (when == "countdown" and t["state"] == "cd_at")
        hint = {"time": "v_time", "date": "v_date", "interval": "v_interval", "countdown": "v_cdat"}.get(when) or \
            ("v_" + t["state"] if when == "item" else "")
        self.lb_val.setText(tg("value") + (f" ({tg(hint)})" if hint and needs_val else ""))
        self.e_val.setEnabled(needs_val)
        vk = P.TRG_ACT_VAL.get(t["action"])
        self.lb_aval.setText(tg("aval") + (f" ({tg('v_' + vk)})" if vk else ""))
        self.e_aval.setEnabled(bool(vk))

    def load(self, t):
        tg = self.win.tg
        self.loading = True
        try:
            self.empty.setVisible(t is None)
            self.rows.setVisible(t is not None)
            if t is None:
                return
            self.c_on.setChecked(bool(t.get("on")))
            self.c_once.setChecked(bool(t.get("once")))
            self.e_name.setText(t.get("name") or "")
            self.cb_when.setCurrentIndex(P.TRG_WHEN.index(t["when"]))
            self.cb_act.setCurrentIndex(P.TRG_ACTIONS.index(t["action"]))
            self.e_val.setText(t.get("value") or "")
            self.e_aval.setText(t.get("aval") or "")
            self.sp_delay.setValue(float(t.get("delay") or 0))
            self.fill_combos(t)
            self.cb_state.setCurrentText(tg("s_" + t["state"]))
            self.cb_ref.setCurrentIndex(next((k for k, (v_, _l) in enumerate(self.refs["ref"]) if v_ == str(t["ref"])), -1))
            self.cb_aref.setCurrentIndex(next((k for k, (v_, _l) in enumerate(self.refs["aref"]) if v_ == str(t["aref"])), -1))
        finally:
            self.loading = False

    def put(self):
        """Every change in the editor goes to the trigger at once."""
        t = self.cur()
        if t is None or self.loading:
            return
        t["on"], t["once"] = self.c_on.isChecked(), self.c_once.isChecked()
        t["name"] = self.e_name.text().strip()[:80]
        when = P.TRG_WHEN[max(0, self.cb_when.currentIndex())]
        act = P.TRG_ACTIONS[max(0, self.cb_act.currentIndex())]
        changed = when != t["when"] or act != t["action"]
        if when != t["when"]:
            t["when"], t["ref"], t["value"] = when, "", ""
            t["state"] = P.TRG_STATES[when][0]
            t.pop("_last_c", None)
            t.pop("_next", None)
        else:
            k = self.cb_state.currentIndex()
            st = P.TRG_STATES[when][k] if 0 <= k < len(P.TRG_STATES[when]) else t["state"]
            if st != t["state"]:
                t["state"] = st
                t.pop("_last_c", None)
                changed = True
            k = self.cb_ref.currentIndex()
            rv = self.refs["ref"][k][0] if 0 <= k < len(self.refs["ref"]) else t["ref"]
            if rv != t["ref"]:
                t["ref"] = rv
                t.pop("_last_c", None)
            t["value"] = self.e_val.text().strip()[:200]
        if act != t["action"]:
            t["action"], t["aref"], t["aval"] = act, "", ""
        else:
            k = self.cb_aref.currentIndex()
            t["aref"] = self.refs["aref"][k][0] if 0 <= k < len(self.refs["aref"]) else t["aref"]
            t["aval"] = self.e_aval.text().strip()[:500]
        t["delay"] = float(self.sp_delay.value())
        if changed:
            self.load(t)
        self.win.mark_dirty()
        self.refresh()

    def pick(self, tid):
        self.sel = tid
        self.refresh()
        self.load(self.cur())

    def add(self):
        used = {t["id"] for t in self.trs}
        t = P.trg_clean({"when": "item", "state": "ended", "action": "play_item", "on": True}, used)
        self.trs.append(t)
        self.win.mark_dirty()
        self.pick(t["id"])

    def dup(self):
        t = self.cur()
        if t is None:
            return
        used = {x["id"] for x in self.trs}
        n = P.trg_clean(dict({k: x for k, x in t.items() if not k.startswith("_")}, id=0), used)
        self.trs.insert(self.trs.index(t) + 1, n)
        self.win.mark_dirty()
        self.pick(n["id"])

    def delete(self):
        t = self.cur()
        if t is None:
            return
        k = self.trs.index(t)
        self.trs.remove(t)
        self.win.mark_dirty()
        self.pick(self.trs[min(k, len(self.trs) - 1)]["id"] if self.trs else None)

    def move(self, d):
        t = self.cur()
        if t is None:
            return
        k = self.trs.index(t)
        j = max(0, min(len(self.trs) - 1, k + d))
        self.trs.insert(j, self.trs.pop(k))
        self.win.mark_dirty()
        self.pick(t["id"])

    def test(self):
        t = self.cur()
        if t is not None:
            self.win.trg_fire(t, test=True)

    def save_list(self):
        tg = self.win.tg
        path, _ = QFileDialog.getSaveFileName(self, tg("save"), "", "Triggers (*.mmptriggers);;JSON (*.json)")
        if not path:
            return
        if not os.path.splitext(path)[1]:
            path += ".mmptriggers"
        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump({"app": P.APP_ID, "triggers": [{k: x for k, x in t.items() if not k.startswith("_")} for t in self.trs]},
                          f, ensure_ascii=False, indent=1)
        except OSError as exc:
            QMessageBox.critical(self, tg("title"), str(exc))

    def load_list(self, path=None):
        tg = self.win.tg
        if not path:
            path, _ = QFileDialog.getOpenFileName(self, tg("load"), "", "Triggers (*.mmptriggers *.json);;* (*.*)")
        if not path:
            return
        try:
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            new = P.trg_list_clean(data.get("triggers") if isinstance(data, dict) else data)
        except Exception:
            new = None
        if not new:
            QMessageBox.critical(self, tg("title"), tg("bad_file"))
            return
        if self.trs and QMessageBox.question(self, tg("title"), tg("load_merge")) == QMessageBox.Yes:
            used = {t["id"] for t in self.trs}
            for t in new:
                self.trs.append(P.trg_clean(dict(t, id=0) if t["id"] in used else t, used))
        else:
            self.trs[:] = new
        self.win.mark_dirty()
        self.win.status(tg("loaded", n=len(new)))
        self.pick(self.trs[0]["id"] if self.trs else None)

    def closeEvent(self, e):
        self.tm.stop()
        TriggersDialog._inst = None
        super().closeEvent(e)


# ---------------------------------------------------------------------------------------------------------------- YouTube
YT_CACHE = {}                                          # (url, format) -> {"t", "urls", "ua"}
YT_LOCKS = {}


def yt_args():
    """(yt-dlp program or None, cookie args, extra args) - the classic interface's settings (cookies / extra options)."""
    cookie_args = P.yt_cookie_opts()[1]
    extra = []
    for part in (P.yt_extra_opts()[1] or "").split(","):
        if "=" in part:
            k, v = part.split("=", 1)
            extra += ["--" + k, v]
    return P.yt_dlp_exe(), cookie_args, extra


def yt_run(args, timeout=120):
    import subprocess
    exe = P.ytdlp_tool() if P.ytdlp_tool_newer() else None
    cmd = ([exe] if exe else ([P.yt_dlp_exe()] if P.yt_dlp_exe() else list(P.YT_DLP_SELF))) + args
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, encoding="utf-8", errors="replace",
                          stdin=subprocess.DEVNULL, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))


def yt_resolve(path, fmt):
    """yt-dlp -g (worker thread) -> ([video (+ audio) address], user agent). Cached for 3 h (lives 15 min)."""
    key = (path, fmt)
    lk = YT_LOCKS.setdefault(key, threading.Lock())
    with lk:
        ent = YT_CACHE.get(key)
        if ent and ent["urls"] and time.time() - ent["t"] < ent.get("ttl", 3 * 3600):
            return ent["urls"], ent.get("ua")
        exe, ck, ex = yt_args()
        m = re.search(r"height<=(\d+)", fmt or "")
        hf = f"[height<={m.group(1)}]" if m else ""
        fb = f"bestvideo{hf}[vcodec!^=av01]+bestaudio/best{hf}[vcodec!^=av01]/bestvideo{hf}+bestaudio/best{hf}/best"
        urls, ua, err = [], None, ""
        t0 = time.time()
        for f in (fmt, fb):
            try:
                r = yt_run(["-g", "--no-playlist", "--no-warnings", "-f", f, "--print",
                            "HDR:%(http_headers,requested_formats.0.http_headers)j"] + ck + ex + [path], timeout=90)
            except Exception as exc:
                err = str(exc)
                continue
            urls = [u.strip() for u in r.stdout.splitlines() if u.strip().startswith("http")][:2]
            if urls:
                for ln in r.stdout.splitlines():
                    if ln.startswith("HDR:"):
                        try:
                            ua = (json.loads(ln[4:]) or {}).get("User-Agent")
                        except (ValueError, AttributeError):
                            ua = None
                break
            err = ((r.stderr or "").strip().splitlines() or ["no address returned"])[-1]
        P.diag_log(f"qt YouTube {path[-11:]}: yt-dlp took {time.time() - t0:.1f} s ({'ok' if urls else 'no address: ' + err[:120]})")
        if urls:
            YT_CACHE[key] = {"t": time.time(), "urls": urls, "ua": ua and str(ua)[:400]}
        return urls, ua


def yt_fmt(it, role):
    if role != "out":
        return "worstaudio/worst" if it.get("yt_audio") else P.PV_YTDL_FORMAT
    fmt = it.get("ytdl_format")
    if not fmt or fmt == "best":
        return P.YT_DEFAULT_FORMAT
    return P.yt_prefer_h264(fmt)


class YtDialog(QDialog):
    """«YouTube…» (the classic import window): paste a link -> title and picture; Video tab (quality, codec, hardware decoding) or
    Audio only tab; a playlist link asks for the video or the whole list (its videos listed)."""

    def __init__(self, win, initial=""):
        super().__init__(win)
        self.win = win
        T = win.T
        self.setWindowTitle(T("dlg_youtube"))
        self.setFixedWidth(560)
        v = QVBoxLayout(self)
        v.setContentsMargins(14, 12, 14, 14)
        v.addWidget(QLabel(T("ask_youtube_url")))
        self.url = QLineEdit(initial)
        self.url.textChanged.connect(lambda _t: self.tm.start(500))
        v.addWidget(self.url)
        _acc = win.account_line("youtube")
        al = QLabel(T("lg_using").format(name=_acc) if _acc else T("lg_none_hint"))
        al.setProperty("kind", "hint")
        v.addWidget(al)
        self.thumb = QLabel("▶")
        self.thumb.setAlignment(Qt.AlignCenter)
        self.thumb.setFixedSize(320, 180)
        th = P.THEMES[win.theme]
        self.thumb.setStyleSheet(f"background:{th['PANEL']}; border:1px solid {th['LINE']}; color:{th['MUTED']}; font-size:28pt;")
        v.addWidget(self.thumb, 0, Qt.AlignHCenter)
        self.title = QLabel("")
        self.title.setWordWrap(True)
        self.title.setAlignment(Qt.AlignCenter)
        v.addWidget(self.title)
        self.nb = QTabWidget()
        tv, ta = QWidget(), QWidget()
        self.nb.addTab(tv, T("yt_tab_video"))
        self.nb.addTab(ta, T("yt_tab_audio"))
        g = QGridLayout(tv)
        g.addWidget(QLabel(T("yt_q_video")), 0, 0)
        self.vq = QComboBox()
        self.vq.addItems([T("yt_q_best")] + [f"{h}p" for h in P.YT_VIDEO_HEIGHTS[1:]])
        g.addWidget(self.vq, 0, 1)
        g.addWidget(QLabel(T("yt_codec")), 0, 2)
        self.vc = QComboBox()
        self.vc.addItems([T("yt_codec_auto")] + [n for n, _p in P.YT_CODECS[1:]])
        g.addWidget(self.vc, 0, 3)
        self.hw = QCheckBox(T("yt_hw"))
        g.addWidget(self.hw, 1, 0, 1, 4)
        hl = QLabel(T("yt_hw_hint"))
        hl.setWordWrap(True)
        hl.setProperty("kind", "hint")
        g.addWidget(hl, 2, 0, 1, 4)
        g2 = QGridLayout(ta)
        g2.addWidget(QLabel(T("yt_q_audio")), 0, 0)
        self.aq = QComboBox()
        self.aq.addItems([T("yt_q_best")] + [T("yt_q_abr").format(n=a) for a in P.YT_AUDIO_ABR[1:]])
        g2.addWidget(self.aq, 0, 1)
        g2.setColumnStretch(2, 1)
        g2.setRowStretch(1, 1)
        v.addWidget(self.nb)
        from PySide6.QtWidgets import QRadioButton, QListWidget
        self.plbox = QWidget()
        pv = QVBoxLayout(self.plbox)
        pv.setContentsMargins(0, 6, 0, 0)
        self.rb_v, self.rb_p = QRadioButton(T("yt_opt_video")), QRadioButton(T("yt_opt_playlist"))
        self.rb_v.setChecked(True)
        for r_ in (self.rb_v, self.rb_p):
            r_.toggled.connect(lambda _x: self.refresh_button())
            pv.addWidget(r_)
        self.pl_title = QLabel("")
        self.pl_title.setWordWrap(True)
        pv.addWidget(self.pl_title)
        self.pl_lb = QListWidget()
        self.pl_lb.setFixedHeight(150)
        pv.addWidget(self.pl_lb)
        self.pl_count = QLabel("")
        pv.addWidget(self.pl_count)
        self.plbox.hide()
        v.addWidget(self.plbox)
        row = QHBoxLayout()
        self.ck_lbl = QLabel(win.yt_cookie_summary())
        self.ck_lbl.setProperty("kind", "hint")
        row.addWidget(win.ibtn("cookie", "", lambda: (win.yt_consent_flow(self), self.ck_lbl.setText(win.yt_cookie_summary())),
                               T("yt_cookies_btn")))
        row.addWidget(win.ibtn(None, "small", lambda: (YtCookiesDialog(win).exec(), self.ck_lbl.setText(win.yt_cookie_summary())), "⚙"))
        row.addWidget(self.ck_lbl)
        row.addStretch(1)
        self.ok = win.ibtn("download", "accent", self.accept, T("yt_btn_import"))
        self.ok.setEnabled(False)
        row.addWidget(self.ok)
        row.addWidget(win.ibtn("close", "", self.reject, T("yt_btn_cancel")))
        v.addLayout(row)
        self.state = {"seq": 0, "pl": None}
        self.tm = QTimer(self)
        self.tm.setSingleShot(True)
        self.tm.timeout.connect(self.lookup)
        if initial:
            self.tm.start(100)

    def refresh_button(self):
        T = self.win.T
        pl = self.state["pl"]
        if self.rb_p.isChecked() and pl:
            self.ok.setText(T("yt_btn_import_n").format(n=len(pl["entries"])))
        else:
            self.ok.setText(T("yt_btn_import"))
        self.ok.setEnabled(bool(P.yt_video_id(self.url.text()) or (self.rb_p.isChecked() and pl)))

    def lookup(self):
        url = self.url.text().strip()
        T = self.win.T
        self.state["seq"] += 1
        seq = self.state["seq"]
        vid, plid = P.yt_video_id(url), P.youtube_playlist_id(url)
        self.plbox.setVisible(bool(plid))
        self.state["pl"] = None
        self.pl_lb.clear()
        self.pl_count.setText("")
        if plid:
            self.rb_v.setEnabled(bool(vid))
            (self.rb_v if vid else self.rb_p).setChecked(True)
            self.pl_title.setText(T("yt_pl_loading"))
        self.refresh_button()
        if not vid and not plid:
            self.title.setText(T("yt_no_title") if url else "")
            self.thumb.setPixmap(QPixmap())
            self.thumb.setText("▶")
            return
        self.title.setText(T("yt_loading"))

        def work():
            res = {}
            if vid:
                res["title"] = P.clean_text(P.yt_oembed_title(url) or "")
                try:
                    res["img"] = urllib.request.urlopen(f"https://i.ytimg.com/vi/{vid}/mqdefault.jpg", timeout=8).read()
                except Exception:
                    res["img"] = None
            if plid:
                try:
                    _exe, ck, ex = yt_args()
                    r = yt_run(["-J", "--flat-playlist", "--no-warnings"] + ck + ex +
                               [f"https://www.youtube.com/playlist?list={plid}"], timeout=120)
                    d = json.loads(r.stdout) if r.returncode == 0 and r.stdout.strip() else None
                    if d:
                        ents = [e for e in (d.get("entries") or []) if isinstance(e, dict) and e.get("id")]
                        res["pl"] = {"title": d.get("title") or "", "entries": [
                            {"url": f"https://www.youtube.com/watch?v={e['id']}", "title": P.clean_text(e.get("title") or e["id"]),
                             "dur": float(e.get("duration") or 0)} for e in ents]}
                    else:
                        res["pl_err"] = ((r.stderr or "").strip().splitlines() or ["?"])[-1]
                except Exception as exc:
                    res["pl_err"] = str(exc)
            self.win.ui_call.emit(lambda: self.got(seq, res))
        threading.Thread(target=work, daemon=True).start()

    def got(self, seq, res):
        if seq != self.state["seq"] or not self.isVisible():
            return
        T = self.win.T
        if "title" in res:
            self.title.setText(res["title"] or T("yt_no_title"))
        if res.get("img"):
            pm = QPixmap()
            if pm.loadFromData(res["img"]):
                self.thumb.setPixmap(pm.scaled(320, 180, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        if "pl" in res:
            pl = self.state["pl"] = res["pl"]
            self.pl_title.setText(T("yt_pl_title").format(title=pl["title"]) if "{title}" in T("yt_pl_title") else pl["title"])
            for k, e in enumerate(pl["entries"][:500]):
                self.pl_lb.addItem(f"{k + 1}. {e['title']}")
            self.pl_count.setText(T("yt_pl_count").format(n=len(pl["entries"])) if pl["entries"] else T("yt_pl_empty"))
        elif "pl_err" in res:
            self.pl_title.setText(T("yt_pl_err").format(err=res["pl_err"][:120]) if "{err}" in T("yt_pl_err") else T("yt_pl_err"))
        self.refresh_button()

    def chosen(self):
        if self.nb.currentIndex() == 1:
            return {"fmt": P.yt_audio_format(P.YT_AUDIO_ABR[self.aq.currentIndex()]), "hw": False, "audio_only": True}
        h = P.YT_VIDEO_HEIGHTS[self.vq.currentIndex()]
        ci = self.vc.currentIndex()
        fmt = P.yt_build_codec(h, P.YT_CODECS[ci][0]) if ci else P.yt_build_format(h, 0)
        return {"fmt": fmt, "hw": self.hw.isChecked(), "audio_only": False}

    def result_value(self):
        if self.rb_p.isChecked() and self.state["pl"]:
            return {"mode": "playlist", "entries": self.state["pl"]["entries"], "opts": self.chosen()}
        return {"mode": "video", "url": self.url.text().strip(), "title": self.title.text(), "opts": self.chosen()}


class WebItemDialog(QDialog):
    """«Browser (web page)…» (the classic window): address, name, picture size / rate, where the sound comes from."""

    def __init__(self, win, item=None):
        super().__init__(win)
        self.win, self.item = win, item
        T = win.T
        self.cur = P.cap_clean(item.get("cap")) if item is not None else P.cap_clean({"kind": "web"})
        self.setWindowTitle(T("web_title"))
        v = QVBoxLayout(self)
        v.setContentsMargins(14, 14, 14, 14)
        g = QGridLayout()
        g.addWidget(QLabel(T("web_url")), 0, 0)
        self.url = QLineEdit(self.cur.get("url") or "")
        self.url.setMinimumWidth(460)
        self.url.returnPressed.connect(self.ok)
        g.addWidget(self.url, 0, 1, 1, 3)
        g.addWidget(QLabel(T("web_name")), 1, 0)
        self.name = QLineEdit(item.get("name") or "" if item is not None else "")
        self.name.setFixedWidth(240)
        g.addWidget(self.name, 1, 1)
        g.addWidget(QLabel(T("web_size")), 2, 0)
        self.size = QComboBox()
        self.size.addItems(list(P.WEB_SIZES))
        self.size.setCurrentText(self.cur["size"])
        g.addWidget(self.size, 2, 1)
        g.addWidget(QLabel(T("web_fps")), 2, 2, Qt.AlignRight)
        self.fps = QComboBox()
        self.fps.addItems([str(x) for x in P.WEB_FPS])
        self.fps.setCurrentText(str(self.cur["fps"]))
        g.addWidget(self.fps, 2, 3)
        g.addWidget(QLabel(T("web_audio")), 3, 0)
        self.page_lbl, self.none_lbl = T("web_a_page"), T("web_a_none")
        self.aud = QComboBox()
        try:
            devs = list(P.rtmp_audio_devices(find_ffmpeg()))
        except Exception:
            devs = []
        self.aud.addItems([self.page_lbl, self.none_lbl] + devs)
        self.aud.setCurrentText(self.page_lbl if self.cur["amode"] == "page" else
                                (self.none_lbl if self.cur["amode"] == "none" or not self.cur.get("device") else self.cur["device"]))
        g.addWidget(self.aud, 3, 1, 1, 3)
        v.addLayout(g)
        hl = QLabel(T("web_hint"))
        hl.setWordWrap(True)
        hl.setProperty("kind", "hint")
        v.addWidget(hl)
        row = QHBoxLayout()
        row.addStretch(1)
        row.addWidget(win.ibtn("check", "accent", self.ok, T("btn_apply_close") if item is not None else T("web_add")))
        row.addWidget(win.ibtn("close", "", self.reject, P._ico_split(T("btn_close"))[1]))
        v.addLayout(row)

    def ok(self):
        T = self.win.T
        av = self.aud.currentText()
        amode, dev = ("page", "") if av == self.page_lbl else (("none", "") if av == self.none_lbl else ("device", av))
        cap = P.cap_clean({"kind": "web", "url": self.url.text(), "size": self.size.currentText(), "fps": self.fps.currentText(),
                           "amode": amode, "device": dev, "pid": self.cur.get("pid")})
        if cap is None or not cap["url"]:
            QMessageBox.critical(self, T("web_title"), T("web_bad_url"))
            return
        self.cap, self.nm = cap, self.name.text().strip()[:80]
        self.accept()


class SlideshowDialog(QDialog):
    """Slideshow options (the classic window): images / videos and audio lists, options (duration, transition, shuffle, loops,
    resolution, fit to the music, auto-start) and «Convert and import as MP4»."""
    _open = {}

    @classmethod
    def open_for(cls, win, it):
        d = cls._open.get(it["id"])
        if d is not None:
            d.raise_()
            d.activateWindow()
            return
        d = cls._open[it["id"]] = cls(win, it)
        d.show()

    def __init__(self, win, it):
        super().__init__(win)
        self.win, self.it = win, it
        T = win.T
        cfg = P.ss_clean_cfg(it.get("ss"))
        self.media, self.audio = list(cfg["media"]), list(cfg["audio"])
        self.fx = dict(cfg.get("fx") or {})
        self.durs = {}
        self.setWindowTitle(T("ss_win_title").format(name=it.get("name") or "Slideshow"))
        self.resize(880, 760)
        v = QVBoxLayout(self)
        v.setContentsMargins(10, 10, 10, 10)
        from PySide6.QtWidgets import QListWidget, QGroupBox, QProgressBar
        lists = QHBoxLayout()
        self.lbs = {}
        for key, sec in (("media", "ss_sec_media"), ("audio", "ss_sec_audio")):
            col = QVBoxLayout()
            lb = QLabel(T(sec))
            lb.setStyleSheet("font-weight:bold; font-size:10pt;")
            col.addWidget(lb)
            lw = QListWidget()
            lw.setSelectionMode(QAbstractItemView.ExtendedSelection)
            lw.setDragDropMode(QAbstractItemView.InternalMove)
            lw.model().rowsMoved.connect(lambda *_a, k=key: self.reordered(k))
            if key == "media":                           # right click: the effects of the selected files (rotation, aspect, mirror, size)
                lw.setContextMenuPolicy(Qt.CustomContextMenu)
                lw.customContextMenuRequested.connect(lambda pos, lw=lw: self.fx_menu(lw.viewport().mapToGlobal(pos)))
            col.addWidget(lw, 1)
            self.lbs[key] = lw
            bar = QHBoxLayout()
            if key == "media":
                bar.addWidget(win.ibtn("add_photo_alternate", "", self.add_media, T("ss_add_media")))
                bar.addWidget(win.ibtn("folder_open", "", self.add_folder, T("ss_add_folder")))
                bar.addWidget(win.ibtn("tune", "", lambda: self.ind_editor(), T("ss_ind_editor")))
            else:
                bar.addWidget(win.ibtn("library_music", "", self.add_audio, T("ss_add_audio")))
            bar.addWidget(win.ibtn("delete", "", lambda _=False, k=key: self.remove(k), T("ss_remove")))
            bar.addStretch(1)
            for ic, d in (("arrow_upward", -1), ("arrow_downward", 1)):
                b = win.ibtn(ic, "", lambda _=False, k=key, d=d: self.move(k, d))
                b.setFixedWidth(34)
                bar.addWidget(b)
            col.addLayout(bar)
            lists.addLayout(col, 1)
        v.addLayout(lists, 1)
        box = QGroupBox(T("ss_sec_opts"))
        g = QGridLayout(box)
        self.shuffle = QCheckBox(T("ss_shuffle"))
        self.shuffle.setChecked(cfg["shuffle"])
        g.addWidget(self.shuffle, 0, 0, 1, 2)
        g.addWidget(QLabel(T("ss_res")), 0, 2)
        self.res = QComboBox()
        self.res.setEditable(True)
        out_res = self._out_res()
        self.res.addItems([out_res] + [r for r in P.SS_RESOLUTIONS if r != out_res])
        self.res.setCurrentText(cfg["res"])
        g.addWidget(self.res, 0, 3)

        def field(row, col, key, val):
            g.addWidget(QLabel(T(key)), row, col)
            e = QLineEdit(f"{val:g}")
            e.setFixedWidth(80)
            e.textEdited.connect(lambda _t: self.summary_update())
            g.addWidget(e, row, col + 1)
            return e
        self.e_img = field(1, 0, "ss_img_dur", cfg["img_dur"])
        self.e_fit = field(1, 2, "ss_fit_total", cfg["fit_total"])
        self.audio_min = QLabel("")
        self.audio_min.setProperty("kind", "hint")
        g.addWidget(self.audio_min, 1, 4)
        self.e_tt = field(2, 0, "ss_trans_time", cfg["trans_time"])
        self.fit_audio = QCheckBox(T("ss_fit_audio"))
        self.fit_audio.setChecked(cfg["fit_audio"])
        g.addWidget(self.fit_audio, 2, 2, 1, 2)
        g.addWidget(QLabel(T("ss_trans_type")), 3, 0)
        self.ttype = QComboBox()
        self.ttype.addItems([T("ss_tr_" + k) for k in P.SS_TRANSITIONS])
        self.ttype.setCurrentIndex(P.SS_TRANSITIONS.index(cfg["trans_type"]))
        g.addWidget(self.ttype, 3, 1)
        self.loop_audio = QCheckBox(T("ss_loop_audio"))
        self.loop_audio.setChecked(cfg["loop_audio"])
        g.addWidget(self.loop_audio, 3, 2, 1, 2)
        self.loop = QCheckBox(T("ss_loop"))
        self.loop.setChecked(cfg["loop"])
        g.addWidget(self.loop, 4, 0, 1, 2)
        self.auto = QCheckBox(T("ss_autostart"))
        self.auto.setChecked(cfg["autostart"])
        g.addWidget(self.auto, 4, 2, 1, 2)
        g.setColumnStretch(5, 1)
        for c in (self.shuffle, self.fit_audio, self.loop_audio, self.loop, self.auto):
            c.toggled.connect(lambda _x: self.summary_update())
        v.addWidget(box)
        self.summary = QLabel("")
        self.summary.setProperty("kind", "hint")
        v.addWidget(self.summary)
        self.conv_on = QCheckBox(T("ss_conv"))
        self.conv_on.setChecked(cfg["conv_on"])
        v.addWidget(self.conv_on)
        cbox = QGroupBox(T("ss_conv"))
        cg = QGridLayout(cbox)
        self.cw = {}
        for r_, c_, key, vals, cur in ((0, 0, "ss_conv_vbr", [T("ss_conv_auto"), "1000", "2500", "5000", "8000", "12000", "20000", "50000"],
                                        str(cfg["conv_vbr"]) if cfg["conv_vbr"] else T("ss_conv_auto")),
                                       (0, 2, "ss_conv_fps", ["24", "25", "29.97", "30", "50", "60"], f"{cfg['conv_fps']:g}"),
                                       (1, 0, "ss_conv_abr", ["96", "128", "192", "256", "320"], str(cfg["conv_abr"])),
                                       (1, 2, "ss_conv_asr", ["44100", "48000"], str(cfg["conv_asr"])),
                                       (2, 0, "ss_conv_preset", list(P.SS_PRESETS), cfg["conv_preset"])):
            cg.addWidget(QLabel(T(key)), r_, c_)
            cb = QComboBox()
            cb.setEditable(key != "ss_conv_preset")
            cb.addItems(vals)
            cb.setCurrentText(cur)
            cg.addWidget(cb, r_, c_ + 1)
            self.cw[key] = cb
        self.cbtn = win.ibtn("movie", "", self.convert, T("ss_conv_go"))
        cg.addWidget(self.cbtn, 2, 3, Qt.AlignRight)
        self.cprog = QProgressBar()
        self.cprog.setRange(0, 1000)
        self.cprog.setTextVisible(False)
        cg.addWidget(self.cprog, 3, 0, 1, 4)
        self.ctext = QLabel("")
        self.ctext.setProperty("kind", "hint")
        cg.addWidget(self.ctext, 4, 0, 1, 4)
        v.addWidget(cbox)
        self.conv_on.toggled.connect(lambda on: cbox.setEnabled(on))
        cbox.setEnabled(cfg["conv_on"])
        self.conv_cancel = None
        foot = QHBoxLayout()
        self.status = QLabel("")
        self.status.setProperty("kind", "hint")
        foot.addWidget(self.status, 1)
        foot.addWidget(win.ibtn("check", "accent", self.apply, T("ss_btn_apply")))
        foot.addWidget(win.ibtn("done_all", "", lambda: self.apply() and self.close(), T("ss_apply_close")))
        v.addLayout(foot)
        self.fill()
        self._durs_start()

    def fx_set(self, paths, **kw):
        for pth in paths:
            cur = dict(self.fx.get(pth) or {})
            for k, v in kw.items():
                if v is None:
                    cur.pop(k, None)
                else:
                    cur[k] = v
            c = P.ssfx_clean(cur)
            if c:
                self.fx[pth] = c
            else:
                self.fx.pop(pth, None)
        self.fill()
        ss = self.it.get("ss")
        if ss is not None and self.it in self.win.items:         # live: the outputs follow at once
            self.it["ss"] = dict(ss, fx={k: v for k, v in self.fx.items() if k in ss.get("media", [])})
            for eng, x in self.win._ss_pairs():
                if x is self.it:
                    eng._ss_shown, eng._ss_fx = None, None

    def fx_menu(self, gpos):
        T = self.win.T
        lw = self.lbs["media"]
        idx = sorted({i.row() for i in lw.selectedIndexes()})
        if not idx:
            return
        paths = [self.media[k] for k in idx if k < len(self.media)]
        fxs = [self.fx.get(pth) or {} for pth in paths]
        first = fxs[0]
        m = QMenu(self)

        def ask(title, cur):
            v, ok = QInputDialog.getDouble(self, title, T("ssfx_ask"), cur, -400, 400, 1)
            return v if ok else None

        def chk(menu, text, on, fn):
            a = menu.addAction(text, fn)
            a.setCheckable(True)
            a.setChecked(on)
        sr = m.addMenu(T("ssfx_rot") + (f"  ({first['rot']:g} %)" if first.get("rot") else ""))
        for pct in (0, 12.5, 25, 50, 75, -25):
            chk(sr, f"{pct:g} %  ({pct * 3.6:g}°)", all(abs(f.get("rot", 0) - pct) < 1e-6 for f in fxs), lambda v=pct: self.fx_set(paths, rot=v))
        sr.addSeparator()
        sr.addAction(T("ssfx_rot_custom"), lambda: (lambda v: v is not None and self.fx_set(paths, rot=v))(ask(T("ssfx_rot"), first.get("rot", 0.0))))
        sa = m.addMenu(T("ctx_aspect"))
        for a in P.SSFX_ASPECTS:
            chk(sa, T("ssfx_asp_center" if a == "center" else "asp_" + a), all(f.get("asp", "fit") == a for f in fxs),
                lambda v=a: self.fx_set(paths, asp=v))
        for key, lab in (("fh", "co_flip_h"), ("fv", "co_flip_v")):
            on = all(f.get(key) for f in fxs)
            chk(m, T(lab), on, lambda k=key, v=not on: self.fx_set(paths, **{k: (True if v else None)}))
        ss_ = m.addMenu(T("ssfx_size") + (f"  ({first['size']:g} %)" if "size" in first else ""))
        for pct in (25, 50, 75, 100, 125, 150, 200):
            chk(ss_, f"{pct} %", all(abs(f.get("size", 100) - pct) < 1e-6 for f in fxs), lambda v=pct: self.fx_set(paths, size=v))
        ss_.addSeparator()
        ss_.addAction(T("ssfx_size_custom"), lambda: (lambda v: v is not None and self.fx_set(paths, size=v))(ask(T("ssfx_size"), first.get("size", 100.0))))
        m.addSeparator()
        a = m.addAction(T("ssfx_reset"), lambda: self.fx_set(paths, rot=None, asp=None, fh=None, fv=None, size=None))
        a.setEnabled(any(fxs))
        m.addSeparator()
        m.addAction(T("ss_ind_editor") + "…", lambda k=idx[0]: self.ind_editor(k))
        m.addAction(T("ss_sel_all"), lw.selectAll)
        m.addAction(T("ss_remove_sel").format(n=len(idx)), lambda: self.remove("media"))
        m.exec(gpos)

    def ind_editor(self, k=None):
        if not self.media:
            return
        if k is None:
            sel = sorted({i.row() for i in self.lbs["media"].selectedIndexes()})
            k = sel[0] if sel else 0
        ed = getattr(self, "_ind", None)
        if ed is not None and ed.isVisible():
            ed.go(k)
            ed.raise_()
            return
        self._ind = SsIndEditor(self, k)
        self._ind.show()

    def _out_res(self):
        o = self.win.out_by_num(self.it.get("output"))
        if o is not None:
            W, H = o.out_size()
            return f"{int(W)}x{int(H)}"
        return "1280x720"

    def _durs_start(self):
        ff = find_ffmpeg()
        probe = P.ffprobe_path(ff) if ff else None
        todo = [p for p in set(self.media + self.audio) if p not in self.durs and not P.is_image(p)]
        if not todo or not probe:
            return

        def work():
            for p in todo:
                try:
                    self.durs[p] = P.probe_duration(probe, p, ff)
                except Exception:
                    self.durs[p] = 0.0
            self.win.ui_call.emit(lambda: self.isVisible() and self.fill())
        threading.Thread(target=work, daemon=True).start()

    def fill(self):
        for key, lst in (("media", self.media), ("audio", self.audio)):
            lw = self.lbs[key]
            rows = [x.row() for x in lw.selectedIndexes()]
            lw.blockSignals(True)
            lw.clear()
            for p in lst:
                d = self.durs.get(p)
                kind = "🖼" if P.is_image(p) else ("🎵" if key == "audio" else "🎬")
                fxm = "   ✦" if key == "media" and self.fx.get(p) else ""
                lw.addItem(f"{kind}  {os.path.basename(p)}" + (f"   ({P.fmt_duration(d)})" if d else "") + fxm)
            for r_ in rows:
                if r_ < lw.count():
                    lw.item(r_).setSelected(True)
            lw.blockSignals(False)
        self.summary_update()

    def reordered(self, key):
        lw = self.lbs[key]
        lst = self.media if key == "media" else self.audio
        names = [lw.item(k).text() for k in range(lw.count())]
        old = list(lst)
        new = []
        for n in names:
            p = next((x for x in old if os.path.basename(x) in n), None)
            if p is not None:
                old.remove(p)
                new.append(p)
        lst[:] = new + old
        self.summary_update()

    def num(self, e, d, lo, hi):
        try:
            return min(hi, max(lo, float(e.text().replace(",", "."))))
        except ValueError:
            return d

    def current_cfg(self):
        T = self.win.T
        vbr = self.cw["ss_conv_vbr"].currentText()
        cfg = {"media": list(self.media), "audio": list(self.audio), "shuffle": self.shuffle.isChecked(),
               "img_dur": self.num(self.e_img, 5.0, 0.5, 3600), "trans_time": self.num(self.e_tt, 1.0, 0, 30),
               "trans_type": P.SS_TRANSITIONS[self.ttype.currentIndex()], "fit_total": self.num(self.e_fit, 0.0, 0, 86400),
               "fit_audio": self.fit_audio.isChecked(), "loop_audio": self.loop_audio.isChecked(), "res": self.res.currentText(),
               "loop": self.loop.isChecked(), "autostart": self.auto.isChecked(), "conv_on": self.conv_on.isChecked(),
               "conv_vbr": int(vbr) if vbr.isdigit() and vbr != T("ss_conv_auto") else 0,
               "conv_fps": self.num(self.cw["ss_conv_fps"].lineEdit(), 25.0, 1, 120),
               "conv_abr": int(self.num(self.cw["ss_conv_abr"].lineEdit(), 192, 32, 640)),
               "conv_asr": int(self.num(self.cw["ss_conv_asr"].lineEdit(), 48000, 8000, 192000)),
               "conv_preset": self.cw["ss_conv_preset"].currentText(), "fx": {p: f for p, f in self.fx.items() if p in self.media}}
        return P.ss_clean_cfg(cfg)

    def summary_update(self):
        T = self.win.T
        c = self.current_cfg()
        atotal = sum(self.durs.get(p) or 0.0 for p in c["audio"])
        plan = P.ss_plan(c, self.durs, atotal)
        auto = (c["fit_audio"] and atotal > 0) or c["fit_total"] > 0
        self.e_img.setEnabled(not auto)
        self.audio_min.setText(T("ss_audio_min").format(m=f"{atotal / 60:.1f}") if c["audio"] else "")
        txt = T("ss_summary").format(n=len(c["media"]), img=f"{plan['img_dur']:.2f}", total=P.fmt_duration(plan["total"]))
        if c["audio"]:
            txt += "   ·   " + T("ss_audio_total").format(total=P.fmt_duration(atotal))
        self.summary.setText(txt)

    def add(self, lst, paths):
        for p in paths:
            if p and p not in lst:
                lst.append(p)
        self.fill()
        self._durs_start()

    def add_media(self):
        T = self.win.T
        exts = " ".join("*" + e for e in sorted(P.IMAGE_EXT | P.VIDEO_EXT))
        fs, _ = QFileDialog.getOpenFileNames(self, T("ss_add_media"), "", f"{T('ft_media') if 'ft_media' in P.STR['pt'] else 'Media'} ({exts});;{T('ft_all')} (*.*)")
        self.add(self.media, fs)

    def add_folder(self):
        T = self.win.T
        folder = QFileDialog.getExistingDirectory(self, T("ss_add_folder"))
        if folder:
            self.add(self.media, [os.path.join(folder, n) for n in sorted(os.listdir(folder), key=str.lower)
                                  if os.path.splitext(n)[1].lower() in (P.IMAGE_EXT | P.VIDEO_EXT)])

    def add_audio(self):
        T = self.win.T
        exts = " ".join("*" + e for e in sorted(P.AUDIO_EXT))
        fs, _ = QFileDialog.getOpenFileNames(self, T("ss_add_audio"), "", f"{T('ft_audio_files')} ({exts});;{T('ft_all')} (*.*)")
        self.add(self.audio, fs)

    def remove(self, key):
        lst, lw = (self.media if key == "media" else self.audio), self.lbs[key]
        for r_ in sorted({x.row() for x in lw.selectedIndexes()}, reverse=True):
            if r_ < len(lst):
                del lst[r_]
        self.fill()

    def move(self, key, d):
        lst, lw = (self.media if key == "media" else self.audio), self.lbs[key]
        rows = sorted({x.row() for x in lw.selectedIndexes()})
        if len(rows) != 1:
            return
        r_ = rows[0]
        if 0 <= r_ + d < len(lst):
            lst.insert(r_ + d, lst.pop(r_))
            self.fill()
            lw.clearSelection()
            lw.item(r_ + d).setSelected(True)

    def apply(self):
        T = self.win.T
        c = self.current_cfg()
        if not c["media"]:
            self.status.setText(T("ss_no_media"))
            return False
        self.win.ss_apply(self.it, c)
        self.status.setText(T("ss_applied"))
        return True

    def convert(self):
        T = self.win.T
        if self.conv_cancel is not None:
            self.conv_cancel.set()
            return
        c = self.current_cfg()
        ff = find_ffmpeg()
        if not c["media"]:
            self.ctext.setText(T("ss_no_media"))
            return
        if not ff:
            self.ctext.setText(T("ss_conv_noff"))
            return
        default = re.sub(r'[\\/:*?"<>|]+', "_", self.it.get("name") or "slideshow") + ".mp4"
        dest, _ = QFileDialog.getSaveFileName(self, T("ss_conv"), os.path.join(os.path.dirname(c["media"][0]), default), "MP4 (*.mp4)")
        if not dest:
            return
        if not dest.lower().endswith(".mp4"):
            dest += ".mp4"
        cancel = self.conv_cancel = threading.Event()
        self.cbtn.setText(T("ss_conv_cancel"))
        self.cprog.setValue(0)
        self.ctext.setText(T("ss_conv_prep"))

        def progress(frac, eta):
            def ui():
                if self.isVisible():
                    self.cprog.setValue(int(frac * 1000))
                    self.ctext.setText(f"{frac * 100:.0f} %" + ("  ·  " + T("ss_conv_eta").format(t=P.fmt_duration(eta)) if eta is not None else ""))
            self.win.ui_call.emit(ui)

        def finish(path, err):
            self.conv_cancel = None
            self.cbtn.setText(T("ss_conv_go"))
            if err:
                self.ctext.setText(T("ss_conv_err").format(err=err))
                return
            self.cprog.setValue(1000)
            self.ctext.setText(T("ss_conv_done").format(name=os.path.basename(path)))
            self.win.add_files([path])

        def work():
            try:
                path, err = P.ss_convert(ff, c, dest, progress, cancel), ""
            except Exception as exc:
                path, err = "", str(exc)
                P.diag_log(f"qt slideshow convert failed: {exc}")
            self.win.ui_call.emit(lambda: finish(path, err))
        threading.Thread(target=work, daemon=True, name="slideshow-convert").start()

    def closeEvent(self, e):
        if self.conv_cancel is not None:
            self.conv_cancel.set()
        SlideshowDialog._open.pop(self.it["id"], None)
        super().closeEvent(e)


class SsIndEditor(QDialog):
    """The slideshow's «Individual editor» (the classic window): one file at a time (◀ ▶ / arrow keys), its picture with the
    effects as it will show in the slideshow's frame; rotation, size, aspect, mirrors; reset."""
    SW = 640

    def __init__(self, dlg, k=0):
        super().__init__(dlg)
        self.dlg, self.win = dlg, dlg.win
        T = self.win.T
        self.setWindowTitle(T("ss_ind_editor"))
        self.k, self.lock, self.src = k, False, {}
        lay = QVBoxLayout(self)
        nav = QHBoxLayout()
        self.prev_b = self.win.ibtn(None, "small", lambda: self.go(self.k - 1), "◀")
        self.next_b = self.win.ibtn(None, "small", lambda: self.go(self.k + 1), "▶")
        self.name_l = QLabel("")
        self.name_l.setAlignment(Qt.AlignCenter)
        nav.addWidget(self.prev_b)
        nav.addWidget(self.name_l, 1)
        nav.addWidget(self.next_b)
        lay.addLayout(nav)
        self.scr = QLabel()
        self.scr.setAlignment(Qt.AlignCenter)
        self.scr.setMinimumSize(self.SW + 24, 384)
        self.scr.setStyleSheet(f"background:{P.THEMES[self.win.theme]['PANEL']};")
        lay.addWidget(self.scr)
        g = QGridLayout()
        self.rot = QSlider(Qt.Horizontal)
        self.rot.setRange(-200, 200)                    # (half steps: -100 … 100 %)
        self.size = QSlider(Qt.Horizontal)
        self.size.setRange(5, 400)
        self.rot_l, self.size_l = QLabel(""), QLabel("")
        self.rot_l.setFixedWidth(130)
        g.addWidget(QLabel(T("ssfx_rot")), 0, 0)
        g.addWidget(self.rot, 0, 1)
        g.addWidget(self.rot_l, 0, 2)
        g.addWidget(QLabel(T("ssfx_size")), 1, 0)
        g.addWidget(self.size, 1, 1)
        g.addWidget(self.size_l, 1, 2)
        g.addWidget(QLabel(T("ctx_aspect")), 2, 0)
        self.asp = QComboBox()
        self.asp_keys = list(P.SSFX_ASPECTS)
        self.asp.addItems([T("ssfx_asp_center" if a == "center" else "asp_" + a) for a in self.asp_keys])
        g.addWidget(self.asp, 2, 1)
        fl = QHBoxLayout()
        self.fh, self.fv = QCheckBox(T("co_flip_h")), QCheckBox(T("co_flip_v"))
        fl.addWidget(self.fh)
        fl.addWidget(self.fv)
        fl.addStretch(1)
        g.addLayout(fl, 3, 1)
        g.setColumnStretch(1, 1)
        lay.addLayout(g)
        bot = QHBoxLayout()
        bot.addWidget(self.win.kbtn("ssfx_reset", self.reset, ""))
        bot.addStretch(1)
        bot.addWidget(self.win.kbtn("btn_close", self.close, ""))
        lay.addLayout(bot)
        self._push = QTimer(self)
        self._push.setSingleShot(True)
        self._push.timeout.connect(self.push)
        for w_ in (self.rot, self.size):
            w_.valueChanged.connect(lambda _v: self.changed())
        self.asp.activated.connect(lambda _k: self.changed(now=True))
        for c in (self.fh, self.fv):
            c.toggled.connect(lambda _v: self.changed(now=True))
        self.load()

    def keyPressEvent(self, e):
        if e.key() == Qt.Key_Left and self.k > 0:
            self.go(self.k - 1)
        elif e.key() == Qt.Key_Right and self.k < len(self.dlg.media) - 1:
            self.go(self.k + 1)
        else:
            super().keyPressEvent(e)

    def res(self):
        try:
            rw, rh = (int(v) for v in self.dlg.res.currentText().lower().split("x"))
            return max(16, rw), max(16, rh)
        except ValueError:
            return 1280, 720

    def cur_fx(self):
        return {"rot": self.rot.value() / 2.0, "size": self.size.value(), "fh": True if self.fh.isChecked() else None,
                "fv": True if self.fv.isChecked() else None, "asp": self.asp_keys[self.asp.currentIndex()]}

    def draw(self):
        media = self.dlg.media
        if self.k >= len(media):
            return
        p_ = media[self.k]
        fx = self.cur_fx()
        self.rot_l.setText(f"{fx['rot']:g} %  ({fx['rot'] * 3.6:g}°)")
        self.size_l.setText(f"{fx['size']:g} %")
        rw, rh = self.res()
        sw_, sh_ = (self.SW, max(2, int(self.SW * rh / rw))) if rw >= rh else (max(2, int(360 * rw / rh)), 360)
        src = self.src.get(p_)
        if not src:
            self.scr.setText(self.win.T("wf_reading"))
            return
        try:
            from PIL import Image
            im = P.ssfx_pil(Image.open(src).convert("RGB"), fx, sw_, sh_, ref_w=rw, orig=P.ss_orig_size(p_))
            data = im.tobytes("raw", "RGB")
            qi = QImage(data, im.width, im.height, im.width * 3, QImage.Format_RGB888).copy()
            pm = QPixmap(sw_ + 4, sh_ + 4)
            pm.fill(QColor(P.THEMES[self.win.theme]["MUTED"]))
            pa = QPainter(pm)
            pa.drawImage(2, 2, qi)
            pa.end()
            self.scr.setPixmap(pm)
        except Exception as exc:
            self.scr.setText(str(exc)[:80])

    def changed(self, now=False):
        if self.lock:
            return
        self.draw()
        self._push.start(1 if now else 180)

    def push(self):
        if self.k < len(self.dlg.media):
            fx = self.cur_fx()
            self.dlg.fx_set([self.dlg.media[self.k]], rot=fx["rot"], size=fx["size"], fh=fx["fh"], fv=fx["fv"], asp=fx["asp"])

    def reset(self):
        if self.k < len(self.dlg.media):
            self.dlg.fx_set([self.dlg.media[self.k]], rot=None, asp=None, fh=None, fv=None, size=None)
            self.load()

    def go(self, k):
        self.k = k
        self.load()

    def load(self):
        media = self.dlg.media
        if not media:
            self.close()
            return
        self.k = max(0, min(len(media) - 1, self.k))
        p_ = media[self.k]
        f_ = P.ssfx_clean(self.dlg.fx.get(p_)) or {}
        self.lock = True
        self.rot.setValue(int(round(float(f_.get("rot", 0.0)) * 2)))
        self.size.setValue(int(round(float(f_.get("size", 100.0)))))
        self.fh.setChecked(bool(f_.get("fh")))
        self.fv.setChecked(bool(f_.get("fv")))
        self.asp.setCurrentIndex(self.asp_keys.index(f_.get("asp", "fit")) if f_.get("asp", "fit") in self.asp_keys else 0)
        self.lock = False
        self.name_l.setText(f"{self.k + 1} / {len(media)}   ·   {os.path.basename(p_)}")
        self.prev_b.setEnabled(self.k > 0)
        self.next_b.setEnabled(self.k < len(media) - 1)
        lw = self.dlg.lbs["media"]
        lw.clearSelection()
        if self.k < lw.count():
            lw.item(self.k).setSelected(True)
            lw.scrollToItem(lw.item(self.k))
        ff = find_ffmpeg()
        if p_ not in self.src and ff and os.path.isfile(p_):
            cdir = os.path.join(P.app_data_dir(), "player_cache", "ss_thumbs")

            def work(p_=p_):
                os.makedirs(cdir, exist_ok=True)
                big = P.ss_thumb(ff, p_, cdir, size=(640, 360), pad=False)
                if big:
                    self.src[p_] = big
                    self.win.ui_call.emit(lambda: self.draw() if self.isVisible() else None)
            threading.Thread(target=work, daemon=True).start()
        self.draw()


class SpecialItems:
    """YouTube items (yt-dlp resolves the stream addresses, mpv opens them), Browser items (a web page as a live input) and
    slideshows (the SlideshowRunner's timeline shown on every player that shows the item, its music on a player of its own)."""

    # ---- loading any item on a player
    def load_media(self, eng, it, role="out", loop=False, keep=False, paused=False):
        """A file / YouTube / slideshow item on a player (outputs: role 'out'; preview, monitor, PiP: 'pv')."""
        if it.get("is_slideshow"):
            eng.cur = eng.cur if role == "out" else eng.cur
            self.ss_attach(eng, it)
            return
        if it.get("gdrive") and P.gd_cookie_file():      # (a Google Drive file played from the cloud: the Google cookies go with it)
            try:
                eng.m.cookies = True
                eng.m.cookies_file = P.gd_cookie_file()
            except Exception:
                pass
        try:                                            # the item's hardware decoding (menu «Hardware acceleration»)
            on = it.get("yt_hw", True) if it.get("is_youtube") else it.get("hw", True)
            eng.m.hwdec = "auto-safe" if on else "no"
        except Exception:
            pass
        if it.get("is_youtube"):
            self.yt_load(eng, it, role, loop=loop, keep=keep, paused=paused)
            if role == "out" and it.get("yt_sub"):
                QTimer.singleShot(2500, lambda: self.yt_sub_apply(eng, it) if eng.cur is it else None)
        else:
            eng._yt_tok = None
            eng.play(it.get("path") or "", loop=loop, keep=keep, paused=paused)

    # ---- YouTube
    def yt_load(self, eng, it, role, loop=False, keep=False, paused=False, start=None):
        path = it.get("path") or ""
        fmt = yt_fmt(it, role)
        tok = object()
        eng._yt_tok = tok
        eng.start_synth(lambda n=self.item_name(it): waiting_picture("YouTube…", n), fps=1)
        if not P.YT_DIRECT_PLAY:
            eng.play(path, loop=loop, keep=keep, paused=paused)
            return

        def load(urls, ua):
            if getattr(eng, "_yt_tok", None) is not tok:
                return
            if not urls:                                       # yt-dlp could not: mpv's own loader
                eng.play(path, loop=loop, keep=keep, paused=paused)
                return
            opts = "ytdl=no" + (f",start={start:.3f}" if start else "")
            if ua:
                opts += f",user-agent=%{len(ua.encode('utf-8'))}%{ua}"
            if len(urls) > 1:
                opts += f",audio-file=%{len(urls[1].encode('utf-8'))}%{urls[1]}"
            eng.play(urls[0], loop=loop, keep=keep, paused=paused, opts=opts)
            QTimer.singleShot(9000, lambda: check(urls))

        def check(urls):
            """mpv still idle 9 s after the load: the addresses were refused -> mpv's own loader."""
            if getattr(eng, "_yt_tok", None) is not tok:
                return
            try:
                dead = bool(eng.m.idle_active)
            except Exception:
                return
            if dead:
                YT_CACHE.pop((path, fmt), None)
                P.diag_log(f"qt YouTube {path[-11:]}: the address did not open -> mpv's own loader")
                eng.play(path, loop=loop, keep=keep, paused=paused)

        def work():
            urls, ua = yt_resolve(path, fmt)
            self.ui_call.emit(lambda: load(urls, ua))
        threading.Thread(target=work, daemon=True, name="yt-resolve").start()

    def add_youtube(self, initial=""):
        d = YtDialog(self, initial)
        if d.exec() != QDialog.Accepted:
            return
        res = d.result_value()
        opts = res["opts"]
        if res["mode"] == "playlist":
            first = None
            for e in res["entries"]:
                it = self._yt_item(e["url"], e["title"], opts, e.get("dur") or 0.0)
                first = first or it
            self.status(self.T("st_youtube_ready").format(title=f"{len(res['entries'])} ×"))
            return
        url = res["url"]
        title = res["title"] if res["title"] not in ("", self.T("yt_loading"), self.T("yt_no_title")) else \
            "YouTube · " + (P.yt_video_id(url) or url[-30:])
        it = self._yt_item(url, title, opts, 0.0)
        iid = it["id"]
        self.status(self.T("st_youtube_importing"))

        def work():
            info, err = None, ""
            try:
                _exe, ck, ex = yt_args()
                r = yt_run(["-J", "--no-playlist", "--no-warnings"] + ck + ex + [url])
                if r.returncode == 0 and (r.stdout or "").strip():
                    info = json.loads(r.stdout)
                else:
                    err = ((r.stderr or "").strip().splitlines() or ["yt-dlp failed"])[-1]
            except Exception as exc:
                err = str(exc)

            def fin():
                it2 = self.item_by_id(iid)
                if it2 is None:
                    return
                if info is None:
                    self.status(self.T("st_youtube_err").format(err=err[:90]))
                    return
                it2["name"] = P.clean_text(info.get("title") or "") or it2.get("name")
                it2["dur"] = float(info.get("duration") or 0)
                it2["yt_live"] = P.yt_info_is_live(info)
                it2["ytdl_formats"] = P.App._yt_formats(info)
                self.mark_dirty()
                self.refresh_rows()
                self.status(self.T("st_youtube_ready").format(title=it2["name"][:50]))
            self.ui_call.emit(fin)
        threading.Thread(target=work, daemon=True, name="yt-extract").start()

    def _yt_item(self, url, name, opts, dur):
        it = self._new_item(url, name=str(name)[:200], is_youtube=True, ytdl_format=opts.get("fmt") or "best",
                            yt_hw=bool(opts.get("hw")), yt_audio=bool(opts.get("audio_only")), dur=float(dur or 0))
        return self._add_item(it)

    # ---- Browser (web page) items
    def add_web(self, item=None):
        if not find_ffmpeg():
            QMessageBox.critical(self, self.T("web_title"), self.T("rtmp_no_ffmpeg"))
            return
        if not P.yt_find_browser():
            QMessageBox.critical(self, self.T("web_title"), self.T("web_no_browser"))
            return
        d = WebItemDialog(self, item)
        if d.exec() != QDialog.Accepted:
            return
        if item is None:
            it = self._add_cap(d.cap, d.nm or None)
            if it is not None:
                self.feeds.start(it)
        else:
            item["cap"] = d.cap
            if d.nm:
                item["name"] = d.nm
            self.web_reload(item)
            self.mark_dirty()
            self.refresh_rows()

    def web_show(self, it):
        ls = self.feeds.ls.get(it["id"]) or self.feeds.start(it)
        if ls is not None and hasattr(ls, "show"):
            ls.show()

    def web_reload(self, it):
        ls = self.feeds.ls.pop(it["id"], None)
        if ls is not None:
            try:
                ls.stop()
                ls.join(3.0)
            except Exception:
                pass
        if any(o.eng.cur is it for o in self.outs) or self.pv_item is it:
            self.feeds.start(it)
            self._feed_changed(it["id"])

    # ---- slideshows
    def add_slideshow(self):
        if not find_ffmpeg():
            QMessageBox.critical(self, self.T("btn_slideshow"), self.T("rtmp_no_ffmpeg"))
            return
        used = {it.get("name") for it in self.items}
        n = 1
        while f"Slideshow {n}" in used:
            n += 1
        it = self._new_item("slideshow://pending", name=f"Slideshow {n}", is_slideshow=True)
        o = self.out_by_num(it.get("output"))
        W, H = o.out_size() if o is not None else (1280, 720)
        it["ss"] = dict(P.ss_default_cfg(), res=f"{int(W)}x{int(H)}")
        self._add_item(it)
        SlideshowDialog.open_for(self, it)

    def ss_apply(self, it, cfg):
        it["ss"] = cfg
        ls = self.feeds.ls.pop(it["id"], None)
        if ls is not None:
            try:
                ls.stop()
            except Exception:
                pass
        self._ss_audio_stop(it["id"])
        for eng, it_ in self._ss_pairs():
            if it_ is it:
                self.ss_attach(eng, it)
        self.mark_dirty()
        self.refresh_rows()

    def _ss_pairs(self):
        pairs = [(o.eng, o.eng.cur) for o in self.outs if o.src is None and o.eng.cur is not None]
        for o in self.outs:
            pairs += [(o.eng.pips[n]["eng"], it_) for n, it_ in o.eng.pip_items().items()]
        if self.pv_item is not None and self.stack.currentIndex() == 2:
            pairs.append((self.pv_eng, self.pv_item))
        if getattr(self, "ip_item", None) is not None:
            pairs.append((self.ip_eng, self.ip_item))
        return [(e, i) for e, i in pairs if i is not None and i.get("is_slideshow")]

    def ss_attach(self, eng, it):
        """A slideshow on a player: its runner starts (or is shared), the driver puts the due slide on it."""
        eng._ss_shown = None
        eng._yt_tok = None
        run = self.feeds.ls.get(it["id"]) or self.feeds.start(it)
        if run is None:
            eng.start_synth(lambda n=self.item_name(it): waiting_picture(self.t("feed_none"), n), fps=1)
            return
        if run.state == "live":
            if P.ss_clean_cfg(it.get("ss")).get("autostart", True) or run._want_go:
                if eng is not self.pv_eng and eng is not getattr(self, "ip_eng", None):
                    run.go()
            self._ss_show_first(eng, it, run)
        else:
            eng.start_synth(lambda n=self.item_name(it): waiting_picture(self.t("feed_wait"), n), fps=1)

    def _ss_show_first(self, eng, it, run):
        if not run._want_go:                                   # waiting for a manual start: its first picture
            first = ((it.get("ss") or {}).get("media") or [None])[0]
            if first and P.is_image(first) and os.path.isfile(first):
                self._ss_play(eng, {"path": first, "kind": "image", "solo": True, "start": 0.0}, it)

    def ss_start_now(self, it):
        run = self.feeds.ls.get(it["id"]) or self.feeds.start(it)
        if run is not None:
            run.go()
            for eng, it_ in self._ss_pairs():
                if it_ is it:
                    eng._ss_shown = None

    def _ss_play(self, eng, view, it):
        eng._end_synth()
        eng._end_cd()
        eng._ss_on = True
        cfg = it.get("ss") or {}
        fx = (cfg.get("fx") or {}).get(view["path"])
        try:
            w, h = (int(v) for v in (cfg.get("res") or "1280x720").split("x"))
        except ValueError:
            w, h = 1280, 720
        f = P.ssfx_filters(fx, w, h) if fx else []
        key = tuple(f)
        m = eng.m
        try:
            if getattr(eng, "_ss_fx", None) != key:
                eng._ss_fx = key
                m.command("vf", "remove", "@ssfx")
                if f:
                    m.command("vf", "pre", f"@ssfx:lavfi=[{','.join(f)}]")
        except Exception:
            pass
        try:
            m.aid = "no"
            m.pause = False
            m.loop_file = "inf" if (view.get("solo") and view.get("kind") == "video") else "no"
            m.image_display_duration = "inf"
            m.start = f"{view['start']:.2f}" if view.get("start", 0) > 0 else "none"
            m.end = "none"
            eng.user_stop = True                          # (a slide / transition clip ending is not the item ending)
            m.play(view["path"])
        except Exception as exc:
            P.diag_log(f"qt slideshow show: {exc}")

    def _ss_overlay(self, eng, text):
        try:
            if text:
                eng.m.command("osd-overlay", 2, "ass-events", text, 1280, 720)
            else:
                eng.m.command("osd-overlay", 2, "none", "")
        except Exception:
            pass

    def ss_tick(self):
        now = time.monotonic()
        pairs = self._ss_pairs()
        want_audio = set()
        for eng, it in pairs:
            run = self.feeds.ls.get(it["id"])
            if run is None or run.state != "live" or not isinstance(run, P.SlideshowRunner):
                continue
            if eng is not self.pv_eng and eng is not getattr(self, "ip_eng", None) and run._want_go:
                want_audio.add(it["id"])
            if not run._want_go:
                if getattr(eng, "_ss_shown", None) is None:
                    eng._ss_shown = ("idle",)
                    self._ss_show_first(eng, it, run)
                continue
            view = run.advance(now)
            if view is None:
                continue
            kind = (it.get("ss") or {}).get("trans_type", "fade")
            text = P.App._ss_overlay_text(kind, view["ovl"])
            osig = (kind, text and (view["ovl"][0], int(view["ovl"][1] * 40)))
            ent = getattr(eng, "_ss_shown", None)
            if ent is None or ent[0] != view["token"]:
                self._ss_play(eng, view, it)
                ent = (view["token"], None)
            if ent[1] != osig:
                self._ss_overlay(eng, text)
                ent = (ent[0], osig)
            eng._ss_shown = ent
        for iid in list(self._ss_aud_players()):
            if iid not in want_audio:
                self._ss_audio_stop(iid)
        for iid in want_audio:
            it = self.item_by_id(iid)
            if it is not None:
                self._ss_audio(it)

    def _ss_aud_players(self):
        return self.__dict__.setdefault("_ss_aud", {})

    def _ss_audio_stop(self, iid):
        pl = self._ss_aud_players().pop(iid, None)
        if pl is not None:
            try:
                pl.terminate()
            except Exception:
                pass

    def _ss_audio(self, it):
        """The slideshow's music: one player per slideshow, through the output's device and volume."""
        auds = self._ss_aud_players()
        cur = auds.get(it["id"])
        outs = [o for o in self.outs if o.src is None and o.eng.cur is it]
        try:
            if cur is None:
                files = [p for p in (it.get("ss") or {}).get("audio", []) if os.path.isfile(p)]
                if not files:
                    return
                cur = P.new_mpv(vo="null", vid="no", loop_playlist="inf" if it["ss"].get("loop_audio", True) else "no")
                auds[it["id"]] = cur
                if outs and getattr(outs[0], "audio_dev", None):
                    try:
                        cur.audio_device = outs[0].audio_dev
                    except Exception:
                        pass
                cur.play(files[0])
                for f in files[1:]:
                    cur.command("loadfile", f, "append")
            vol = max([o.vol.value() for o in outs] or [100])
            if getattr(cur, "_mmp_vol", None) != vol:
                cur.volume = vol
                cur._mmp_vol = vol
            mu = bool(self.acts["mute_all"].isChecked() or it.get("mute") or all(o.mute.isChecked() for o in outs) and outs)
            if getattr(cur, "_mmp_mu", None) != mu:
                cur.mute = mu
                cur._mmp_mu = mu
        except Exception as exc:
            P.diag_log(f"qt slideshow audio: {exc}")
            auds.pop(it["id"], None)


# ---------------------------------------------------------------------------------------------------------------- teleprompter
def tp_lines_for(it, rx):
    """The teleprompter text wrapped to the picture's width (measured with the chosen font, cached on the item)."""
    tp = it["cd"]["tp"]
    key = (tp["text"], tp["font"], tp["size"], rx)
    cache = it.get("_tpc")
    if cache and cache[0] == key:
        return cache[1]
    try:
        f = QFont(tp["font"] or "Arial")
        f.setPixelSize(max(1, round(tp["size"])))
        fm = QFontMetricsF(f)
        measure = fm.horizontalAdvance
    except Exception:
        measure = lambda t: len(t) * tp["size"] * 0.55
    lines = P.tp_wrap(tp["text"], rx * 0.92, measure)
    it["_tpc"] = (key, lines)
    return lines


class TpDialog(QDialog):
    """Teleprompter (the classic window): output, the text (in the picture's look), font, size, colours, import a document,
    mirrors, start from the bottom, speed (negative = backwards), automatic / manual scrolling, Play / Stop. The text box follows
    the scroll shown on the output; the mouse wheel changes the speed (automatic) or scrolls (manual)."""
    _open = {}

    @classmethod
    def open_for(cls, win, it):
        d = cls._open.get(it["id"])
        if d is not None:
            d.raise_()
            d.activateWindow()
            return
        d = cls._open[it["id"]] = cls(win, it)
        d.show()

    def __init__(self, win, it):
        super().__init__(win)
        self.win, self.it = win, it
        T = win.T
        tp = self.tp = it["cd"]["tp"]
        self.setWindowTitle(T("tp_title").format(name=it.get("name") or "Teleponto"))
        self.setMinimumSize(520, 560)
        v = QVBoxLayout(self)
        v.setContentsMargins(10, 10, 10, 10)
        g = QGridLayout()
        g.addWidget(QLabel(T("tp_output")), 0, 0)
        self.out_cb = QComboBox()
        self.outs = [o for o in win.outs if o.src is None]
        self.out_cb.addItems([f"{o.num} — {o.name.text()}" for o in self.outs])
        self.out_cb.setCurrentIndex(next((k for k, o in enumerate(self.outs) if o.num == it.get("output")), 0))
        self.out_cb.activated.connect(self.on_out)
        g.addWidget(self.out_cb, 0, 1, 1, 3)
        v.addLayout(g)
        self.TW = 460
        self.txt = QPlainTextEdit()
        self.txt.setPlainText(tp["text"])
        self.txt.textChanged.connect(self.on_text)
        self.txt.wheelEvent = self.on_wheel
        v.addWidget(self.txt, 0, Qt.AlignHCenter)
        g2 = QGridLayout()
        g2.addWidget(QLabel(T("tp_font")), 0, 0)
        from PySide6.QtWidgets import QFontComboBox, QDoubleSpinBox, QColorDialog
        self._QColorDialog = QColorDialog
        self.font_cb = QFontComboBox()
        self.font_cb.setCurrentFont(QFont(tp["font"] or "Arial"))
        self.font_cb.currentFontChanged.connect(lambda _f: self.on_font())
        g2.addWidget(self.font_cb, 0, 1)
        g2.addWidget(QLabel(T("tp_size")), 0, 2, Qt.AlignRight)
        self.size_sp = QDoubleSpinBox()
        self.size_sp.setRange(16, 300)
        self.size_sp.setSingleStep(4)
        self.size_sp.setDecimals(0)
        self.size_sp.setValue(tp["size"])
        self.size_sp.valueChanged.connect(lambda _v: self.on_font())
        g2.addWidget(self.size_sp, 0, 3)
        g2.setColumnStretch(1, 1)
        v.addLayout(g2)
        crow = QHBoxLayout()
        self.sw = {}
        for key, lab in (("color", "tp_color"), ("bg", "tp_bg")):
            crow.addWidget(QLabel(T(lab)))
            b = QPushButton()
            b.setFixedSize(40, 22)
            b.clicked.connect(lambda _=False, k=key: self.pick(k))
            self.sw[key] = b
            crow.addWidget(b)
            crow.addSpacing(10)
        crow.addWidget(win.ibtn("file_open", "", self.import_doc, T("tp_import")))
        crow.addStretch(1)
        v.addLayout(crow)
        frow = QHBoxLayout()
        self.flags = {}
        for key, lab in (("mx", "tp_mx"), ("my", "tp_my"), ("from_bottom", "tp_from_bottom")):
            c = QCheckBox(T(lab))
            c.setChecked(bool(tp[key]))
            c.toggled.connect(lambda on, k=key: (self.tp.__setitem__(k, bool(on)), self.win.tp_redraw(self.it)))
            frow.addWidget(c)
            self.flags[key] = c
        frow.addStretch(1)
        v.addLayout(frow)
        srow = QHBoxLayout()
        srow.addWidget(QLabel(T("tp_speed")))
        self.speed = QSlider(Qt.Horizontal)
        self.speed.setRange(-600, 600)
        self.speed.setValue(int(tp["speed"]))
        self.speed.valueChanged.connect(self.on_speed)
        srow.addWidget(self.speed, 1)
        self.speed_e = QLineEdit(f"{tp['speed']:.0f}")
        self.speed_e.setFixedWidth(60)
        self.speed_e.editingFinished.connect(self.speed_typed)
        srow.addWidget(self.speed_e)
        v.addLayout(srow)
        self.auto = QCheckBox(T("tp_auto"))
        self.auto.setChecked(tp.get("auto", True))
        self.auto.toggled.connect(self.on_auto)
        v.addWidget(self.auto)
        hl = QLabel(T("tp_wheel_hint"))
        hl.setWordWrap(True)
        hl.setProperty("kind", "hint")
        v.addWidget(hl)
        foot = QHBoxLayout()
        foot.addStretch(1)
        foot.addWidget(win.ibtn("play_arrow", "accent", self.do_play, T("tp_play")))
        foot.addWidget(win.ibtn("stop", "", self.do_stop, T("tp_stop")))
        foot.addStretch(1)
        v.addLayout(foot)
        self.shown = None
        self.style_text()
        self.tm = QTimer(self)
        self.tm.timeout.connect(self.follow)
        self.tm.start(50)

    def asp(self):
        rx, ry = self.win.tp_res(self.it)
        return rx / ry

    def style_text(self):
        tp = self.tp
        th = max(60, int(self.TW / self.asp()))
        self.txt.setFixedSize(self.TW, th)
        f = QFont(tp["font"] or "Arial")
        f.setPixelSize(max(6, round(tp["size"] * th / 720)))
        self.txt.setFont(f)
        self.txt.setStyleSheet(f"QPlainTextEdit{{background:{tp['bg']}; color:{tp['color']}; border:1px solid #555;}}")
        for k, b in self.sw.items():
            b.setStyleSheet(f"background:{tp[k]}; border:1px solid #888;")

    def on_text(self):
        self.tp["text"] = self.txt.toPlainText()[:300000]
        self.win.tp_redraw(self.it)
        self.win.mark_dirty()

    def on_out(self, k):
        if 0 <= k < len(self.outs):
            self.it["output"] = self.outs[k].num
            self.win.refresh_rows()
            self.style_text()

    def on_font(self):
        self.tp["font"] = re.sub(r"[{}\\,;]", "", self.font_cb.currentFont().family())[:60] or "Arial"
        self.tp["size"] = max(16.0, min(300.0, float(self.size_sp.value())))
        self.style_text()
        self.win.tp_redraw(self.it)
        self.win.mark_dirty()

    def pick(self, key):
        c = self._QColorDialog.getColor(QColor(self.tp[key]), self)
        if c.isValid():
            self.tp[key] = c.name().upper()
            self.style_text()
            self.win.tp_redraw(self.it)
            self.win.mark_dirty()

    def import_doc(self):
        T = self.win.T
        exts = " ".join("*" + e for e in sorted(P.TP_DOC_EXT))
        pth, _ = QFileDialog.getOpenFileName(self, T("tp_import"), "", f"{T('tp_doc_types')} ({exts});;{T('ft_all')} (*.*)")
        if not pth:
            return
        text, err = P.tp_read_document(pth)
        if err or not text.strip():
            QMessageBox.critical(self, T("tp_import"), T("tp_import_pdf") if err == "pypdf" else
                                 T("tp_import_fail").format(err=err or T("tp_import_empty")))
            return
        if self.txt.toPlainText().strip() and QMessageBox.question(self, T("tp_import"), T("tp_import_replace")) != QMessageBox.Yes:
            self.txt.setPlainText(self.txt.toPlainText() + "\n\n" + text)
        else:
            self.txt.setPlainText(text)
        self.win.status(T("tp_imported").format(name=os.path.basename(pth), n=len(text)))

    def on_speed(self, val):
        self.tp["speed"] = float(val)
        self.speed_e.setText(f"{val:.0f}")

    def speed_typed(self):
        try:
            val = max(-1000.0, min(1000.0, float(self.speed_e.text().replace(",", "."))))
        except ValueError:
            return
        self.tp["speed"] = val
        self.speed.blockSignals(True)
        self.speed.setValue(int(max(-600, min(600, val))))
        self.speed.blockSignals(False)

    def on_auto(self, on):
        self.tp["auto"] = bool(on)
        if on and self.tp["running"]:
            self.tp["last"] = time.monotonic()

    def on_wheel(self, e):
        notches = e.angleDelta().y() / 120.0
        self.win.tp_wheel(self.it, notches)
        self.speed.blockSignals(True)
        self.speed.setValue(int(max(-600, min(600, self.tp["speed"]))))
        self.speed.blockSignals(False)
        self.speed_e.setText(f"{self.tp['speed']:.0f}")
        e.accept()

    def keyPressEvent(self, e):
        if not self.tp.get("auto", True):
            n = {Qt.Key_Up: 1, Qt.Key_Down: -1, Qt.Key_PageUp: 3, Qt.Key_PageDown: -3}.get(e.key())
            if n is not None:
                self.win.tp_wheel(self.it, n)
                return
        super().keyPressEvent(e)

    def follow(self):
        tp = self.tp
        if self.shown == tp["off"] and not tp["running"]:
            return
        self.shown = tp["off"]
        th = max(60, int(self.TW / self.asp()))
        px = max(0.0, tp["off"] - (720 if tp["from_bottom"] else 0)) * th / 720.0
        sb = self.txt.verticalScrollBar()
        doc_h = self.txt.document().size().height() * QFontMetricsF(self.txt.font()).lineSpacing()
        if sb.maximum() > 0 and doc_h > 0:
            sb.setValue(int(min(sb.maximum(), sb.maximum() * px / max(1.0, doc_h - th))))
        else:
            sb.setValue(0)

    def do_play(self):
        self.on_out(self.out_cb.currentIndex())
        self.win.play_item(self.it)
        self.shown = None
        if not self.tp["running"] and self.win.tp_players(self.it):
            self.win.tp_start(self.it)

    def do_stop(self):
        self.win.tp_stop(self.it)
        o = self.win.out_by_num(self.it.get("output"))
        if o is not None and o.eng.cur is self.it:
            self.win.stop_output(o)

    def closeEvent(self, e):
        self.tm.stop()
        TpDialog._open.pop(self.it["id"], None)
        super().closeEvent(e)


class Teleprompter:
    def add_teleprompter(self, *_a, open_win=True):
        cd = P.cd_default()
        cd.update(auto_start=False, tp=P.tp_default())
        base = self.T("tp_default_name")
        used = {it.get("name") for it in self.items}
        n = 1
        while f"{base} {n}" in used:
            n += 1
        it = self._new_item("countdown://pending", is_countdown=True, cd=cd, name=f"{base} {n}")
        it["path"] = "countdown://" + it["id"]
        self._add_item(it)
        if open_win:
            TpDialog.open_for(self, it)
        return it

    def tp_res(self, it):
        """Script resolution of the teleprompter picture: 720 lines high, width from the aspect of the item's output."""
        o = self.out_by_num(it.get("output"))
        W, H = o.out_size() if o is not None else (1280, 720)
        asp = W / max(1, H)
        return max(160, int(round(720 * asp / 2.0)) * 2), 720

    def tp_players(self, it):
        res = [o.eng for o in self.outs if o.src is None and o.eng.cur is it]
        if self.pv_item is it and self.stack.currentIndex() == 2:
            res.append(self.pv_eng)
        for o in self.outs:
            res += [o.eng.pips[n]["eng"] for n, x in o.eng.pip_items().items() if x is it]
        return res

    def tp_redraw(self, it):
        for e in self.tp_players(it):
            e._cd_last = None
            e._cd_tick()

    def tp_start(self, it):
        tp = it["cd"]["tp"]
        tp["off"], tp["running"], tp["last"] = 0.0, True, time.monotonic()
        self.refresh_rows()
        self.tp_redraw(it)

    def tp_stop(self, it):
        tp = it["cd"]["tp"]
        tp["running"], tp["off"] = False, 0.0
        self.refresh_rows()
        self.tp_redraw(it)

    def tp_tick(self):
        now = time.monotonic()
        for it in self.items:
            cd = it.get("cd")
            tp = cd.get("tp") if (it.get("is_countdown") and cd) else None
            if tp is None or not tp["running"]:
                continue
            if not self.tp_players(it):
                tp["running"] = False
                self.refresh_rows()
                continue
            dt, tp["last"] = min(0.25, now - tp["last"]), now
            if not tp.get("auto", True):
                continue
            tp["off"] = max(0.0, tp["off"] + tp["speed"] * dt)
            rx, ry = self.tp_res(it)
            if tp["speed"] > 0 and tp["off"] >= P.tp_end(tp, len(tp_lines_for(it, rx)), ry):
                tp["running"] = False
                self.refresh_rows()
            self.tp_redraw(it)

    def tp_wheel(self, it, notches):
        tp = it["cd"]["tp"]
        if tp.get("auto", True):
            tp["speed"] = max(-1000.0, min(1000.0, tp["speed"] - 10.0 * notches))
            return
        rx, ry = self.tp_res(it)
        end = P.tp_end(tp, len(tp_lines_for(it, rx)), ry)
        tp["off"] = max(0.0, min(end, tp["off"] - notches * P.tp_line_h(tp) * 3))
        self.tp_redraw(it)


# ---------------------------------------------------------------------------------------------------------------- Output Composto
CO_VS = """
attribute highp vec4 pos;
attribute highp vec2 tc;
attribute highp vec2 uv;
varying highp vec2 v_tc;
varying highp vec2 v_uv;
void main() { gl_Position = pos; v_tc = tc; v_uv = uv; }
"""
CO_FS = """
uniform sampler2D tex;
uniform highp vec4 blend;
uniform highp float alpha;
varying highp vec2 v_tc;
varying highp vec2 v_uv;
highp float ramp(highp float c, highp float s) { return s <= 0.0 ? 1.0 : (1.0 - cos(3.14159265 * clamp(c / s, 0.0, 1.0))) / 2.0; }
void main() {
    highp float a = ramp(v_uv.x, blend.x) * ramp(1.0 - v_uv.x, blend.z) * ramp(v_uv.y, blend.y) * ramp(1.0 - v_uv.y, blend.w);
    gl_FragColor = vec4(texture2D(tex, v_tc).rgb, a * alpha);
}
"""


def homography(src, dst):
    """3x3 matrix mapping 4 points src -> dst (lists of (x, y))."""
    A, b = [], []
    for (x, y), (u, v) in zip(src, dst):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y])
        b.append(u)
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y])
        b.append(v)
    try:
        h = np.linalg.solve(np.array(A, dtype=float), np.array(b, dtype=float))
    except Exception:
        return None
    return np.array([[h[0], h[1], h[2]], [h[3], h[4], h[5]], [h[6], h[7], 1.0]])


class CoState:
    """The composite canvas (the classic interface's data): screens (geometry, ticked, place on the layout, rotation, scale) and slices
    (output / input, place as fractions of the canvas, crop, rotation, mirror, fit, edge blend, corner pin)."""

    def __init__(self):
        self.scr, self.tiles, self.uid = [], [], 0
        self.ox = self.oy = 0
        self.cw, self.ch = 1920, 1080
        self.on = False
        self.out_num, self.out_res_auto = None, None

    def sync_screens(self):
        have = {tuple(s["geo"]) for s in self.scr}
        for sc in QGuiApplication.screens():
            g = tuple(qt_screen_geo(sc))
            if g not in have:
                have.add(g)
                self.scr.append({"geo": g, "on": False, "px": float(g[0]), "py": float(g[1]), "rot": 0, "k": [1.0, 1.0], "lock": True})
        self.recalc()

    def present(self):
        return {tuple(qt_screen_geo(sc)) for sc in QGuiApplication.screens()}

    def active(self):
        pres = self.present()
        return [s for s in self.scr if s["on"] and tuple(s["geo"]) in pres]

    def recalc(self):
        act = self.active()
        if act:
            boxes = [P.co_scr_box(s) for s in act]
            x0, y0 = min(b[0] for b in boxes), min(b[1] for b in boxes)
            x1, y1 = max(b[0] + b[2] for b in boxes), max(b[1] + b[3] for b in boxes)
            self.ox, self.oy = int(round(x0)), int(round(y0))
            self.cw, self.ch = max(2, int(round(x1 - x0))), max(2, int(round(y1 - y0)))
        else:
            self.ox, self.oy, self.cw, self.ch = 0, 0, 1920, 1080

    def relayout(self, fn):
        """fn changes the screens: every slice keeps its place on the layout (not on the resized canvas)."""
        had = bool(self.active())
        ox, oy, cw, ch = self.ox, self.oy, self.cw, self.ch
        boxes = [(t, ox + t["x"] * cw, oy + t["y"] * ch, t["w"] * cw, t["h"] * ch) for t in self.tiles]
        fn()
        self.recalc()
        if had and self.active():
            for t, X, Y, W, H in boxes:
                t["w"], t["h"] = max(0.02, min(1.0, W / self.cw)), max(0.02, min(1.0, H / self.ch))
                t["x"] = max(0.0, min(1 - t["w"], (X - self.ox) / self.cw))
                t["y"] = max(0.0, min(1 - t["h"], (Y - self.oy) / self.ch))

    def add_tile(self, kind, ref, box=None):
        self.uid += 1
        w = 0.3
        h = min(0.9, w * (self.cw / self.ch) * 9 / 16)
        x, y, w, h = box if box else (0.5 - w / 2, 0.5 - h / 2, w, h)
        t = {"uid": self.uid, "kind": kind, "ref": ref, "x": x, "y": y, "w": w, "h": h, "crop": [0.0] * 4, "rot": 0,
             "fx": False, "fy": False, "pin": None, "blend": [0.0] * 4, "aspect": "fit", "keep_ar": False}
        self.tiles.append(t)
        return t

    def to_data(self, items):
        idx = {it["id"]: k for k, it in enumerate(items)}
        tiles = []
        for t in self.tiles:
            ref = t["ref"] if t["kind"] == "out" else idx.get(t["ref"])
            if ref is None:
                continue
            tiles.append({"kind": t["kind"], "ref": ref, **{k: round(t[k], 5) for k in ("x", "y", "w", "h")},
                          "crop": [round(v, 4) for v in t["crop"]], "rot": t["rot"], "fx": t["fx"], "fy": t["fy"],
                          "pin": [round(v, 4) for v in t["pin"]] if t["pin"] else None,
                          "blend": [round(v, 4) for v in t["blend"]], "aspect": t["aspect"], "keep_ar": bool(t.get("keep_ar"))})
        return {"screens": [{"geo": list(s["geo"]), "on": bool(s["on"]), "x": round(s["px"]), "y": round(s["py"]), "rot": s["rot"],
                             "k": [round(v, 5) for v in P.co_scr_k(s)], "lock": s.get("lock", True) is not False} for s in self.scr],
                "tiles": tiles, "out_num": self.out_num, "out_res_auto": self.out_res_auto}

    def load(self, raw, items):
        self.scr, self.tiles = [], []

        def num(v, d, lo, hi):
            return float(max(lo, min(hi, v))) if isinstance(v, (int, float)) and not isinstance(v, bool) and v == v else d

        def isgeo(g):
            return isinstance(g, (list, tuple)) and len(g) == 4 and all(isinstance(v, int) and not isinstance(v, bool) for v in g)
        if isinstance(raw, dict):
            self.out_num = raw.get("out_num") if isinstance(raw.get("out_num"), int) and not isinstance(raw.get("out_num"), bool) else None
            self.out_res_auto = raw["out_res_auto"][:20] if isinstance(raw.get("out_res_auto"), str) else None
            for r in raw.get("screens") or []:
                if isinstance(r, dict) and isgeo(r.get("geo")) and not any(tuple(r["geo"]) == tuple(s["geo"]) for s in self.scr):
                    self.scr.append({"geo": tuple(r["geo"]), "on": r.get("on") is True,
                                     "px": num(r.get("x"), r["geo"][0], -100000, 100000), "py": num(r.get("y"), r["geo"][1], -100000, 100000),
                                     "rot": r.get("rot") if r.get("rot") in (0, 90, 180, 270) else 0,
                                     "k": ([num(v, 1.0, 0.05, 20.0) for v in r["k"][:2]] if isinstance(r.get("k"), list) and len(r["k"]) == 2
                                           else [1.0, 1.0]), "lock": r.get("lock") is not False})
            for r in raw.get("tiles") or []:
                if not isinstance(r, dict) or r.get("kind") not in ("out", "in") or not isinstance(r.get("ref"), int):
                    continue
                if r["kind"] == "in":
                    if not (0 <= r["ref"] < len(items)):
                        continue
                    ref = items[r["ref"]]["id"]
                else:
                    ref = r["ref"]
                crop, blend, pin = r.get("crop"), r.get("blend"), r.get("pin")
                t = self.add_tile(r["kind"], ref, (num(r.get("x"), 0.0, 0.0, 1.0), num(r.get("y"), 0.0, 0.0, 1.0),
                                                   max(0.03, num(r.get("w"), 0.3, 0.0, 1.0)), max(0.03, num(r.get("h"), 0.3, 0.0, 1.0))))
                t.update({"crop": [num(v, 0.0, 0.0, 0.9) for v in crop[:4]] if isinstance(crop, list) and len(crop) == 4 else [0.0] * 4,
                          "blend": [num(v, 0.0, 0.0, 0.5) for v in blend[:4]] if isinstance(blend, list) and len(blend) == 4 else [0.0] * 4,
                          "rot": r.get("rot") if r.get("rot") in (0, 90, 180, 270) else 0, "fx": bool(r.get("fx")), "fy": bool(r.get("fy")),
                          "pin": [num(v, 0.0, 0.0, 1.0) for v in pin[:8]] if isinstance(pin, list) and len(pin) == 8 else None,
                          "aspect": r.get("aspect") if r.get("aspect") in ("fit", "stretch", "fill") else "fit",
                          "keep_ar": r.get("keep_ar") is True})
        self.sync_screens()


class CoScreen(QOpenGLWidget):
    """One screen of the composite output (full screen, no frame): the part of the canvas that falls on it, every slice drawn with
    its crop / rotation / mirror / fit, corner pin (perspective) and soft edge blend - the same picture as the classic interface."""

    def __init__(self, win, s):
        super().__init__(None, Qt.Window | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.win, self.s = win, s
        self.prog = None
        self.setCursor(Qt.BlankCursor)
        self.setAttribute(Qt.WA_DeleteOnClose)
        g = s["geo"]
        sc = next((x for x in QGuiApplication.screens() if tuple(qt_screen_geo(x)) == tuple(g)), None)
        if sc is not None:
            self.setScreen(sc)
            self.setGeometry(sc.geometry())

    def initializeGL(self):
        from PySide6.QtOpenGL import QOpenGLShaderProgram, QOpenGLShader
        self.prog = QOpenGLShaderProgram(self)
        self.prog.addShaderFromSourceCode(QOpenGLShader.Vertex, CO_VS)
        self.prog.addShaderFromSourceCode(QOpenGLShader.Fragment, CO_FS)
        self.prog.bindAttributeLocation("pos", 0)
        self.prog.bindAttributeLocation("tc", 1)
        self.prog.bindAttributeLocation("uv", 2)
        if not self.prog.link():
            P.diag_log(f"qt composite shader: {self.prog.log()}")

    def mouseDoubleClickEvent(self, e):
        self.win.co_stop()

    def keyPressEvent(self, e):
        if e.key() == Qt.Key_Escape:
            self.win.co_stop()

    def paintGL(self):
        f = self.context().functions()
        f.glClearColor(0, 0, 0, 1)
        f.glClear(0x4000)
        if self.win.acts["blackout"].isChecked() or self.prog is None or not self.prog.isLinked() or np is None:
            return
        dpr = self.devicePixelRatio()
        W, H = self.width() * dpr, self.height() * dpr
        co = self.win.co
        s = self.s
        bx, by, bw, bh = P.co_scr_box(s)
        rot = s.get("rot", 0)
        pw, ph = (W, H) if rot in (0, 180) else (H, W)       # the picture (before the screen's rotation)

        def to_ndc(X, Y):
            lx, ly = (X - bx) / bw * pw, (Y - by) / bh * ph
            if rot == 90:
                px_, py_ = ph - ly, lx
            elif rot == 180:
                px_, py_ = pw - lx, ph - ly
            elif rot == 270:
                px_, py_ = ly, pw - lx
            else:
                px_, py_ = lx, ly
            return 2.0 * px_ / W - 1.0, 1.0 - 2.0 * py_ / H
        f.glEnable(0x0BE2)
        f.glBlendFunc(0x0302, 0x0303)
        self.prog.bind()
        self.prog.setUniformValue1i("tex", 0)
        for t in co.tiles:
            eng = self.win.co_engine(t)
            if eng is None:
                continue
            tex = eng.texture()
            if tex is None or eng.opacity <= 0.001:
                continue
            tx, ty, TW, TH = co.ox + t["x"] * co.cw, co.oy + t["y"] * co.ch, t["w"] * co.cw, t["h"] * co.ch
            if tx > bx + bw or ty > by + bh or tx + TW < bx or ty + TH < by:
                continue
            tid, sw, sh = tex
            l, tp, r, b = [min(0.9, max(0.0, float(v))) for v in t["crop"]]
            s0, t0, s1, t1 = l, tp, 1 - r, 1 - b                 # the source part (texture coords, top-down)
            cw_src, ch_src = sw * (s1 - s0), sh * (t1 - t0)
            if t["rot"] in (90, 270):
                cw_src, ch_src = ch_src, cw_src
            asp = t["aspect"]
            u0, v0, u1, v1 = 0.0, 0.0, 1.0, 1.0                 # the content in the tile (fractions)
            if asp == "fit" and cw_src > 0 and ch_src > 0:
                k = min(TW / cw_src, TH / ch_src)
                fw, fh = cw_src * k / TW, ch_src * k / TH
                u0, v0, u1, v1 = (1 - fw) / 2, (1 - fh) / 2, (1 + fw) / 2, (1 + fh) / 2
            elif asp == "fill" and cw_src > 0 and ch_src > 0:  # (the source is cut more so it fills the tile exactly)
                k = max(TW / cw_src, TH / ch_src)
                kx, ky = (TW / k) / cw_src, (TH / k) / ch_src  # kept part of the (rotated) content
                if t["rot"] in (90, 270):
                    kx, ky = ky, kx
                ds, dt = (s1 - s0) * (1 - kx) / 2, (t1 - t0) * (1 - ky) / 2
                s0, s1, t0, t1 = s0 + ds, s1 - ds, t0 + dt, t1 - dt
            # texture corners as shown: TL TR BL BR after rotation (clockwise) and mirrors
            src = [(s0, t0), (s1, t0), (s0, t1), (s1, t1)]
            if t["rot"] == 90:
                src = [src[2], src[0], src[3], src[1]]
            elif t["rot"] == 180:
                src = [src[3], src[2], src[1], src[0]]
            elif t["rot"] == 270:
                src = [src[1], src[3], src[0], src[2]]
            if t["fx"]:
                src = [src[1], src[0], src[3], src[2]]
            if t["fy"]:
                src = [src[2], src[3], src[0], src[1]]
            pin = t.get("pin")
            Hp = homography([(0, 0), (1, 0), (0, 1), (1, 1)], [(pin[0], pin[1]), (pin[2], pin[3]), (pin[4], pin[5]), (pin[6], pin[7])]) \
                if pin else None
            Hn = homography([(0, 0), (1, 0), (0, 1), (1, 1)], [to_ndc(tx, ty), to_ndc(tx + TW, ty), to_ndc(tx, ty + TH),
                                                               to_ndc(tx + TW, ty + TH)])
            if Hn is None:
                continue
            Hm = Hn @ Hp if Hp is not None else Hn
            corners = [(u0, v0), (u1, v0), (u0, v1), (u1, v1)]
            bl = [min(0.5, max(0.0, float(x_))) for x_ in t["blend"]]
            if not self._quad(f, Hm, tid, corners, src, bl, eng.opacity * eng.item_alpha):
                break
            if t["kind"] == "out" and t["rot"] == 0 and not t["fx"] and not t["fy"]:
                # the output's PiP layers, in their places on its picture (cut / fitted / pinned with it)
                for n in sorted(eng.pips):
                    pp = eng.pips[n]
                    pt = pp["eng"].texture() if pp["item"] is not None else None
                    if pt is None or pp["eng"].opacity <= 0.001:
                        continue
                    x, y, rw, rh = pp["rect"]
                    k = min(rw * sw / pt[1], rh * sh / pt[2])
                    fw, fh = pt[1] * k / sw, pt[2] * k / sh
                    fx0, fy0 = x + (rw - fw) / 2, y + (rh - fh) / 2
                    U = lambda fxv: u0 + (fxv - s0) / max(1e-6, s1 - s0) * (u1 - u0)
                    V = lambda fyv: v0 + (fyv - t0) / max(1e-6, t1 - t0) * (v1 - v0)
                    pc = [(U(fx0), V(fy0)), (U(fx0 + fw), V(fy0)), (U(fx0), V(fy0 + fh)), (U(fx0 + fw), V(fy0 + fh))]
                    self._quad(f, Hm, pt[0], pc, [(0, 0), (1, 0), (0, 1), (1, 1)], bl, pp["eng"].opacity * pp["eng"].item_alpha)
        self.prog.release()
        f.glDisable(0x0BE2)

    def _gl(self):
        try:
            from OpenGL import GL
            return GL
        except Exception:
            return None

    def _quad(self, f, Hm, tid, corners, src, bl, alpha):
        """One textured quad: corners in the slice's own space (0..1, mapped by Hm, perspective-correct), with the edge blend."""
        gl = self._gl()
        if gl is None:
            return False
        verts = []
        for (u, v), (ts, tt) in zip(corners, src):
            X, Y, Wc = Hm @ np.array([u, v, 1.0])
            verts.append((X, Y, 0.0, Wc, ts, tt, u, v))
        buf = np.array(verts, dtype=np.float32).tobytes()
        self.prog.setUniformValue("blend", QVector4D(bl[0], bl[1], bl[2], bl[3]))
        self.prog.setUniformValue1f("alpha", float(max(0.0, min(1.0, alpha))))
        f.glActiveTexture(0x84C0)
        f.glBindTexture(0x0DE1, tid)
        for loc, n_, off in ((0, 4, 0), (1, 2, 16), (2, 2, 24)):
            gl.glEnableVertexAttribArray(loc)
            gl.glVertexAttribPointer(loc, n_, gl.GL_FLOAT, gl.GL_FALSE, 32, ctypes_ptr(buf, off))
        gl.glDrawArrays(gl.GL_TRIANGLE_STRIP, 0, 4)
        for loc in (0, 1, 2):
            gl.glDisableVertexAttribArray(loc)
        return True


def ctypes_ptr(buf, off):
    import ctypes
    if not hasattr(ctypes_ptr, "keep"):
        ctypes_ptr.keep = []
    b = ctypes.create_string_buffer(buf[off:], len(buf) - off) if off else ctypes.create_string_buffer(buf, len(buf))
    ctypes_ptr.keep = [b] + ctypes_ptr.keep[:8]
    return b


class CoCanvas(QWidget):
    """The composite editor's canvas: the screens (where they are and how big) and the slices, to place by dragging. Corners resize,
    Ctrl + corner = corner pin; wheel = zoom; middle button / Shift + drag = move the view; arrows = 1 px (Shift: 10)."""

    def __init__(self, dlg):
        super().__init__()
        self.dlg = dlg
        self.setMinimumSize(520, 360)
        self.setMouseTracking(True)
        self.setFocusPolicy(Qt.StrongFocus)
        self.zoom, self.pan = 1.0, QPointF(0, 0)
        self.drag = None
        self.setAcceptDrops(True)

    def dragEnterEvent(self, e):
        if e.source() in self.dlg.lists.values():
            e.acceptProposedAction()

    def dragMoveEvent(self, e):
        e.acceptProposedAction()

    def dropEvent(self, e):
        kind = next((k for k, lw in self.dlg.lists.items() if lw is e.source()), None)
        if kind is None:
            return
        sc, ox, oy = self.view()
        co = self.dlg.win.co
        X, Y = (e.position().x() - ox) / sc, (e.position().y() - oy) / sc
        self.dlg.add_from(kind, ((X - co.ox) / co.cw, (Y - co.oy) / co.ch))
        e.acceptProposedAction()

    # layout px <-> widget px
    def view(self):
        co = self.dlg.win.co
        boxes = [P.co_scr_box(s) for s in co.scr if tuple(s["geo"]) in co.present()]
        boxes.append((co.ox, co.oy, co.cw, co.ch))
        x0, y0 = min(b[0] for b in boxes), min(b[1] for b in boxes)
        x1, y1 = max(b[0] + b[2] for b in boxes), max(b[1] + b[3] for b in boxes)
        sc = min((self.width() - 40) / max(1, x1 - x0), (self.height() - 40) / max(1, y1 - y0)) * self.zoom
        ox = (self.width() - (x1 - x0) * sc) / 2 - x0 * sc + self.pan.x()
        oy = (self.height() - (y1 - y0) * sc) / 2 - y0 * sc + self.pan.y()
        return sc, ox, oy

    def L2W(self, X, Y):
        sc, ox, oy = self.view()
        return QPointF(ox + X * sc, oy + Y * sc)

    def tile_rect(self, t):
        co = self.dlg.win.co
        a = self.L2W(co.ox + t["x"] * co.cw, co.oy + t["y"] * co.ch)
        b = self.L2W(co.ox + (t["x"] + t["w"]) * co.cw, co.oy + (t["y"] + t["h"]) * co.ch)
        return QRectF(a, b)

    def tile_quad(self, t):
        r = self.tile_rect(t)
        pin = t.get("pin") or [0, 0, 1, 0, 0, 1, 1, 1]
        return [QPointF(r.x() + pin[2 * k] * r.width(), r.y() + pin[2 * k + 1] * r.height()) for k in range(4)]

    def scr_rect(self, s):
        x, y, w, h = P.co_scr_box(s)
        return QRectF(self.L2W(x, y), self.L2W(x + w, y + h))

    def paintEvent(self, e):
        win = self.dlg.win
        co = win.co
        th = P.THEMES[win.theme]
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.fillRect(self.rect(), QColor("#050505"))
        f = QFont(P.UI_FONT)
        f.setPointSize(8)
        p.setFont(f)
        pres = co.present()
        for k, s in enumerate(co.scr):
            if tuple(s["geo"]) not in pres:
                continue
            r = self.scr_rect(s)
            sel = self.dlg.sel == ("s", id(s))
            p.setPen(QPen(QColor(th["ACCENT"] if sel else ("#5a6270" if s["on"] else "#33373d")), 2 if sel else 1,
                          Qt.SolidLine if s["on"] else Qt.DashLine))
            p.setBrush(QColor(24, 28, 34) if s["on"] else QColor(12, 12, 14))
            p.drawRect(r)
            p.setPen(QColor("#8a93a0"))
            p.drawText(r.adjusted(6, 4, -4, -4), Qt.AlignLeft | Qt.AlignTop,
                       f"{self.dlg.scr_label(s)}" + (f"  ↻{s['rot']}°" if s.get("rot") else ""))
        if co.active():
            p.setPen(QPen(QColor(th["ACCENT"]), 1, Qt.DotLine))
            p.setBrush(Qt.NoBrush)
            p.drawRect(QRectF(self.L2W(co.ox, co.oy), self.L2W(co.ox + co.cw, co.oy + co.ch)))
        from PySide6.QtGui import QPolygonF
        for t in co.tiles:
            q = self.tile_quad(t)
            poly = QPolygonF([q[0], q[1], q[3], q[2]])
            col = QColor(self.dlg.tile_color(t))
            col.setAlpha(110)
            sel = self.dlg.sel == ("t", t["uid"])
            p.setBrush(col)
            p.setPen(QPen(QColor("white" if sel else "#cfd3d8"), 2 if sel else 1))
            p.drawPolygon(poly)
            p.setPen(QColor("white"))
            p.drawText(self.tile_rect(t).adjusted(6, 4, -4, -4), Qt.AlignLeft | Qt.AlignTop, self.dlg.tile_label(t))
            if sel:
                p.setBrush(QColor("white"))
                for pt in q:
                    p.drawRect(QRectF(pt.x() - 4, pt.y() - 4, 8, 8))
        p.end()

    def hits(self, pos):
        co = self.dlg.win.co
        res = [("t", t) for t in reversed(co.tiles) if self.tile_rect(t).contains(pos)]
        res += [("s", s) for s in reversed(co.scr) if tuple(s["geo"]) in co.present() and self.scr_rect(s).contains(pos)]
        return res

    def mousePressEvent(self, e):
        pos = e.position()
        self.setFocus()
        if e.button() == Qt.MiddleButton or (e.button() == Qt.LeftButton and e.modifiers() & Qt.ShiftModifier):
            self.drag = {"mode": "pan", "p": pos, "pan": QPointF(self.pan)}
            return
        if e.button() == Qt.RightButton:
            self.context(pos, e.globalPosition().toPoint())
            return
        t = self.dlg.sel_tile()
        if t is not None:                                  # a corner of the selected slice: resize / corner pin (Ctrl)
            for k, pt in enumerate(self.tile_quad(t)):
                if abs(pos.x() - pt.x()) <= 8 and abs(pos.y() - pt.y()) <= 8:
                    if e.modifiers() & Qt.ControlModifier or t.get("pin"):
                        self.drag = {"mode": "pin", "t": t, "k": k}
                    else:
                        self.drag = {"mode": "size", "t": t, "k": k, "p": pos, "o": (t["x"], t["y"], t["w"], t["h"])}
                    return
        cur_ = self.dlg.sel
        if cur_ is not None and cur_[0] == "s":            # a corner of the selected screen: its size on the canvas
            s_ = next((x for x in self.dlg.win.co.scr if id(x) == cur_[1]), None)
            if s_ is not None and not (s_.get("lock", True) and s_["on"]):
                r_ = self.scr_rect(s_)
                for k, pt in enumerate((r_.topLeft(), r_.topRight(), r_.bottomLeft(), r_.bottomRight())):
                    if abs(pos.x() - pt.x()) <= 8 and abs(pos.y() - pt.y()) <= 8:
                        self.drag = {"mode": "ssize", "s": s_, "k": k, "p": pos, "o": (s_["px"], s_["py"]) + tuple(P.co_scr_k(s_))}
                        return
        hs = self.hits(pos)
        if not hs:
            self.dlg.select(None)
            return
        pick = hs[0]
        cur = self.dlg.sel
        ids = [("t", h[1]["uid"]) if h[0] == "t" else ("s", id(h[1])) for h in hs]
        if cur in ids and getattr(self, "_last_click", None) == (round(pos.x()), round(pos.y())):
            pick = hs[(ids.index(cur) + 1) % len(hs)]      # (clicked again on the same place: the one below)
        self._last_click = (round(pos.x()), round(pos.y()))
        if pick[0] == "t":
            t = pick[1]
            self.dlg.select(("t", t["uid"]))
            self.drag = {"mode": "move", "t": t, "p": pos, "o": (t["x"], t["y"])}
        else:
            s = pick[1]
            self.dlg.select(("s", id(s)))
            self.drag = {"mode": "smove", "s": s, "p": pos, "o": (s["px"], s["py"])}

    def mouseMoveEvent(self, e):
        d = self.drag
        if not d:
            return
        pos = e.position()
        co = self.dlg.win.co
        sc, _ox, _oy = self.view()
        if d["mode"] == "pan":
            self.pan = d["pan"] + (pos - d["p"])
            self.update()
            return
        dx, dy = (pos.x() - d["p"].x()) / sc if "p" in d else 0, (pos.y() - d["p"].y()) / sc if "p" in d else 0
        snap = self.dlg.snap.isChecked()
        thr = 8.0 / max(0.01, sc)                       # (magnet: 8 screen pixels, in canvas pixels)
        if d["mode"] == "move":
            t = d["t"]
            t["x"] = d["o"][0] + dx / co.cw
            t["y"] = d["o"][1] + dy / co.ch
            if snap:
                xs = [0.0, float(co.cw)] + [v for o_ in co.tiles if o_ is not t for v in (o_["x"] * co.cw, (o_["x"] + o_["w"]) * co.cw)]
                ys = [0.0, float(co.ch)] + [v for o_ in co.tiles if o_ is not t for v in (o_["y"] * co.ch, (o_["y"] + o_["h"]) * co.ch)]
                for s_ in co.scr:
                    if s_["on"]:
                        bx, by, bw, bh = P.co_scr_box(s_)
                        xs += [bx, bx + bw]
                        ys += [by, by + bh]
                x0, w0 = t["x"] * co.cw, t["w"] * co.cw
                y0, h0 = t["y"] * co.ch, t["h"] * co.ch
                bx_ = min(((v - x0, abs(v - x0)) for v in xs) + [((v - x0 - w0), abs(v - x0 - w0)) for v in xs], key=lambda q: q[1])
                by_ = min(((v - y0, abs(v - y0)) for v in ys) + [((v - y0 - h0), abs(v - y0 - h0)) for v in ys], key=lambda q: q[1])
                if bx_[1] <= thr:
                    t["x"] += bx_[0] / co.cw
                if by_[1] <= thr:
                    t["y"] += by_[0] / co.ch
        elif d["mode"] == "size":
            t, k = d["t"], d["k"]
            x, y, w, h = d["o"]
            fx_, fy_ = dx / co.cw, dy / co.ch
            if k in (0, 2):
                x, w = x + fx_, w - fx_
            else:
                w = w + fx_
            if k in (0, 1):
                y, h = y + fy_, h - fy_
            else:
                h = h + fy_
            if self.dlg.lock.isChecked() and d["o"][2] > 0:      # «Lock aspect ratio»: the height follows the width
                nh = w * d["o"][3] / d["o"][2]
                if k in (0, 1):
                    y = y + h - nh
                h = nh
            if w > 0.01 and h > 0.01:
                t["x"], t["y"], t["w"], t["h"] = x, y, w, h
        elif d["mode"] == "ssize":
            s_, k = d["s"], d["k"]
            px0, py0, kx0, ky0 = d["o"]
            gw, gh = s_["geo"][2], s_["geo"][3]
            if s_.get("rot") in (90, 270):
                gw, gh = gh, gw
            w0, h0 = gw * kx0, gh * ky0
            w1 = w0 + (dx if k in (1, 3) else -dx)
            h1 = h0 + (dy if k in (2, 3) else -dy)
            if self.dlg.lock.isChecked():
                h1 = w1 * h0 / max(1.0, w0)
            if w1 > 40 and h1 > 40:
                nkx, nky = w1 / gw, h1 / gh
                if s_.get("rot") in (90, 270):
                    nkx, nky = nky, nkx
                co.relayout(lambda: s_.update(k=[round(nkx, 5), round(nky, 5)],
                                              px=round(px0 + (w0 - w1 if k in (0, 2) else 0)), py=round(py0 + (h0 - h1 if k in (0, 1) else 0))))
        elif d["mode"] == "pin":
            t, k = d["t"], d["k"]
            r = self.tile_rect(t)
            pin = list(t.get("pin") or [0, 0, 1, 0, 0, 1, 1, 1])
            pin[2 * k] = max(-0.5, min(1.5, (pos.x() - r.x()) / max(1, r.width())))
            pin[2 * k + 1] = max(-0.5, min(1.5, (pos.y() - r.y()) / max(1, r.height())))
            t["pin"] = [max(0.0, min(1.0, v)) for v in pin]
        elif d["mode"] == "smove":
            s = d["s"]
            if s.get("lock", True) and s["on"]:
                return
            nx, ny = d["o"][0] + dx, d["o"][1] + dy
            if snap:                                      # (the magnet: edges of the other screens)
                _x, _y, bw, bh = P.co_scr_box(s)
                xs = [v for o_ in co.scr if o_ is not s for v in (P.co_scr_box(o_)[0], P.co_scr_box(o_)[0] + P.co_scr_box(o_)[2])] + [0.0]
                ys = [v for o_ in co.scr if o_ is not s for v in (P.co_scr_box(o_)[1], P.co_scr_box(o_)[1] + P.co_scr_box(o_)[3])] + [0.0]
                cx = min([(v - nx, abs(v - nx)) for v in xs] + [(v - nx - bw, abs(v - nx - bw)) for v in xs], key=lambda q: q[1])
                cy = min([(v - ny, abs(v - ny)) for v in ys] + [(v - ny - bh, abs(v - ny - bh)) for v in ys], key=lambda q: q[1])
                nx += cx[0] if cx[1] <= thr * 3 else 0
                ny += cy[0] if cy[1] <= thr * 3 else 0
            co.relayout(lambda: s.update(px=round(nx), py=round(ny)))
        self.dlg.changed()

    def mouseReleaseEvent(self, e):
        self.drag = None

    def wheelEvent(self, e):
        self.zoom = max(0.2, min(8.0, self.zoom * (1.15 if e.angleDelta().y() > 0 else 1 / 1.15)))
        self.dlg.zoom_lbl.setText(f"{round(self.zoom * 100)} %")
        self.update()

    def keyPressEvent(self, e):
        t = self.dlg.sel_tile()
        step = 10 if e.modifiers() & Qt.ShiftModifier else 1
        d = {Qt.Key_Left: (-step, 0), Qt.Key_Right: (step, 0), Qt.Key_Up: (0, -step), Qt.Key_Down: (0, step)}.get(e.key())
        co = self.dlg.win.co
        if e.key() == Qt.Key_Delete and t is not None:
            self.dlg.remove_tile(t)
            return
        if d is not None and t is not None:
            t["x"] += d[0] / co.cw
            t["y"] += d[1] / co.ch
            self.dlg.changed()
            return
        super().keyPressEvent(e)

    def context(self, pos, gpos):
        T = self.dlg.win.T
        hs = self.hits(pos)
        if not hs:
            return
        m = QMenu(self)
        kind, obj = hs[0]
        if kind == "t":
            self.dlg.select(("t", obj["uid"]))
            m.addAction(T("co_remove"), lambda: self.dlg.remove_tile(obj))
            m.addAction(T("co_pin_reset"), lambda: (obj.__setitem__("pin", None), self.dlg.changed()))
        else:
            self.dlg.select(("s", id(obj)))
            sub = m.addMenu(T("co_scr_rot"))
            for r_ in (0, 90, 180, 270):
                a = sub.addAction(f"{r_}°", lambda r_=r_: self.dlg.set_rot(obj, r_))
                a.setCheckable(True)
                a.setChecked(obj.get("rot", 0) == r_)
        m.exec(gpos)


class CompositeDialog(QDialog):
    """«Output Composto» editor (the classic window): screens of the canvas (ticked, rotation), outputs / inputs to place, the
    canvas, and the selected slice's properties."""
    _inst = None

    def __init__(self, win):
        super().__init__(win)
        self.win = win
        T = win.T
        win.co.sync_screens()
        self.sel = None
        self.setWindowTitle(T("co_title"))
        self.resize(1240, 700)
        v = QVBoxLayout(self)
        v.setContentsMargins(10, 8, 10, 10)
        top = QHBoxLayout()
        self.on_btn = QPushButton()
        self.on_btn.clicked.connect(win.co_toggle)
        top.addWidget(self.on_btn)
        top.addSpacing(8)
        top.addWidget(win.ibtn("delete_sweep", "", self.clear, T("mv_clear")))
        top.addWidget(win.ibtn("add_to_queue", "", self.make_out, T("co_make_out")))
        top.addWidget(win.kbtn("identify", win.identify, "accent"))
        self.snap = QCheckBox(T("co_snap"))
        self.snap.setToolTip(T("co_snap_tip"))
        self.snap.setChecked(bool(load_cfg().get("co_snap", True)))
        self.snap.toggled.connect(lambda on: save_cfg({"co_snap": bool(on)}))
        top.addWidget(self.snap)
        self.size_lbl = QLabel("")
        self.size_lbl.setProperty("kind", "hint")
        top.addWidget(self.size_lbl)
        top.addStretch(1)
        for txt, fn in (("−", lambda: self.zoom_by(1 / 1.25)), ("+", lambda: self.zoom_by(1.25))):
            b = QPushButton(txt)
            b.setFixedWidth(30)
            b.clicked.connect(fn)
            if txt == "+":
                top.addWidget(self.zoom_lbl)
            top.addWidget(b)
            if txt == "−":
                self.zoom_lbl = QLabel("100 %")
                self.zoom_lbl.setFixedWidth(50)
                self.zoom_lbl.setAlignment(Qt.AlignCenter)
        bf = win.ibtn("fit_screen", "", self.zoom_fit, T("co_zoom_fit"))
        bf.setToolTip(T("co_zoom_tip"))
        top.addWidget(bf)
        v.addLayout(top)
        hl = QLabel(T("co_hint"))
        hl.setWordWrap(True)
        hl.setProperty("kind", "hint")
        v.addWidget(hl)
        body = QHBoxLayout()
        v.addLayout(body, 1)
        left = QVBoxLayout()
        left.addWidget(QLabel(T("co_screens")))
        self.scr_box = QVBoxLayout()
        left.addLayout(self.scr_box)
        from PySide6.QtWidgets import QListWidget
        self.lists = {}
        for kind, key in (("out", "mv_outputs"), ("in", "mv_inputs")):
            left.addSpacing(6)
            left.addWidget(QLabel(T(key)))
            lw = QListWidget()
            lw.setFixedWidth(250)
            lw.itemDoubleClicked.connect(lambda _i, k=kind: self.add_from(k))
            lw.setSelectionMode(QAbstractItemView.ExtendedSelection)
            lw.setDragEnabled(True)                   # (dragged onto the canvas: a slice where it is dropped)
            lw.setDragDropMode(QAbstractItemView.DragOnly)
            left.addWidget(lw, 1 if kind == "in" else 0)
            self.lists[kind] = lw
        bb = win.ibtn("add", "accent", lambda: self.add_from("out" if self.lists["out"].currentRow() >= 0 and
                                                             self.lists["out"].hasFocus() else "in" if self.lists["in"].currentRow() >= 0
                                                             else "out"), "＋")
        bb.setText({"pt": "Adicionar ao canvas"}.get(win.lang, "Add to canvas"))
        left.addWidget(bb)
        body.addLayout(left)
        self.cv = CoCanvas(self)
        body.addWidget(self.cv, 1)
        self.props = QWidget()
        self.props.setFixedWidth(300)
        self._build_props()
        body.addWidget(self.props)
        self.fill_lists()
        self.fill_scr()
        self.style_btn()
        self.select(None)

    # ---- helpers
    def scr_label(self, s):
        k = next((i for i, sc in enumerate(QGuiApplication.screens()) if tuple(qt_screen_geo(sc)) == tuple(s["geo"])), None)
        return f"{k + 1 if k is not None else '?'}: {s['geo'][2]}×{s['geo'][3]}"

    def tile_label(self, t):
        if t["kind"] == "out":
            o = self.win.out_by_num(t["ref"])
            return o.name.text() if o is not None else f"Output {t['ref']}"
        it = self.win.item_by_id(t["ref"])
        return self.win.item_name(it) if it is not None else "?"

    def tile_color(self, t):
        if t["kind"] == "out":
            o = self.win.out_by_num(t["ref"])
            return o.color if o is not None else "#777"
        return "#6a5acd"

    def sel_tile(self):
        if self.sel and self.sel[0] == "t":
            return next((t for t in self.win.co.tiles if t["uid"] == self.sel[1]), None)
        return None

    def sel_scr(self):
        if self.sel and self.sel[0] == "s":
            return next((s for s in self.win.co.scr if id(s) == self.sel[1]), None)
        return None

    def zoom_by(self, k):
        self.cv.zoom = max(0.2, min(8.0, self.cv.zoom * k))
        self.zoom_lbl.setText(f"{round(self.cv.zoom * 100)} %")
        self.cv.update()

    def zoom_fit(self):
        self.cv.zoom, self.cv.pan = 1.0, QPointF(0, 0)
        self.zoom_lbl.setText("100 %")
        self.cv.update()

    def style_btn(self):
        T = self.win.T
        on = self.win.co.on
        self.win._decorate(self.on_btn, T("out_off" if on else "out_on"), "red" if on else "accent")
        self.on_btn.setProperty("kind", "red" if on else "accent")
        self.on_btn.style().unpolish(self.on_btn)
        self.on_btn.style().polish(self.on_btn)
        co = self.win.co
        self.size_lbl.setText(f"{co.cw} × {co.ch}" if co.active() else "")

    def fill_lists(self):
        self.lists["out"].clear()
        self.out_refs = [o.num for o in self.win.outs if o.src is None]
        self.lists["out"].addItems([f"{o.num}  {o.name.text()}" for o in self.win.outs if o.src is None])
        self.lists["in"].clear()
        self.in_refs = [it["id"] for it in self.win.items if not it.get("is_group")]
        self.lists["in"].addItems([f"{k + 1}. {self.win.item_name(it)}" for k, it in enumerate(self.win.items) if not it.get("is_group")])

    def fill_scr(self):
        while self.scr_box.count():
            w = self.scr_box.takeAt(0).widget()
            if w is not None:
                w.setParent(None)
                w.deleteLater()
        co = self.win.co
        pres = co.present()
        for s in co.scr:
            if tuple(s["geo"]) not in pres:
                continue
            row = QWidget()
            rl = QHBoxLayout(row)
            rl.setContentsMargins(0, 0, 0, 0)
            c = QCheckBox(self.scr_label(s))
            c.setChecked(s["on"])
            c.toggled.connect(lambda on, s=s: self.scr_toggle(s, on))
            rl.addWidget(c)
            cb = QComboBox()
            cb.addItems(["0°", "90°", "180°", "270°"])
            cb.setCurrentIndex((0, 90, 180, 270).index(s.get("rot", 0)))
            cb.setToolTip(self.win.T("co_scr_rot"))
            cb.activated.connect(lambda k, s=s: self.set_rot(s, (0, 90, 180, 270)[k]))
            rl.addWidget(cb)
            lk = QCheckBox("🔒")
            lk.setChecked(s.get("lock", True) is not False)
            lk.toggled.connect(lambda on, s=s: s.__setitem__("lock", bool(on)))
            rl.addWidget(lk)
            self.scr_box.addWidget(row)

    def scr_toggle(self, s, on):
        co = self.win.co
        co.relayout(lambda: s.__setitem__("on", bool(on)))
        self.changed(rebuild=True)

    def set_rot(self, s, rot):
        co = self.win.co
        co.relayout(lambda: s.__setitem__("rot", rot))
        self.fill_scr()
        self.changed(rebuild=True)

    def add_from(self, kind, at=None):
        lw = self.lists[kind]
        rows = sorted({i.row() for i in lw.selectedIndexes()}) or ([lw.currentRow()] if lw.currentRow() >= 0 else [])
        refs = self.out_refs if kind == "out" else self.in_refs
        co = self.win.co
        for k, r_ in enumerate(rows):
            if 0 <= r_ < len(refs):
                t = co.add_tile(kind, refs[r_])
                if at is not None:
                    t["x"], t["y"] = at[0] - t["w"] / 2 + 0.03 * k, at[1] - t["h"] / 2 + 0.03 * k
                else:
                    t["x"], t["y"] = min(1 - t["w"], 0.05 + 0.05 * k), min(1 - t["h"], 0.05 + 0.05 * k)
                self.select(("t", t["uid"]))
        self.changed(rebuild=True)

    def make_out(self):
        """«Canvas output»: an output of its own (no screen) at the whole canvas' resolution; whatever it plays fills the canvas
        (first time: one slice covering the canvas). Its resolution follows the canvas while nobody changed it."""
        co, win = self.win.co, self.win
        res = f"{co.cw}x{co.ch}"
        o = win.out_by_num(co.out_num) if co.out_num else None
        if o is None:
            o = win.add_output({"name": win.T("co_out_name"), "resolution": res})
            co.out_num = o.num
            if not co.tiles:
                t = co.add_tile("out", o.num)
                t["x"], t["y"], t["w"], t["h"] = 0.0, 0.0, 1.0, 1.0
        elif o.combos["res_label"].currentText().strip() == (co.out_res_auto or res):
            o.combos["res_label"].setCurrentText(res)
        co.out_res_auto = res
        self.fill_lists()
        self.changed(rebuild=True)

    def remove_tile(self, t):
        co = self.win.co
        co.tiles = [x for x in co.tiles if x is not t]
        self.select(None)
        self.changed(rebuild=True)

    def clear(self):
        self.win.co.tiles = []
        self.select(None)
        self.changed(rebuild=True)

    def select(self, what):
        self.sel = what
        self.props_load()
        self.cv.update()

    def changed(self, rebuild=False):
        self.win.co_changed(rebuild)
        self.props_load()
        self.style_btn()
        self.cv.update()

    # ---- properties of the selected slice
    def _build_props(self):
        T = self.win.T
        from PySide6.QtWidgets import QDoubleSpinBox, QGroupBox
        v = QVBoxLayout(self.props)
        v.setContentsMargins(6, 0, 0, 0)
        self.p_title = QLabel(T("co_none_sel"))
        self.p_title.setStyleSheet("font-weight:bold;")
        v.addWidget(self.p_title)
        g = QGridLayout()
        self.pos = {}
        for k, (key, lab) in enumerate((("x", "X"), ("y", "Y"), ("w", "W"), ("h", "H"))):
            g.addWidget(QLabel(lab), k // 2, (k % 2) * 2)
            sp = QDoubleSpinBox()
            sp.setRange(-100000, 100000)
            sp.setDecimals(0)
            sp.editingFinished.connect(self.props_apply)
            g.addWidget(sp, k // 2, (k % 2) * 2 + 1)
            self.pos[key] = sp
        v.addLayout(g)

        def four(title, rng):
            box = QGroupBox(T(title))
            gl = QGridLayout(box)
            sps = []
            for k, lab in enumerate(("co_l", "co_t", "co_r", "co_b")):
                gl.addWidget(QLabel(T(lab)), k // 2, (k % 2) * 2)
                sp = QDoubleSpinBox()
                sp.setRange(0, rng)
                sp.setDecimals(1)
                sp.editingFinished.connect(self.props_apply)
                gl.addWidget(sp, k // 2, (k % 2) * 2 + 1)
                sps.append(sp)
            v.addWidget(box)
            return sps
        self.crop = four("co_crop", 90)
        self.blend = four("co_blend", 50)
        g2 = QGridLayout()
        g2.addWidget(QLabel(T("co_rot")), 0, 0)
        self.rot = QComboBox()
        self.rot.addItems(["0°", "90°", "180°", "270°"])
        self.rot.activated.connect(lambda _k: self.props_apply())
        g2.addWidget(self.rot, 0, 1)
        g2.addWidget(QLabel(T("co_fit")), 1, 0)
        self.fit = QComboBox()
        self.fit.addItems([T("co_fit_fit"), T("co_fit_stretch"), T("co_fit_fill")])
        self.fit.activated.connect(lambda _k: self.props_apply())
        g2.addWidget(self.fit, 1, 1)
        v.addLayout(g2)
        self.fh, self.fv = QCheckBox(T("co_flip_h")), QCheckBox(T("co_flip_v"))
        self.kar = QCheckBox(T("co_keep_ar"))
        self.kar.setToolTip(T("co_keep_ar_tip"))
        for c in (self.fh, self.fv, self.kar):
            c.toggled.connect(lambda _x: self.props_apply())
            v.addWidget(c)
        self.lock = QCheckBox(T("co_lock_ar"))
        self.lock.setToolTip(T("co_lock_ar_tip"))
        self.lock.setChecked(bool(load_cfg().get("co_lock_ar", False)))
        self.lock.toggled.connect(lambda on: save_cfg({"co_lock_ar": bool(on)}))
        v.addWidget(self.lock)
        row = QHBoxLayout()
        b_rs = self.win.ibtn("restart_alt", "", self.reset_size, T("co_reset_size"))
        b_rs.setToolTip(T("co_reset_size_tip"))
        row.addWidget(b_rs)
        row.addWidget(self.win.ibtn("crop_free", "", lambda: self.sel_tile() is not None and (self.sel_tile().__setitem__("pin", None),
                                                                                             self.changed()), T("co_pin_reset")))
        v.addLayout(row)
        v.addWidget(self.win.ibtn("delete", "", lambda: self.sel_tile() is not None and self.remove_tile(self.sel_tile()), T("co_remove")))
        v.addStretch(1)
        self.lock = False

    def props_load(self):
        T = self.win.T
        t = self.sel_tile()
        co = self.win.co
        self.lock = True
        for w in self.props.findChildren(QWidget):
            if w is not self.p_title:
                w.setEnabled(t is not None)
        if t is None:
            s = self.sel_scr()
            self.p_title.setText(self.scr_label(s) if s is not None else T("co_none_sel"))
            self.lock = False
            return
        self.p_title.setText(self.tile_label(t))
        for key, val in (("x", co.ox + t["x"] * co.cw), ("y", co.oy + t["y"] * co.ch), ("w", t["w"] * co.cw), ("h", t["h"] * co.ch)):
            self.pos[key].setValue(round(val))
        for sps, vals in ((self.crop, t["crop"]), (self.blend, t["blend"])):
            for sp, val in zip(sps, vals):
                sp.setValue(round(val * 100, 1))
        self.rot.setCurrentIndex((0, 90, 180, 270).index(t["rot"]))
        self.fit.setCurrentIndex(("fit", "stretch", "fill").index(t["aspect"]))
        self.fh.setChecked(t["fx"])
        self.fv.setChecked(t["fy"])
        self.kar.setChecked(bool(t.get("keep_ar")))
        self.lock = False

    def props_apply(self):
        t = self.sel_tile()
        if t is None or self.lock:
            return
        co = self.win.co
        t["x"] = (self.pos["x"].value() - co.ox) / co.cw
        t["y"] = (self.pos["y"].value() - co.oy) / co.ch
        t["w"] = max(0.005, self.pos["w"].value() / co.cw)
        t["h"] = max(0.005, self.pos["h"].value() / co.ch)
        t["crop"] = [sp.value() / 100.0 for sp in self.crop]
        t["blend"] = [sp.value() / 100.0 for sp in self.blend]
        t["rot"] = (0, 90, 180, 270)[self.rot.currentIndex()]
        t["aspect"] = ("fit", "stretch", "fill")[self.fit.currentIndex()]
        t["fx"], t["fy"] = self.fh.isChecked(), self.fv.isChecked()
        t["keep_ar"] = self.kar.isChecked()
        if t["keep_ar"]:
            eng = self.win.co_engine(t)
            tex = eng.texture() if eng is not None else None
            if tex is not None:
                w_, h_ = tex[1], tex[2]
                if t["rot"] in (90, 270):
                    w_, h_ = h_, w_
                t["h"] = t["w"] * co.cw * h_ / w_ / co.ch
        self.changed()

    def reset_size(self):
        t = self.sel_tile()
        if t is None:
            return
        co = self.win.co
        eng = self.win.co_engine(t)
        tex = eng.texture() if eng is not None else None
        w_, h_ = (tex[1], tex[2]) if tex is not None else (1920, 1080)
        if t["rot"] in (90, 270):
            w_, h_ = h_, w_
        k = min(1.0, co.cw / w_, co.ch / h_)
        t["w"], t["h"] = w_ * k / co.cw, h_ * k / co.ch
        t["x"], t["y"] = max(0.0, min(t["x"], 1 - t["w"])), max(0.0, min(t["y"], 1 - t["h"]))
        self.changed()

    def closeEvent(self, e):
        CompositeDialog._inst = None
        super().closeEvent(e)


class Composite:
    """Output Composto: one big canvas made of the ticked screens; outputs / inputs are laid on it as slices."""

    def co_btn_(self, b):
        self.__dict__.setdefault("co_btns", []).append(b)
        return b

    def co_init(self):
        self.co = CoState()
        self.co_wins = {}
        self.co_engs = {}                              # input slice uid -> its own player

    def open_composite(self):
        d = CompositeDialog._inst
        if d is not None:
            d.raise_()
            d.activateWindow()
            return
        d = CompositeDialog._inst = CompositeDialog(self)
        d.show()

    def co_engine(self, t):
        if t["kind"] == "out":
            o = self.out_by_num(t["ref"])
            return o.eng if o is not None else None
        return (self.co_engs.get(t["uid"]) or {}).get("eng")

    def co_toggle(self):
        if self.co.on:
            self.co_stop()
        else:
            self.co_start()

    def co_start(self):
        if not self.co.active():
            self.status(self.T("co_screens"))
            return
        self.co.on = True
        self.co_reconcile()
        self._co_style()
        self.mark_dirty()

    def co_stop(self):
        self.co.on = False
        self.co_reconcile()
        self._co_style()

    def _co_style(self):
        d = CompositeDialog._inst
        if d is not None:
            d.style_btn()
        th = P.THEMES[self.theme]
        for b in getattr(self, "co_btns", []):
            b.setStyleSheet(f"background:{th['RED']}; color:white;" if self.co.on else "")

    def co_changed(self, rebuild=False):
        self.mark_dirty()
        if rebuild:
            self.co_reconcile()
        for w in self.co_wins.values():
            w.update()

    def co_reconcile(self):
        """The screen windows and the input slices' players follow the canvas (on / off, screens ticked, slices)."""
        want = {tuple(s["geo"]): s for s in self.co.active()} if self.co.on else {}
        for g in [g for g in self.co_wins if g not in want]:
            w = self.co_wins.pop(g)
            self._co_detach(w)
            w.close()
        for g, s in want.items():
            w = self.co_wins.get(g)
            if w is None:
                w = self.co_wins[g] = CoScreen(self, s)
                w.showFullScreen()
            w.s = s
        # input slices: one player each (looped), while the composite is on
        uids = {t["uid"]: t for t in self.co.tiles if t["kind"] == "in"} if self.co.on else {}
        for u in [u for u in self.co_engs if u not in uids or self.co_engs[u]["ref"] != uids[u]["ref"]]:
            ent = self.co_engs.pop(u)
            try:
                ent["eng"].stop()
                ent["eng"].close()
            except Exception:
                pass
        for u, t in uids.items():
            if u in self.co_engs:
                continue
            it = self.item_by_id(t["ref"])
            if it is None:
                continue
            e = OutputEngine()
            e.set_volume(0)
            self.co_engs[u] = {"eng": e, "ref": t["ref"]}
            e.cur = it
            if it.get("is_countdown"):
                self.load_countdown(e, it, 1)
            elif it.get("is_slideshow"):
                self.ss_attach(e, it)
            elif is_live_item(it):
                self._live_on(e, it, 1)
            else:
                self.load_media(e, it, "pv", loop=True)
            self.apply_item_xf(e, None if it.get("is_countdown") else it)
        engs = [self.co_engine(t) for t in self.co.tiles]
        for t in self.co.tiles:
            e_ = self.co_engine(t)
            if t["kind"] == "out" and e_ is not None:
                engs += [pp["eng"] for pp in e_.pips.values()]
        for w in self.co_wins.values():
            self._co_detach(w)
            for e in engs:
                if e is not None and w not in e.views:
                    e.views.append(w)
            w._engs = [e for e in engs if e is not None]
            w.update()
        QTimer.singleShot(1500, self._feeds_gc)

    @staticmethod
    def _co_detach(w):
        for e in getattr(w, "_engs", []):
            if w in e.views:
                e.views.remove(w)
        w._engs = []

    def co_close(self):
        self.co.on = False
        self.co_reconcile()


class LoginWaitDialog(QDialog):
    """Waiting for the sign-in in the private browser window (the classic window): saved by itself once signed in, or with
    «I have signed in» (Login now)."""

    def __init__(self, win, br, service, consent):
        super().__init__(win)
        self.win, self.br, self.service, self.consent = win, br, service, consent
        T = win.T
        sp = service == "spotify"
        self.has_ok = P.sp_has_login if sp else (P.yt_has_consent if consent else P.yt_has_login)
        self.setWindowTitle(T("yt_login_title"))
        self.setFixedWidth(460)
        v = QVBoxLayout(self)
        v.setContentsMargins(14, 14, 14, 14)
        hl = QLabel(T("sp_login_help" if sp else ("yt_consent_help" if consent else "yt_login_help")))
        hl.setWordWrap(True)
        hl.setProperty("kind", "hint")
        v.addWidget(hl)
        self.status = QLabel(T("yt_consent_wait" if consent else "yt_login_wait"))
        self.status.setWordWrap(True)
        v.addSpacing(10)
        v.addWidget(self.status)
        v.addStretch(1)
        row = QHBoxLayout()
        row.addStretch(1)
        row.addWidget(win.ibtn("login", "", self.manual, T("yt_login_now")))
        row.addWidget(win.ibtn("close", "", self.reject, T("yt_btn_cancel")))
        v.addLayout(row)
        self.st = {"result": None, "busy": False, "found_at": None, "err": None, "manual": False, "account": None}
        self.tm = QTimer(self)
        self.tm.timeout.connect(self.poll)
        self.tm.start(1500)

    def manual(self):
        self.st["manual"] = True

    def work(self):
        st, br, sp = self.st, self.br, self.service == "spotify"
        try:
            ck = br.fetch()
            if st["found_at"] is not None or st["manual"]:
                if not self.has_ok(ck):
                    st["err"] = "nologin"
                elif sp:
                    dc = next(c["value"] for c in ck if c.get("name") == "sp_dc" and c.get("value"))
                    P.sp_save_session(dc)
                    acc = None
                    try:
                        tok = P.spotify_token(force=True)
                        if tok:
                            acc = P.sp_account_info(tok)
                    except Exception as exc:
                        P.diag_log(f"spotify: account info failed ({exc})")
                    for _try in range(5 if not acc else 0):
                        try:
                            acc = P.sp_parse_dom(P.cdp_eval(br.port, P.SP_ACCOUNT_JS, "open.spotify.com"))
                            if acc:
                                break
                        except Exception:
                            pass
                        time.sleep(2.5)
                    st["account"] = fetch_photo(acc)
                    st["result"] = (P.SP_SESSION_FILE, 1, st["account"])
                else:
                    txt, n = P.cookies_to_netscape(ck)
                    with open(P.YT_COOKIE_FILE, "w", encoding="utf-8", newline="\n") as f:
                        f.write(txt)
                    try:
                        os.chmod(P.YT_COOKIE_FILE, 0o600)
                    except OSError:
                        pass
                    acc = None
                    if not self.consent:
                        for _try in range(5):
                            try:
                                acc = P.yt_parse_account(P.cdp_eval(br.port, P.YT_ACCOUNT_JS, "youtube.com"))
                                if acc:
                                    break
                            except Exception:
                                pass
                            time.sleep(2.5)
                    st["account"] = fetch_photo(acc)
                    st["result"] = (P.YT_COOKIE_FILE, n, st["account"])
            elif self.has_ok(ck):
                st["found_at"] = time.time()
        except Exception as exc:
            st["err"] = str(exc)
        st["busy"] = False

    def poll(self):
        st, T = self.st, self.win.T
        if st["result"]:
            self.accept()
            return
        if not self.br.alive() and not st["busy"]:
            self.reject()
            return
        if st["err"] == "nologin":
            st.update(err=None, manual=False, found_at=None)
            self.status.setText(T("yt_login_nologin"))
        if not st["busy"]:
            if st["found_at"] is not None:
                self.status.setText(T("yt_login_saving"))
            if st["found_at"] is None or time.time() - st["found_at"] >= 4 or st["manual"]:
                st["busy"] = True
                threading.Thread(target=self.work, daemon=True).start()

    def done(self, r):
        self.tm.stop()
        try:
            self.br.close()
        except Exception:
            pass
        super().done(r)


def fetch_photo(acc):
    if acc and acc.get("photo"):
        try:
            acc["photo_png"] = P.avatar_png(P.download_bytes(acc["photo"]), 64, find_ffmpeg())
        except Exception as exc:
            P.diag_log(f"account picture failed ({exc})")
    return acc


class LoginsDialog(QDialog):
    """«Accounts» (the classic window): Google (YouTube, Google Drive) and Spotify - sign in / out, the account's name and picture,
    and YouTube's cookie consent."""
    _inst = None

    def __init__(self, win):
        super().__init__(win)
        self.win = win
        T = win.T
        self.setWindowTitle(T("lg_title"))
        self.setFixedWidth(620)
        v = QVBoxLayout(self)
        v.setContentsMargins(14, 14, 14, 14)
        hl = QLabel(T("lg_help"))
        hl.setWordWrap(True)
        hl.setProperty("kind", "hint")
        v.addWidget(hl)
        self.rows = {}
        for service, label in (("youtube", T("lg_google")), ("spotify", "Spotify")):
            fr = QHBoxLayout()
            pic = QLabel("👤")
            pic.setFixedSize(64, 64)
            pic.setAlignment(Qt.AlignCenter)
            pic.setStyleSheet("font-size:24pt;")
            fr.addWidget(pic)
            mid = QVBoxLayout()
            lb = QLabel(label)
            lb.setStyleSheet("font-weight:bold;")
            mid.addWidget(lb)
            nm, dt = QLabel(""), QLabel("")
            dt.setProperty("kind", "hint")
            mid.addWidget(nm)
            mid.addWidget(dt)
            fr.addLayout(mid, 1)
            b1 = win.ibtn("login", "accent", lambda _=False, sv=service: self.login(sv), "")
            b2 = win.ibtn("logout", "", lambda _=False, sv=service: self.logout(sv), T("lg_logout"))
            fr.addWidget(b1)
            fr.addWidget(b2)
            v.addLayout(fr)
            self.rows[service] = {"pic": pic, "name": nm, "detail": dt, "btn": b1, "out": b2}
            if service == "youtube":
                cons = QHBoxLayout()
                cons.addSpacing(74)
                cons.addWidget(win.ibtn("cookie", "", self.consent, T("lg_consent")))
                self.cs = QLabel(T("lg_consent_ok") if P.yt_has_consent_file() else "")
                self.cs.setProperty("kind", "hint")
                cons.addWidget(self.cs)
                cons.addStretch(1)
                v.addLayout(cons)
            line = QFrame()
            line.setFrameShape(QFrame.HLine)
            v.addWidget(line)
            self.render(service)
        nl = QLabel(T("lg_note"))
        nl.setWordWrap(True)
        nl.setProperty("kind", "hint")
        v.addWidget(nl)
        row = QHBoxLayout()
        row.addStretch(1)
        row.addWidget(win.ibtn("close", "", self.close, P._ico_split(T("btn_close"))[1]))
        v.addLayout(row)
        threading.Thread(target=self.verify, daemon=True).start()

    def render(self, service):
        T = self.win.T
        r = self.rows[service]
        rec = (load_cfg().get("accounts") or {}).get(service)
        pm = QPixmap(rec["photo"]) if rec and rec.get("photo") and os.path.exists(rec["photo"]) else QPixmap()
        if not pm.isNull():
            r["pic"].setPixmap(pm.scaled(64, 64, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        else:
            r["pic"].setPixmap(QPixmap())
            r["pic"].setText("👤")
        if rec:
            r["name"].setText(rec.get("name", ""))
            if service == "spotify":
                kind = T("lg_premium") if rec.get("product") == "premium" else (T("lg_free") if rec.get("product") else "")
                detail = " · ".join(x for x in (kind, rec.get("handle", "")) if x)
            else:
                detail = rec.get("handle", "")
            r["detail"].setText(detail or T("lg_signed_in"))
            r["btn"].setText(T("lg_relogin"))
            r["out"].setEnabled(True)
        else:
            r["name"].setText(T("lg_none"))
            r["detail"].setText("")
            r["btn"].setText(T("lg_login"))
            r["out"].setEnabled(False)

    def login(self, service):
        res = self.win.login_window(self, service=service)
        if res:
            if service == "youtube":
                self.win.use_yt_cookie_file(res[0])
            self.render(service)
            QMessageBox.information(self, self.win.T("lg_title"), self.win.T("lg_ok_" + service))

    def consent(self):
        if self.win.yt_consent_flow(self):
            YT_CACHE.clear()
            self.cs.setText(self.win.T("lg_consent_ok"))

    def logout(self, service):
        if QMessageBox.question(self, self.win.T("lg_title"), self.win.T("lg_out_ask")) == QMessageBox.Yes:
            self.win.forget_account(service)
            self.render(service)

    def verify(self):
        if not (load_cfg().get("accounts") or {}).get("spotify"):
            return
        try:
            tok = P.spotify_token()
            acc = fetch_photo(P.sp_account_info(tok)) if tok else None
        except Exception as exc:
            P.diag_log(f"spotify: refresh failed ({exc})")
            acc = None
        if acc:
            self.win.ui_call.emit(lambda: (self.win.store_account("spotify", acc), self.isVisible() and self.render("spotify")))

    def closeEvent(self, e):
        LoginsDialog._inst = None
        super().closeEvent(e)


class GDriveDialog(QDialog):
    """«Google Drive» (the classic window): My Drive / Shared with me / Recent, search, folders; the media files are added to play
    from the cloud, or downloaded to a folder first."""
    _inst = None

    def __init__(self, win):
        super().__init__(win)
        self.win = win
        T = win.T
        self.setWindowTitle(T("gd_title"))
        self.resize(820, 560)
        v = QVBoxLayout(self)
        v.setContentsMargins(10, 8, 10, 10)
        top = QHBoxLayout()
        acc = win.account_line("youtube")
        hl = QLabel(T("gd_account").format(a=acc) if acc else T("gd_title"))
        hl.setProperty("kind", "hint")
        top.addWidget(hl)
        top.addStretch(1)
        top.addWidget(win.ibtn("account_circle", "", win.open_logins, T("gd_google_acc")))
        v.addLayout(top)
        nav = QHBoxLayout()
        from PySide6.QtWidgets import QRadioButton, QTreeWidget
        self.where = "mine"
        for key, val in (("gd_mine", "mine"), ("gd_shared", "shared"), ("gd_recent", "recent")):
            rb = QRadioButton(T(key))
            rb.setChecked(val == "mine")
            rb.toggled.connect(lambda on, x=val: on and (setattr(self, "where", x), self.go_root()))
            nav.addWidget(rb)
        nav.addStretch(1)
        nav.addWidget(QLabel("🔍"))
        self.search = QLineEdit()
        self.search.setFixedWidth(220)
        self.search.returnPressed.connect(self.load)
        nav.addWidget(self.search)
        v.addLayout(nav)
        pr = QHBoxLayout()
        self.up_b = win.ibtn("arrow_upward", "", self.go_up)
        self.up_b.setFixedWidth(34)
        pr.addWidget(self.up_b)
        self.path_lbl = QLabel("")
        self.path_lbl.setProperty("kind", "hint")
        pr.addWidget(self.path_lbl, 1)
        v.addLayout(pr)
        self.tv = QTreeWidget()
        self.tv.setColumnCount(3)
        self.tv.setHeaderLabels([T("gd_name"), T("gd_size"), T("gd_date")])
        self.tv.setRootIsDecorated(False)
        self.tv.setSelectionMode(QAbstractItemView.ExtendedSelection)
        self.tv.setColumnWidth(0, 480)
        self.tv.setColumnWidth(1, 90)
        self.tv.itemDoubleClicked.connect(lambda _i, _c: self.open_sel())
        v.addWidget(self.tv, 1)
        dirf = QHBoxLayout()
        cfg = load_cfg()
        self.dl = QCheckBox(T("gd_dl_opt"))
        self.dl.setChecked(bool(cfg.get("gd_download", False)))
        self.dl.toggled.connect(self.dl_changed)
        dirf.addWidget(self.dl)
        dirf.addWidget(QLabel(T("gd_dest")))
        self.dir_e = QLineEdit(self.gd_folder())
        dirf.addWidget(self.dir_e, 1)
        b = QPushButton("…")
        b.setFixedWidth(30)
        b.clicked.connect(self.pick_dir)
        dirf.addWidget(b)
        v.addLayout(dirf)
        bot = QHBoxLayout()
        self.status = QLabel("")
        self.status.setWordWrap(True)
        self.status.setProperty("kind", "hint")
        bot.addWidget(self.status, 1)
        self.imp_b = win.ibtn("download", "accent", self.do_import, T("gd_import"))
        bot.addWidget(self.imp_b)
        bot.addWidget(win.ibtn("close", "", self.close, P._ico_split(T("btn_close"))[1]))
        v.addLayout(bot)
        self.stack = [("root", T("gd_mine"))]
        self.files, self.seq = {}, 0
        self.dl_changed(self.dl.isChecked())
        self.load()

    @staticmethod
    def gd_folder():
        d = load_cfg().get("gd_dir")
        if isinstance(d, str) and d.strip():
            return d
        base = os.path.join(os.path.expanduser("~"), "Videos")
        return os.path.join(base if os.path.isdir(base) else os.path.expanduser("~"), "MMP Google Drive")

    def dl_changed(self, on):
        save_cfg({"gd_download": bool(on)})
        self.dir_e.setEnabled(on)
        self.imp_b.setText(self.win.T("gd_import_dl" if on else "gd_import"))

    def pick_dir(self):
        d = QFileDialog.getExistingDirectory(self, self.win.T("gd_dest"), self.dir_e.text())
        if d:
            self.dir_e.setText(d)
            save_cfg({"gd_dir": d})

    def load(self):
        T = self.win.T
        self.seq += 1
        seq = self.seq
        self.tv.clear()
        self.files.clear()
        txt = self.search.text().strip()
        folder = self.stack[-1][0]
        q = P.gd_query(self.where, folder, txt)
        self.path_lbl.setText(T("gd_search").format(t=txt) if txt else (" / ".join(n for _i, n in self.stack) if self.where == "mine"
                                                                        else T("gd_" + self.where)))
        self.up_b.setEnabled(self.where == "mine" and len(self.stack) > 1 and not txt)
        self.status.setText(T("gd_loading"))

        def work():
            rows, err, tok = [], "", None
            try:
                for _p in range(10):
                    got, tok = P.gd_list(q, tok)
                    rows += got
                    if not tok:
                        break
            except Exception as exc:
                err = str(exc)
            self.win.ui_call.emit(lambda: self.show_rows(seq, rows, err))
        threading.Thread(target=work, daemon=True, name="gdrive-list").start()

    @staticmethod
    def human(n):
        try:
            n = int(n)
        except (TypeError, ValueError):
            return ""
        for u in ("B", "KB", "MB", "GB"):
            if n < 1024 or u == "GB":
                return f"{n:.0f} {u}" if u == "B" else f"{n:.1f} {u}"
            n /= 1024.0
        return ""

    def show_rows(self, seq, rows, err):
        if seq != self.seq or not self.isVisible():
            return
        T = self.win.T
        if err:
            self.status.setText(T("gd_err").format(e=err[:300]))
            return
        from PySide6.QtWidgets import QTreeWidgetItem
        n_media = 0
        for f in rows:
            fold = f.get("mimeType") == P.GD_FOLDER
            if not fold and not P.gd_is_media(f):
                continue
            n_media += 0 if fold else 1
            self.files[f["id"]] = f
            ti = QTreeWidgetItem([("📁  " if fold else "🎞  ") + str(f.get("name") or ""), "" if fold else self.human(f.get("size")),
                                  str(f.get("modifiedTime") or "")[:16].replace("T", " ")])
            ti.setData(0, Qt.UserRole, f["id"])
            ti.setTextAlignment(1, Qt.AlignRight | Qt.AlignVCenter)
            self.tv.addTopLevelItem(ti)
        self.status.setText(T("gd_count").format(n=n_media) if rows else T("gd_empty"))

    def go_root(self):
        self.stack = [("root", self.win.T("gd_mine"))]
        self.search.setText("")
        self.load()

    def go_up(self):
        if len(self.stack) > 1:
            self.stack.pop()
            self.load()

    def sel_files(self):
        return [self.files[i.data(0, Qt.UserRole)] for i in self.tv.selectedItems() if i.data(0, Qt.UserRole) in self.files]

    def open_sel(self):
        sel = self.sel_files()
        if len(sel) == 1 and sel[0].get("mimeType") == P.GD_FOLDER:
            self.search.setText("")
            self.stack.append((sel[0]["id"], sel[0].get("name") or "?"))
            self.load()
            return
        self.do_import()

    def do_import(self):
        T = self.win.T
        files = [f for f in self.sel_files() if f.get("mimeType") != P.GD_FOLDER]
        if not files:
            return
        if not self.dl.isChecked():                          # play from the cloud: added at once
            for f in files:
                it = self.win._new_item(P.gd_stream_url(f["id"]), name=os.path.splitext(str(f.get("name") or f["id"]))[0][:120],
                                        gdrive=f["id"])
                self.win._add_item(it)
            self.status.setText(T("gd_added_stream").format(n=len(files)))
            return
        folder = self.dir_e.text().strip() or self.gd_folder()
        self.win.gd_download_many(files, folder, self.status)

    def closeEvent(self, e):
        GDriveDialog._inst = None
        super().closeEvent(e)


class StemsCanvas(QWidget):
    """The stems editor's lanes (the classic drawing): one lane per stem with its block where it starts, the time ruler, the total
    and the mix's state; drag a block to move it in time (or to another lane), double click = rename, right click = its menu."""

    def __init__(self, dlg):
        super().__init__()
        self.dlg = dlg
        self.setMinimumHeight(220)
        self.drag = None

    def geom(self):
        it = self.dlg.it
        stems = it.get("stems") or []
        lh = 34.0
        x0, ww = 28.0, max(50.0, self.width() - 40.0)
        total = P.stems_total(stems)
        scale = max(10.0, total * 1.1)
        return stems, lh, x0, ww, total, scale

    def paintEvent(self, e):
        win, it = self.dlg.win, self.dlg.it
        th = P.THEMES[win.theme]
        T = win.T
        p = QPainter(self)
        p.fillRect(self.rect(), QColor(th["PICKER_BG"]))
        stems, lh, x0, ww, total, scale = self.geom()
        f = QFont(P.UI_FONT)
        f.setPointSize(8)
        p.setFont(f)
        sel = self.dlg.sel
        for k, s_ in enumerate(stems):
            y0, y1 = k * lh + 2, (k + 1) * lh - 2
            p.fillRect(QRectF(x0, y0, ww, y1 - y0), QColor(th["PANEL"]))
            p.setPen(QColor(th["MUTED"]))
            p.drawText(QRectF(4, y0, 20, y1 - y0), Qt.AlignVCenter, str(k + 1))
            if s_["dur"] <= 0:
                continue
            xa, xb = x0 + ww * s_["start"] / scale, x0 + ww * (s_["start"] + s_["dur"]) / scale
            col = QColor(s_["color"] if not s_["mute"] else th["MUTED"])
            r = QRectF(xa, y0, max(3.0, xb - xa), y1 - y0)
            p.fillRect(r, col)
            if sel == s_["id"]:
                p.setPen(QPen(QColor("white"), 2))
                p.drawRect(r)
            icon = "🖼" if s_["img"] else ("🎬" if s_["has_v"] else "♪")
            lab = f"{icon} {s_['name']}   {P.ruler_txt(s_['start'], 0.5)} → {P.ruler_txt(s_['start'] + s_['dur'], 0.5)}" + \
                ("   (mute)" if s_["mute"] else "") + ("" if os.path.isfile(s_["path"]) else "   ⚠")
            fb = QFont(f)
            fb.setBold(True)
            p.setFont(fb)
            p.setPen(QColor("white"))
            p.save()
            p.setClipRect(r)
            p.drawText(r.adjusted(6, 0, 0, 0), Qt.AlignVCenter | Qt.AlignLeft, lab)
            p.restore()
            p.setFont(f)
        yr = len(stems) * lh
        p.setPen(QColor(th["MUTED"]))
        p.drawLine(QPointF(x0, yr + 2), QPointF(x0 + ww, yr + 2))
        step = next((s for s in (1, 2, 5, 10, 15, 30, 60, 120, 300, 600, 1800, 3600) if ww * s / scale >= 60), 3600)
        tcur = 0.0
        while tcur <= scale:
            x = x0 + ww * tcur / scale
            p.drawLine(QPointF(x, yr + 2), QPointF(x, yr + 7))
            p.drawText(QPointF(x + 2, yr + 18), P.ruler_txt(tcur, step))
            tcur += step
        if total > 0:
            xt = x0 + ww * total / scale
            p.setPen(QPen(QColor(th["ACCENT"]), 1, Qt.DashLine))
            p.drawLine(QPointF(xt, 0), QPointF(xt, yr))
        ya = yr + lh * 1.2
        job = self.dlg.win.stems_jobs.get(it["id"])
        if job is not None:
            info = T("stm_rendering").format(p=int(job.progress * 100))
        elif it.get("stems_err") and not self.dlg.win.stems_ready(it):
            info = T("stm_failed").format(e=it["stems_err"])
        elif stems and not self.dlg.win.stems_ready(it):
            info = T("stm_pending")
        else:
            info = T("stm_total").format(t=P.ruler_txt(total, 0.5)) if stems else T("stm_empty")
        p.setPen(QColor(th["MUTED"]))
        p.drawText(QRectF(x0, ya, ww, 20), Qt.AlignRight | Qt.AlignVCenter, info)
        o = next((o for o in win.outs if o.eng.cur is it), None)
        if o is not None and scale > 0:
            x = x0 + ww * min(1.0, (o.eng._pos[0] or 0) / scale)
            p.setPen(QPen(QColor("white"), 2))
            p.drawLine(QPointF(x, 0), QPointF(x, yr))
        p.end()

    def hit(self, pos):
        stems, lh, x0, ww, total, scale = self.geom()
        lane = int(pos.y() // lh)
        t = max(0.0, (pos.x() - x0) / ww * scale)
        s_ = stems[lane] if 0 <= lane < len(stems) else None
        if s_ is not None and not (s_["start"] - scale / 200 <= t <= s_["start"] + s_["dur"]):
            s_ = None
        return lane, s_, t

    def mousePressEvent(self, e):
        lane, s_, t = self.hit(e.position())
        if e.button() == Qt.RightButton:
            self.dlg.menu(s_, e.globalPosition().toPoint())
            return
        if s_ is not None:
            self.dlg.sel = s_["id"]
            stems, lh, x0, ww, total, scale = self.geom()
            self.drag = {"sid": s_["id"], "x": e.position().x(), "start": s_["start"], "moved": False, "scale": scale, "ww": ww, "lh": lh}
            self.update()

    def mouseMoveEvent(self, e):
        d = self.drag
        if not d:
            return
        stems = self.dlg.it["stems"]
        s_ = next((x for x in stems if x["id"] == d["sid"]), None)
        if s_ is None:
            return
        if abs(e.position().x() - d["x"]) > 2:
            d["moved"] = True
        new = max(0.0, d["start"] + (e.position().x() - d["x"]) / d["ww"] * d["scale"])
        snap = 0.1 if d["scale"] < 120 else 0.5
        s_["start"] = round(round(new / snap) * snap, 2)
        for o in stems:
            for edge in (o["start"], o["start"] + o["dur"]):
                if o is not s_ and abs((s_["start"] - edge) / d["scale"] * d["ww"]) < 8:
                    s_["start"] = round(edge, 2)
        lane = max(0, min(len(stems) - 1, int(e.position().y() // d["lh"])))
        k = stems.index(s_)
        if lane != k:
            stems.insert(lane, stems.pop(k))
            d["moved"] = True
        self.update()

    def mouseReleaseEvent(self, e):
        d, self.drag = self.drag, None
        if d and d["moved"]:
            self.dlg.win.stems_changed(self.dlg.it)

    def mouseDoubleClickEvent(self, e):
        _l, s_, _t = self.hit(e.position())
        self.drag = None
        if s_ is not None:
            self.dlg.rename(s_)


class StemsDialog(QDialog):
    """Stems of an item (the classic editor that opens under the item): the files that are mixed into one, each where it starts."""
    _open = {}

    @classmethod
    def open_for(cls, win, it):
        d = cls._open.get(it["id"])
        if d is not None:
            d.raise_()
            d.activateWindow()
            return
        d = cls._open[it["id"]] = cls(win, it)
        d.show()

    def __init__(self, win, it):
        super().__init__(win)
        self.win, self.it, self.sel = win, it, None
        T = win.T
        self.setWindowTitle(f"Stems — {it.get('name') or 'Stems'}")
        self.resize(900, 360)
        v = QVBoxLayout(self)
        v.setContentsMargins(10, 10, 10, 10)
        self.cv = StemsCanvas(self)
        v.addWidget(self.cv, 1)
        row = QHBoxLayout()
        row.addWidget(win.ibtn("add", "accent", lambda: win.stems_add_files(it), T("stm_add")))
        row.addStretch(1)
        fmt = P.stems_fmt_clean(it.get("stems_fmt"))
        row.addWidget(QLabel(T("stm_size")))
        self.size_cb = QComboBox()
        self.size_cb.addItems(list(P.STEMS_SIZES))
        self.size_cb.setCurrentText(fmt["size"])
        self.size_cb.activated.connect(lambda _k: self.fmt_set(size=self.size_cb.currentText()))
        row.addWidget(self.size_cb)
        row.addWidget(QLabel("FPS"))
        self.fps_cb = QComboBox()
        self.fps_cb.addItems(list(P.STEMS_FPS))
        self.fps_cb.setCurrentText(fmt["fps"])
        self.fps_cb.activated.connect(lambda _k: self.fmt_set(fps=self.fps_cb.currentText()))
        row.addWidget(self.fps_cb)
        row.addWidget(win.ibtn("close", "", self.close, P._ico_split(T("btn_close"))[1]))
        v.addLayout(row)
        self.tm = QTimer(self)
        self.tm.timeout.connect(self.cv.update)
        self.tm.start(300)

    def fmt_set(self, **kw):
        self.it["stems_fmt"] = dict(P.stems_fmt_clean(self.it.get("stems_fmt")), **kw)
        self.win.stems_changed(self.it)

    def rename(self, s_):
        T = self.win.T
        name, ok = QInputDialog.getText(self, T("stm_title"), T("stm_name"), text=s_["name"])
        if ok and name.strip():
            s_["name"] = name.strip()[:60]
            self.win.stems_changed(self.it, render=False)

    def menu(self, s_, gpos):
        T, it, win = self.win.T, self.it, self.win
        m = QMenu(self)
        if s_ is not None:
            stems = it["stems"]
            k = stems.index(s_)

            def set_(**kw):
                s_.update(kw)
                win.stems_changed(it)

            def replace():
                pth, _ = QFileDialog.getOpenFileName(self, T("stm_replace"))
                if pth:
                    ff = find_ffmpeg()
                    d, v_, a, img = P.stem_probe(ff, pth) if ff else (P.STEM_IMG_DUR, True, True, P.is_image(pth))
                    set_(path=pth, dur=d, has_v=v_, has_a=a, img=img)

            def start_at():
                val, ok = QInputDialog.getDouble(self, T("stm_title"), T("stm_start_q"), s_["start"], 0, 86400, 2)
                if ok:
                    set_(start=round(val, 2))

            def img_dur():
                val, ok = QInputDialog.getDouble(self, T("stm_title"), T("stm_dur_q"), s_["dur"], 0.1, 86400, 2)
                if ok:
                    set_(dur=round(val, 2))

            def move(d):
                j = max(0, min(len(stems) - 1, k + d))
                stems.insert(j, stems.pop(k))
                win.stems_changed(it)

            def dup():
                nid = max(x["id"] for x in stems) + 1
                stems.insert(k + 1, dict(s_, id=nid, color=P.STEM_COLORS[(nid - 1) % len(P.STEM_COLORS)]))
                win.stems_changed(it)

            def remove():
                stems.pop(k)
                win.stems_changed(it)
            m.addAction(T("stm_rename"), lambda: self.rename(s_))
            m.addAction(T("stm_replace"), replace)
            m.addAction(T("stm_start_q").rstrip(":") + f"  ({P.fmt_ms(s_['start'])})…", start_at)
            if s_["img"]:
                m.addAction(T("stm_dur_q").rstrip(":") + f"  ({P.fmt_ms(s_['dur'])})…", img_dur)
            a = m.addAction(T("stm_mute"), lambda: set_(mute=not s_["mute"]))
            a.setCheckable(True)
            a.setChecked(bool(s_["mute"]))
            cm = m.addMenu(T("stm_color"))
            for c in P.STEM_COLORS:
                pm = QPixmap(14, 14)
                pm.fill(QColor(c))
                cm.addAction(QIcon(pm), ("● " if c == s_["color"] else "") + c, lambda c_=c: set_(color=c_))
            a = m.addAction("▲ " + T("stm_up"), lambda: move(-1))
            a.setEnabled(k > 0)
            a = m.addAction("▼ " + T("stm_down"), lambda: move(1))
            a.setEnabled(k < len(stems) - 1)
            m.addAction(T("stm_dup"), dup)
            m.addAction(T("stm_remove"), remove)
            m.addSeparator()
        m.addAction("＋ " + T("stm_add") + "…", lambda: win.stems_add_files(it))
        m.exec(gpos)

    def closeEvent(self, e):
        self.tm.stop()
        StemsDialog._open.pop(self.it["id"], None)
        super().closeEvent(e)


class _StemsHost:
    """What the classic StemsRender needs from the app: ffmpeg, a queue to the GUI thread, the end call."""

    def __init__(self, win):
        self.win = win
        self._uiq = self

    def put(self, fn):
        self.win.ui_call.emit(fn)

    def _ffmpeg_path(self):
        return find_ffmpeg()

    def _stems_done(self, job, ok, total):
        self.win.stems_done(job, ok, total)


class MoreImports:
    """Accounts (Google, Spotify), Google Drive, Spotify Browser, RTMP input, audio capture and Stems."""

    # ---- accounts
    def account_line(self, service):
        rec = (load_cfg().get("accounts") or {}).get(service)
        if not rec:
            return ""
        return rec.get("name", "") + (" · Premium" if rec.get("product") == "premium" else "")

    def open_logins(self):
        d = LoginsDialog._inst
        if d is not None:
            d.raise_()
            d.activateWindow()
            return
        d = LoginsDialog._inst = LoginsDialog(self)
        d.show()

    def login_window(self, parent, consent=False, service="youtube"):
        T = self.T
        sp = service == "spotify"
        try:
            br = P.YtLoginBrowser(url=P.SP_LOGIN_URL if sp else ("https://www.youtube.com/" if consent else None))
        except FileNotFoundError:
            QMessageBox.warning(parent, T("yt_login_title"), T("yt_login_nobrowser"))
            return None
        except Exception as exc:
            QMessageBox.critical(parent, T("yt_login_title"), T("yt_login_fail").format(err=exc))
            return None
        d = LoginWaitDialog(self, br, service, consent)
        d.exec()
        res = d.st["result"]
        if res and not consent:
            self.store_account(service, d.st["account"])
        return res

    def yt_consent_flow(self, parent):
        res = self.login_window(parent, consent=True)
        if res:
            P.YT_COOKIES.update(P.yt_cookie_settings({"mode": "file", "browser": P.YT_COOKIES["browser"], "file": res[0]}))
            save_cfg({"yt_cookies": dict(P.YT_COOKIES)})
        return bool(res)

    def use_yt_cookie_file(self, path):
        P.YT_ANON["on"] = False
        P.YT_COOKIES.update(P.yt_cookie_settings({"mode": "file", "browser": P.YT_COOKIES["browser"], "file": path}))
        save_cfg({"yt_anon": False, "yt_cookies": dict(P.YT_COOKIES)})
        YT_CACHE.clear()

    def store_account(self, service, acc):
        T = self.T
        accs = dict(load_cfg().get("accounts") or {})
        if not acc:
            acc = {"name": T("lg_unknown_name"), "handle": ""}
        rec = {"name": acc.get("name", ""), "handle": acc.get("handle", ""), "product": acc.get("product", ""), "ts": time.time(), "photo": ""}
        png = acc.get("photo_png")
        if png:
            try:
                os.makedirs(P.ACCOUNTS_DIR, exist_ok=True)
                rec["photo"] = os.path.join(P.ACCOUNTS_DIR, service + ".png")
                with open(rec["photo"], "wb") as f:
                    f.write(png)
            except OSError:
                rec["photo"] = ""
        accs[service] = rec
        save_cfg({"accounts": accs})
        self.refresh_account_bar()
        P.diag_log(f"accounts (qt): {service} signed in as '{rec['name']}' {rec['handle']} {rec['product']}")

    def forget_account(self, service):
        accs = dict(load_cfg().get("accounts") or {})
        rec = accs.pop(service, None)
        if rec and rec.get("photo"):
            try:
                os.remove(rec["photo"])
            except OSError:
                pass
        upd = {"accounts": accs}
        if service == "spotify":
            P.sp_clear_session()
        else:
            if P.YT_COOKIES.get("mode") == "file" and P.YT_COOKIES.get("file") == P.YT_COOKIE_FILE:
                P.YT_COOKIES.update(P.yt_cookie_settings({"mode": "none"}))
                upd["yt_cookies"] = dict(P.YT_COOKIES)
            try:
                os.remove(P.YT_COOKIE_FILE)
            except OSError:
                pass
        save_cfg(upd)
        self.refresh_account_bar()

    def refresh_account_bar(self):
        lay = self.acc_bar.layout()
        while lay.count():
            w = lay.takeAt(0).widget()
            if w is not None:
                w.setParent(None)
                w.deleteLater()
        for svc, label in (("youtube", "Google"), ("spotify", "Spotify")):
            rec = (load_cfg().get("accounts") or {}).get(svc)
            if not rec:
                continue
            lb = QLabel(f"{rec.get('name', '')} · {label}")
            pm = QPixmap(rec["photo"]) if rec.get("photo") and os.path.exists(rec["photo"]) else QPixmap()
            if not pm.isNull():
                ic = QLabel()
                ic.setPixmap(pm.scaled(21, 21, Qt.KeepAspectRatio, Qt.SmoothTransformation))
                lay.addWidget(ic)
            lb.setCursor(Qt.PointingHandCursor)
            lb.mousePressEvent = lambda _e: self.open_logins()
            lay.addWidget(lb)

    # ---- Google Drive
    def open_gdrive(self):
        d = GDriveDialog._inst
        if d is not None:
            d.raise_()
            d.activateWindow()
            return
        if not P.gd_signed_in():
            if QMessageBox.question(self, self.T("gd_title"), self.T("gd_need_login")) == QMessageBox.Yes:
                self.open_logins()
            return
        d = GDriveDialog._inst = GDriveDialog(self)
        d.show()

    def gd_download_many(self, files, folder, status=None):
        T = self.T
        if getattr(self, "_gd_busy", False):
            return
        self._gd_busy = True
        q = [(f, folder) for f in files]

        def ui(msg):
            self.ui_call.emit(lambda: (status.setText(msg) if status is not None and status.isVisible() else None, self.status(msg)))

        def work():
            done = 0
            while q:
                f, fold = q.pop(0)
                nm = f.get("name") or f["id"]
                last = [0.0]

                def prog(got, total, nm=nm):
                    if time.monotonic() - last[0] > 0.5:
                        last[0] = time.monotonic()
                        pct = f" {got * 100 // total} %" if total else f" {got >> 20} MB"
                        ui(T("gd_downloading").format(n=nm, p=pct, k=len(q)))
                try:
                    p_ = P.gd_download(f, fold, prog)
                    done += 1
                    self.ui_call.emit(lambda p_=p_: self.add_files([p_]))
                except Exception as exc:
                    P.diag_log(f"google drive: «{nm}» failed ({exc})")
                    ui(T("gd_dl_err").format(n=nm, e=str(exc)[:200]))
                    time.sleep(2)
            ui(T("gd_done").format(n=done))
            self._gd_busy = False
        threading.Thread(target=work, daemon=True, name="gdrive-dl").start()

    # ---- Spotify Browser
    def add_spotify(self):
        if not find_ffmpeg():
            QMessageBox.critical(self, "Spotify", self.T("rtmp_no_ffmpeg"))
            return
        it = self._add_cap({"kind": "spotify", "device": ""}, "Spotify Browser")
        if it is not None:
            self.web_show(it)
            if not P.sp_load_session():
                self.status(self.T("spweb_nologin"))

    def spotify_options(self, it):
        T = self.T
        try:
            devs = list(P.rtmp_audio_devices(find_ffmpeg()))
        except Exception:
            devs = []
        none_lbl = T("rt_silence")
        cur = (it.get("cap") or {}).get("device") or ""
        vals = [none_lbl] + devs
        val, ok = QInputDialog.getItem(self, T("spweb_opts"), T("spweb_help"), vals, vals.index(cur) if cur in vals else 0, False)
        if ok:
            it["cap"] = P.cap_clean(dict(it.get("cap") or {"kind": "spotify"}, device="" if val == none_lbl else val))
            it["name"] = "Spotify Browser"
            self.web_reload(it)
            self.mark_dirty()

    # ---- RTMP input
    def _lan_ip(self):
        try:
            sk = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sk.connect(("10.255.255.255", 1))
            ip = sk.getsockname()[0]
            sk.close()
            return ip
        except OSError:
            return "127.0.0.1"

    def rtmp_free_port(self):
        used = {it.get("rtmp_port") for it in self.items if it.get("is_rtmp")}
        base = load_cfg().get("rtmp_port")
        p_ = base if isinstance(base, int) and not isinstance(base, bool) and 0 < base < 65000 else P.RTMP_BASE_PORT
        while p_ in used:
            p_ += 1
        return p_

    def unique_key(self, key, exclude=None):
        taken = {it["name"] for it in self.items if it.get("is_rtmp") and it["id"] != exclude}
        cand, n = key, 2
        while cand in taken:
            cand = f"{key}_{n}"
            n += 1
        return cand

    def add_rtmp(self, it=None):
        T = self.T
        if not find_ffmpeg():
            QMessageBox.critical(self, T("dlg_rtmp"), T("rtmp_no_ffmpeg"))
            return
        d = QDialog(self)
        d.setWindowTitle(T("dlg_rtmp") if it is None else T("ctx_options").rstrip("… "))
        d.setFixedWidth(540)
        v = QVBoxLayout(d)
        v.setContentsMargins(14, 14, 14, 14)
        v.addWidget(QLabel(T("rtmp_dlg_key")))
        key = QLineEdit(it["name"] if it else self.unique_key("input1"))
        v.addWidget(key)
        v.addSpacing(6)
        v.addWidget(QLabel(T("rtmp_dlg_url")))
        port = it["rtmp_port"] if it else self.rtmp_free_port()
        base = f"rtmp://{self._lan_ip()}:{port}/live"
        url = QLineEdit()
        url.setReadOnly(True)
        v.addWidget(url)
        key.textChanged.connect(lambda t_: url.setText(f"{base}/{P.sanitize_key(t_) or ''}"))
        url.setText(f"{base}/{P.sanitize_key(key.text()) or ''}")
        hl = QLabel(T("rtmp_dlg_hint"))
        hl.setWordWrap(True)
        hl.setProperty("kind", "hint")
        v.addWidget(hl)
        locked = it is not None and self.feeds.live(it)
        if locked:
            key.setEnabled(False)
            nt = QLabel(T("st_rtmp_locked"))
            nt.setStyleSheet(f"color:{P.THEMES[self.theme]['RED']};")
            nt.setWordWrap(True)
            v.addWidget(nt)
        row = QHBoxLayout()
        row.addStretch(1)
        row.addWidget(self.ibtn("check", "accent", d.accept, T("btn_apply_close") if it is not None else T("cap_add")))
        row.addWidget(self.ibtn("close", "", d.reject, P._ico_split(T("btn_close"))[1]))
        v.addLayout(row)
        key.returnPressed.connect(d.accept)
        if d.exec() != QDialog.Accepted:
            return
        k = P.sanitize_key(key.text())
        if not k:
            return
        if it is None:
            it = self._new_item("", is_rtmp=True, rtmp_port=port)
            k = self.unique_key(k)
            it["name"], it["path"] = k, f"{base}/{k}"
            self._add_item(it)
            self.feeds.start(it)
            self.status(T("st_rtmp_added").format(addr=base, rk=k))
        elif not locked and k != it["name"]:
            k = self.unique_key(k, it["id"])
            it["name"], it["path"] = k, f"{base}/{k}"
            self.web_reload(it)
            self.mark_dirty()
            self.refresh_rows()

    # ---- audio capture
    def add_stems(self):
        it = self._new_item("", name="Stems", stems=[], stems_fmt=P.stems_fmt_clean(None), dur=0.0)
        it["path"] = self.stems_out_path(it)
        self._add_item(it)
        StemsDialog.open_for(self, it)
        self.status(self.T("stm_added"))

    @property
    def stems_jobs(self):
        return self.__dict__.setdefault("_stems_jobs", {})

    def stems_out_path(self, it):
        stems = it.get("stems") or []
        fmt = P.stems_fmt_clean(it.get("stems_fmt"))
        ext = ".mp4" if any(s_["has_v"] and not s_["mute"] for s_ in stems) else ".flac"
        if not it.get("uid"):
            it["uid"] = os.urandom(5).hex()
        return os.path.join(P.app_data_dir(), "stems_cache", f"stems_{it['uid']}_{P.stems_sig(stems, fmt)}{ext}")

    def stems_ready(self, it):
        return bool(it.get("stems")) and os.path.isfile(str(it.get("path") or ""))

    def stems_changed(self, it, render=True):
        it["stems"] = P.stems_clean(it.get("stems"))
        it["dur"] = P.stems_total(it["stems"])
        it["path"] = self.stems_out_path(it)
        it["missing"] = False
        self.mark_dirty()
        self.refresh_rows()
        d = StemsDialog._open.get(it["id"])
        if d is not None:
            d.cv.update()
        if render:
            tm = self.__dict__.setdefault("_stems_after", {}).get(it["id"])
            if tm is None:
                tm = self._stems_after[it["id"]] = QTimer(self)
                tm.setSingleShot(True)
                tm.timeout.connect(lambda i=it: self.stems_render(i))
            tm.start(700)

    def stems_render(self, it):
        jobs = self.stems_jobs
        out = self.stems_out_path(it)
        it["path"] = out
        old = jobs.get(it["id"])
        if old is not None:
            if old.out == out:
                return
            old.cancel()
            jobs.pop(it["id"], None)
        use = [s_ for s_ in it.get("stems") or [] if not s_["mute"] and s_["dur"] > 0]
        if not use or os.path.isfile(out):
            return
        if not find_ffmpeg():
            self.status(self.T("stm_no_ffmpeg"))
            return
        it.pop("stems_err", None)
        jobs[it["id"]] = P.StemsRender(_StemsHost(self), it, out)

    def stems_done(self, job, ok, total):
        jobs = self.stems_jobs
        if jobs.get(job.iid) is job:
            jobs.pop(job.iid, None)
        it = self.item_by_id(job.iid)
        if it is None:
            return
        if ok:
            it["missing"] = False
            self.refresh_rows()
            self.status(self.T("stm_ready").format(name=it.get("name") or "Stems"))
            d = os.path.join(P.app_data_dir(), "stems_cache")
            keep = os.path.basename(it["path"])
            try:
                for f in os.listdir(d):
                    if f.startswith(f"stems_{it['uid']}_") and f != keep and ".part" not in f:
                        try:
                            os.remove(os.path.join(d, f))
                        except OSError:
                            pass
            except OSError:
                pass
        else:
            it["stems_err"] = job.error
            P.diag_log(f"stems render failed: {job.error}")
            self.status(self.T("stm_failed").format(e=job.error))
        dlg = StemsDialog._open.get(it["id"])
        if dlg is not None:
            dlg.cv.update()

    def stems_add_files(self, it, paths=None):
        if not paths:
            paths, _ = QFileDialog.getOpenFileNames(self, self.T("stm_add"))
        if not paths:
            return
        ff = find_ffmpeg()

        def probe(ps=list(paths)):
            res = []
            for p_ in ps:
                d, v_, a, img = P.stem_probe(ff, p_) if ff else (P.STEM_IMG_DUR if P.is_image(p_) else 0.0, True, True, P.is_image(p_))
                res.append((p_, d, v_, a, img))
            self.ui_call.emit(lambda: done(res))

        def done(res):
            cur = list(it.get("stems") or [])
            for p_, d, v_, a, img in res:
                if d <= 0 and not img:
                    self.status(self.T("stm_unreadable").format(name=os.path.basename(p_)))
                    continue
                nid = max([x["id"] for x in cur] + [0]) + 1
                cur.append({"id": nid, "name": os.path.splitext(os.path.basename(p_))[0], "path": p_, "start": 0.0, "dur": d,
                            "img": img, "has_v": v_, "has_a": a, "color": P.STEM_COLORS[(nid - 1) % len(P.STEM_COLORS)]})
            it["stems"] = cur
            self.stems_changed(it)
        self.status(self.T("stm_reading"))
        threading.Thread(target=probe, daemon=True).start()


class TapComp:
    """What the classic VCProducer reads from an output (its 2-deck compositor's read-back): here the Qt Output Tap, as RGB rows
    from the bottom up at the participants' size."""

    def __init__(self, win, card):
        self.win, self.card, self.keys = win, card, set()
        self.tap_frames = self

    def tap(self, w=None, h=None, fps=None, fmt=None, key=None):
        on = w is not None
        if on:
            self.keys.add(key)
        else:
            self.keys.discard(key)
        self.win.ui_call.emit(lambda: self.card.tap.use("vcall", bool(self.keys)))

    def get(self, key, default=None):
        s = self.card.tap._slot
        if s is None or key not in self.keys:
            return default
        cache = getattr(self, "_c", None)
        if cache is not None and cache[0] is s:
            return cache[1]
        from PIL import Image
        fr = s[0]
        im = Image.fromarray(np.ascontiguousarray(fr[:, :, 2::-1]))
        if im.size != (P.VC_FEED_W, P.VC_FEED_H):
            im = im.resize((P.VC_FEED_W, P.VC_FEED_H), Image.BILINEAR)
        im = im.transpose(Image.FLIP_TOP_BOTTOM)
        res = (P.VC_FEED_W, P.VC_FEED_H, im.tobytes(), id(s))
        self._c = (s, res)
        return res


def jpeg_pixmap(data, w, h, fill=False):
    """A JPEG (bytes) as a QPixmap of w x h: fitted with black bars, or filling it (cut)."""
    img = QImage.fromData(data, "JPEG")
    if img.isNull():
        return None
    mode = Qt.KeepAspectRatioByExpanding if fill else Qt.KeepAspectRatio
    sc = img.scaled(w, h, mode, Qt.SmoothTransformation)
    out = QPixmap(w, h)
    out.fill(QColor("black"))
    p = QPainter(out)
    p.drawImage(int((w - sc.width()) / 2), int((h - sc.height()) / 2), sc)
    p.end()
    return out


def qr_pixmap(text, px):
    pm = QPixmap(px, px)
    pm.fill(QColor("white"))
    if not text:
        return pm
    try:
        m = P.qr_matrix(text)
    except ValueError:
        return pm
    n = len(m) + 8
    sc = px / n
    p = QPainter(pm)
    for y, row in enumerate(m):
        for x, on in enumerate(row):
            if on:
                p.fillRect(QRectF((x + 4) * sc, (y + 4) * sc, sc + 0.6, sc + 0.6), QColor("black"))
    p.end()
    return pm


class Pill(QLabel):
    """The video-call window's small round buttons (the classic «pills»: normal / accent / green / red / warn)."""
    COLS = {"norm": ("#3b4250", "#4a5262"), "accent": ("#3d8bfd", "#6aa2ff"), "green": ("#2e7d32", "#3c9a41"),
            "red": ("#c62828", "#dc3b3b"), "warn": ("#b26a00", "#c98110")}

    def __init__(self, text, fn, kind="norm", small=False):
        super().__init__(text)
        self.fn, self.kind, self.small = fn, kind, small
        self.setCursor(Qt.PointingHandCursor)
        self._style(False)

    def _style(self, hot):
        c = self.COLS[self.kind][1 if hot else 0]
        self.setStyleSheet(f"background:{c}; color:white; font-weight:bold; border-radius:4px; "
                           f"padding:{'3px 7px' if self.small else '5px 11px'}; font-size:{'8' if self.small else '10'}pt;")

    def set(self, text=None, kind=None):
        if kind is not None and kind != self.kind:
            self.kind = kind
            self._style(False)
        if text is not None and self.text() != text:
            self.setText(text)

    def enterEvent(self, e):
        self._style(True)

    def leaveEvent(self, e):
        self._style(False)

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            self.fn()


class VcLevel(QWidget):
    def __init__(self, h=6):
        super().__init__()
        self.setFixedHeight(h)
        self.v = 0.0

    def set(self, v):
        v = v if v > self.v else self.v * 0.85
        if abs(v - self.v) > 0.004:
            self.v = v
            self.update()

    def paintEvent(self, e):
        p = QPainter(self)
        p.fillRect(self.rect(), QColor("#15171c"))
        col = "#e5534b" if self.v > 0.9 else ("#e3b341" if self.v > 0.7 else "#3ecf6e")
        p.fillRect(QRectF(0, 0, self.width() * self.v, self.height()), QColor(col))
        p.end()


class VcCard(QFrame):
    """One participant's small window (the classic card): picture, sound level, name (click: rename), state and its buttons."""

    def __init__(self, dlg, pid, big=False):
        super().__init__()
        self.dlg, self.pid, self.big = dlg, pid, big
        T = dlg.win.T
        th = P.THEMES[dlg.win.theme]
        self.th = th
        self.setStyleSheet(f"VcCard{{background:{th['PANEL']}; border:2px solid {th['PANEL']};}}")
        v = QVBoxLayout(self)
        v.setContentsMargins(6, 6, 6, 6)
        v.setSpacing(3)
        self.W, self.H = (dlg.big_w, dlg.big_h) if big else (320, 180)
        self.pic = QLabel(T("vc_no_video"))
        self.pic.setAlignment(Qt.AlignCenter)
        self.pic.setFixedSize(self.W, self.H)
        self.pic.setStyleSheet("background:black; color:#8a8f99;")
        self.pic.setCursor(Qt.PointingHandCursor)
        self.pic.mousePressEvent = lambda e: self.dlg.set_focus(pid) if e.button() == Qt.LeftButton else None
        self.pic.mouseDoubleClickEvent = lambda _e: (not dlg.win.vc_items_of(pid)) and dlg.win.vc_add(pid)
        v.addWidget(self.pic)
        self.lv = VcLevel()
        v.addWidget(self.lv)
        info = QHBoxLayout()
        self.name = QLabel("")
        self.name.setStyleSheet(f"font-weight:bold; font-size:{'12' if big else '11'}pt;")
        self.name.setCursor(Qt.PointingHandCursor)
        self.name.mousePressEvent = lambda _e: self.dlg.p_rename(pid)
        info.addWidget(self.name)
        info.addStretch(1)
        self.st = QLabel("")
        self.st.setProperty("kind", "hint")
        self.st.setWordWrap(True)
        self.st.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.st.setMaximumWidth(self.W - 120)
        info.addWidget(self.st)
        v.addLayout(info)
        srv, win = dlg.srv, dlg.win
        self.row = QWidget()
        r = QHBoxLayout(self.row)
        r.setContentsMargins(0, 0, 0, 0)
        small = not big
        self.b_talk = Pill(T("vc_t_talk"), lambda: (win.vc_talk(pid), dlg.refresh()), small=small)
        self.b_mic = Pill(T("vc_t_mute"), lambda: win.vc_mute(pid, not (srv.snapshot()[0].get(pid) or {}).get("opmute")), small=small)
        self.b_vid = Pill(T("vc_t_vid_off"), lambda: (srv.set_opvideo(pid, not (srv.snapshot()[0].get(pid) or {}).get("opvideo")),
                                                    dlg.refresh()), small=small)
        self.b_list = Pill(T("vc_t_add"), lambda: (win.vc_remove(pid) if win.vc_items_of(pid) else win.vc_add(pid), dlg.refresh()),
                           "green", small=small)
        for b in (self.b_talk, self.b_vid, self.b_mic):
            r.addWidget(b)
        r.addStretch(1)
        r.addWidget(self.b_list)
        v.addWidget(self.row)
        self.row2 = QWidget()
        r2 = QHBoxLayout(self.row2)
        r2.setContentsMargins(0, 0, 0, 0)
        self.b_back = Pill(T("vc_back_room"), lambda: win.vc_backroom(pid), "warn", small=small)
        self.b_end = Pill(T("vc_end_call"), lambda: win.vc_end_call(pid), "red", small=small)
        r2.addWidget(self.b_back)
        r2.addStretch(1)
        r2.addWidget(self.b_end)
        v.addWidget(self.row2)
        self.seq, self.mode, self.lvv = -1, None, 0.0
        self.setContextMenuPolicy(Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(lambda pos: dlg.menu_for(pid, self.mapToGlobal(pos)))

    def style(self, p, talk, op):
        T, th, srv = self.dlg.win.T, self.th, self.dlg.srv
        if op:                                          # the clicked participant's card shows the operator instead
            self.name.setText(srv.op_name or T("vc_operator"))
            self.st.setText("")
            self.row.hide()
            self.row2.hide()
            self.setStyleSheet(f"VcCard{{background:{th['PANEL']}; border:2px solid {th['PANEL']};}}")
            return
        self.row.show()
        self.row2.show()
        self.name.setText(p["name"] + "  ✎")
        conn = {"connected": T("vc_c_ok")}.get(p.get("conn"), T("vc_c_wait"))
        if p.get("conn") == "connected":
            conn += " (WebRTC)" if p.get("via") == "rtc" else " (relay)"
        mic = T("vc_m_op") if p["opmute"] else (T("vc_m_self") if p["selfmute"] else "")
        vid_off = T("vc_v_self") if p.get("selfvideo") else ""
        self.st.setText("  •  ".join(x for x in (conn, mic, vid_off, T("vc_t_listed") if p["listed"] else "") if x))
        on_talk = talk in ("all", self.pid)
        self.b_talk.set(("● " if on_talk else "") + T("vc_t_talk"), "accent" if on_talk else "norm")
        self.b_mic.set(T("vc_t_unmute") if p["opmute"] else T("vc_t_mute"), "red" if p["opmute"] else "norm")
        self.b_list.set(T("vc_t_remove") if p["listed"] else T("vc_t_add"), "norm" if p["listed"] else "green")
        grp = bool(srv.group)
        self.b_talk.setVisible(not grp)
        self.b_vid.setVisible(grp)
        if grp:
            self.b_vid.set(T("vc_t_vid_on" if p.get("opvideo") else "vc_t_vid_off"), "red" if p.get("opvideo") else "norm")
        self.b_back.setVisible(bool(p["listed"]))
        if p["listed"]:
            self.b_back.set(T("vc_back_list" if p.get("backroom") else "vc_back_room"))
        col = th["ACCENT"] if on_talk else (th["GREEN"] if p["listed"] else th["PANEL"])
        self.setStyleSheet(f"VcCard{{background:{th['PANEL']}; border:2px solid {col};}}")


class VCallDialog(QDialog):
    """«Video-Call» (the classic window): the room's title, password, simple / group call, the public link and its QR code, what the
    participants receive (camera / microphone / an output / an item), the operator's picture and buttons, one card per participant,
    and the buttons for everyone."""
    _inst = None

    def __init__(self, win, srv):
        super().__init__(win, Qt.Window)
        self.win, self.srv = win, srv
        T = win.T
        self.setWindowTitle(T("vc_title"))
        self.resize(1180, 800)
        self.setMinimumSize(900, 560)
        self.big_w, self.big_h = 640, 360
        v = QVBoxLayout(self)
        v.setContentsMargins(12, 12, 12, 12)
        head = QHBoxLayout()
        hl = QVBoxLayout()
        trow = QHBoxLayout()
        trow.addWidget(QLabel(T("vc_room_title")))
        self.title_e = QLineEdit(srv.title)
        self.title_e.setFixedWidth(330)
        self.title_e.editingFinished.connect(self.title_set)
        trow.addWidget(self.title_e)
        th_ = QLabel(T("vc_room_title_hint"))
        th_.setProperty("kind", "hint")
        trow.addWidget(th_)
        self.pw_on = QCheckBox(T("vc_pw"))
        self.pw_on.setChecked(srv.pw_on)
        self.pw_on.toggled.connect(lambda _x: self.pw_apply())
        trow.addSpacing(12)
        trow.addWidget(self.pw_on)
        self.pw_e = QLineEdit(srv.pw)
        self.pw_e.setFixedWidth(100)
        self.pw_e.setEnabled(srv.pw_on)
        self.pw_e.editingFinished.connect(lambda: self.pw_on.isChecked() and self.pw_apply())
        trow.addWidget(self.pw_e)
        if getattr(getattr(win, "_vc_engine", None), "rtc", None) is None:
            rl = QLabel(T("vc_rtc_off"))
            rl.setProperty("kind", "hint")
            trow.addWidget(rl)
        trow.addStretch(1)
        hl.addLayout(trow)
        from PySide6.QtWidgets import QRadioButton, QButtonGroup
        mrow = QHBoxLayout()
        self.rb_simple, self.rb_group = QRadioButton(T("vc_mode_simple_l")), QRadioButton(T("vc_mode_group_l"))
        grp = QButtonGroup(self)
        for r_ in (self.rb_simple, self.rb_group):
            grp.addButton(r_)
            mrow.addWidget(r_)
        (self.rb_group if srv.group else self.rb_simple).setChecked(True)
        self.rb_group.toggled.connect(lambda on: win.vc_set_group(on) if on != bool(srv.group) else None)
        mrow.addStretch(1)
        hl.addLayout(mrow)
        lrow = QHBoxLayout()
        lrow.addWidget(QLabel(T("vc_link")))
        self.link_e = QLineEdit()
        self.link_e.setReadOnly(True)
        self.link_e.setContextMenuPolicy(Qt.CustomContextMenu)
        self.link_e.customContextMenuRequested.connect(lambda pos: self.link_menu(self.link_e.mapToGlobal(pos)))
        lrow.addWidget(self.link_e, 1)
        lrow.addWidget(win.ibtn("send", "accent", win.vc_send_link, T("vc_send_link")))
        hl.addLayout(lrow)
        self.st_lbl = QLabel("")
        self.st_lbl.setWordWrap(True)
        self.st_lbl.setProperty("kind", "hint")
        hl.addWidget(self.st_lbl)
        srow = QHBoxLayout()
        srow.addWidget(QLabel(T("vc_src_to")))
        self.src_cb, self.src_map = {}, {}
        for kind in ("video", "audio"):
            srow.addSpacing(10)
            srow.addWidget(QLabel(T("vc_src_" + kind)))
            cb = QComboBox()
            cb.setMinimumWidth(260)
            cb.activated.connect(lambda _i, k=kind, c=cb: self.src_chosen(k, c))
            srow.addWidget(cb)
            self.src_cb[kind] = cb
        srow.addStretch(1)
        hl.addLayout(srow)
        head.addLayout(hl, 1)
        self.qr = QLabel()
        self.qr.setFixedSize(128, 128)
        self.qr.setCursor(Qt.PointingHandCursor)
        self.qr.mousePressEvent = lambda e: win.vc_send_link() if e.button() == Qt.LeftButton else self.link_menu(e.globalPosition().toPoint())
        self.qr_text = None
        head.addWidget(self.qr, 0, Qt.AlignTop)
        v.addLayout(head)
        mainf = QHBoxLayout()
        v.addLayout(mainf, 1)
        self.left = QVBoxLayout()
        self.pv_title = QLabel(T("vc_prev_title"))
        self.pv_title.setStyleSheet("font-weight:bold;")
        self.left.addWidget(self.pv_title)
        th = P.THEMES[win.theme]
        self.opf = QFrame()
        self.opf.setObjectName("opf")
        self.opf.setStyleSheet(f"#opf{{background:{th['PANEL']}; border:2px solid {th['PANEL']};}}")
        ov = QVBoxLayout(self.opf)
        ov.setContentsMargins(6, 6, 6, 6)
        self.pv = QLabel(T("vc_prev_none"))
        self.pv.setAlignment(Qt.AlignCenter)
        self.pv.setFixedSize(self.big_w, self.big_h)
        self.pv.setStyleSheet("background:black; color:#8a8f99;")
        ov.addWidget(self.pv)
        self.op_lv = VcLevel(8)
        ov.addWidget(self.op_lv)
        oi = QHBoxLayout()
        if not srv.op_name and load_cfg().get("vc_op_name"):
            srv.set_op_name(load_cfg().get("vc_op_name"))
        self.op_name = QLabel("")
        self.op_name.setStyleSheet("font-weight:bold; font-size:13pt;")
        self.op_name.setCursor(Qt.PointingHandCursor)
        self.op_name.mousePressEvent = lambda _e: self.op_rename()
        oi.addWidget(self.op_name)
        oi.addStretch(1)
        self.op_st = QLabel("")
        self.op_st.setProperty("kind", "hint")
        oi.addWidget(self.op_st)
        ov.addLayout(oi)
        orow = QHBoxLayout()
        self.op_talk = Pill(T("vc_talk_all"), lambda: (win.vc_talk_off() if srv.snapshot()[1] == "all" else win.vc_talk("all"),
                                                      self.refresh()))
        self.op_mic = Pill(T("vc_op_mic_off"), lambda: (win.vc_op_toggle("audio"), self.refresh()))
        self.op_cam = Pill(T("vc_op_cam_off"), lambda: (win.vc_op_toggle("video"), self.refresh()))
        for b in (self.op_talk, self.op_mic, self.op_cam):
            orow.addWidget(b)
        orow.addStretch(1)
        ov.addLayout(orow)
        self.left.addWidget(self.opf, 0, Qt.AlignLeft | Qt.AlignTop)
        self.left.addStretch(1)
        lw = QWidget()
        lw.setLayout(self.left)
        mainf.addWidget(lw, 1)
        self.sc = QScrollArea()
        self.sc.setWidgetResizable(True)
        self.sc.setFixedWidth(360)
        self.grid_w = QWidget()
        self.grid = QVBoxLayout(self.grid_w)
        self.grid.setContentsMargins(4, 4, 4, 4)
        self.empty = QLabel(T("vc_empty"))
        self.empty.setAlignment(Qt.AlignCenter)
        self.empty.setWordWrap(True)
        self.empty.setProperty("kind", "hint")
        self.grid.addWidget(self.empty)
        self.grid.addStretch(1)
        self.sc.setWidget(self.grid_w)
        mainf.addWidget(self.sc)
        r1 = FlowLayout(None, 6, 4)
        bw = QWidget()
        bw.setLayout(r1)
        self.talk_all = win.ibtn("record_voice_over", "", lambda: (win.vc_talk("all"), self.refresh()), T("vc_talk_all"))
        r1.addWidget(self.talk_all)
        for ic, key, fn in (("mic_off", "vc_mic_off", win.vc_talk_off), ("volume_off", "vc_mute_all", lambda: win.vc_mute(None, True)),
                            ("volume_up", "vc_unmute_all", lambda: win.vc_mute(None, False)), ("playlist_add", "vc_add_all", win.vc_add_all)):
            r1.addWidget(win.ibtn(ic, "", fn, T(key)))
        self.b_gadd = win.ibtn("grid_view", "", lambda: (win.vc_remove_group() if win.vc_items_of("pgroup") else win.vc_add_group(),
                                                           self.refresh()), T("vc_group_add"))
        r1.addWidget(self.b_gadd)
        self.listen = QCheckBox(T("vc_listen"))
        self.listen.setChecked(getattr(getattr(win, "_vc_engine", None), "listen", True))
        self.listen.toggled.connect(lambda on: setattr(win._vc_engine, "listen", bool(on)) if getattr(win, "_vc_engine", None) else None)
        r1.addWidget(self.listen)
        self.names = QCheckBox(T("vc_names_air"))
        self.names.setChecked(bool(load_cfg().get("vc_names_on_air", False)))
        srv.names_on_air = self.names.isChecked()
        self.names.toggled.connect(self.names_set)
        r1.addWidget(self.names)
        r1.addWidget(win.ibtn("dashboard", "", win.vc_layout_editor, T("vc_layout_btn")))
        v.addWidget(bw)
        self.cards, self.focus, self.bigc = {}, None, None
        self.tm = QTimer(self)
        self.tm.timeout.connect(self.loop)
        self.tm.start(700)
        self.ptm = QTimer(self)
        self.ptm.timeout.connect(self.pictures)
        self.ptm.start(40)
        self.pv_seq = -1
        self.refresh()

    # ---- header
    def title_set(self):
        if self.title_e.text().strip() != self.srv.title:
            self.srv.set_title(self.title_e.text())
            self.win.status(self.win.T("vc_title_set").format(t=self.srv.title or "—"))

    def pw_apply(self):
        import random
        on = self.pw_on.isChecked()
        if on and not self.pw_e.text().strip():
            self.pw_e.setText("".join(random.choice("23456789abcdefghjkmnpqrstuvwxyz") for _ in range(6)))
        self.srv.set_password(on, self.pw_e.text())
        self.pw_e.setEnabled(on)
        self.win.status(self.win.T("vc_pw_set").format(p=self.srv.pw) if on else self.win.T("vc_pw_off"))

    def link_menu(self, gpos):
        m = QMenu(self)
        m.addAction(self.win.T("vc_copy"), self.win.vc_copy_link)
        m.addAction(self.win.T("vc_send_link"), self.win.vc_send_link)
        m.exec(gpos)

    def src_chosen(self, kind, cb):
        key = self.src_map.get(kind, {}).get(cb.currentText())
        if key is not None and key != self.srv.choice.get(kind):
            self.win.vc_set_src(kind, key)

    def names_set(self, on):
        save_cfg({"vc_names_on_air": bool(on)})
        self.srv.names_on_air = bool(on)
        self.win.vc_names_tick()

    def op_rename(self):
        T = self.win.T
        nm, ok = QInputDialog.getText(self, T("vc_rename_t"), T("vc_rename_op"), text=self.srv.op_name or T("vc_operator"))
        if ok:
            nm = nm.strip()[:40]
            save_cfg({"vc_op_name": nm})
            self.srv.set_op_name(nm)
            self.refresh()

    def p_rename(self, pid):
        T = self.win.T
        p = self.srv.snapshot()[0].get(pid)
        if p is None:
            return
        nm, ok = QInputDialog.getText(self, T("vc_rename_t"), T("vc_rename_p"), text=p.get("name", ""))
        if ok and nm.strip():
            self.srv.rename(pid, nm)
            self.refresh()

    def menu_for(self, pid, gpos):
        T, win, srv = self.win.T, self.win, self.srv
        parts, talk = srv.snapshot()
        p = parts.get(pid)
        if p is None:
            return
        m = QMenu(self)
        m.addAction(("✓  " if talk == pid else "") + T("vc_talk_one"), lambda: win.vc_talk(pid))
        m.addAction(T("vc_unmute_one") if p["opmute"] else T("vc_mute_one"), lambda: win.vc_mute(pid, not p["opmute"]))
        m.addSeparator()
        if win.vc_items_of(pid):
            m.addAction(T("vc_remove_one"), lambda: win.vc_remove(pid))
        else:
            m.addAction(T("vc_add_one"), lambda: win.vc_add(pid))
        its = win.vc_items_of(pid)
        m.addSeparator()
        for key, lab in (("fh", "co_flip_h"), ("fv", "co_flip_v")):
            on = bool(its) and all((it.get("xf") or {}).get(key) for it in its)
            a = m.addAction(T(lab), lambda k=key, v_=not on, its=its: win.items_flip(its, k, v_))
            a.setCheckable(True)
            a.setChecked(on)
            a.setEnabled(bool(its))
        m.addSeparator()
        m.addAction(T("vc_rename_m"), lambda: self.p_rename(pid))
        m.addSeparator()
        m.addAction(T("vc_kick"), lambda: win.vc_kick(pid))
        m.exec(gpos)

    def set_focus(self, pid):
        self.focus = None if self.focus == pid else pid
        if self.bigc is not None:
            self.bigc.setParent(None)
            self.bigc.deleteLater()
            self.bigc = None
        self.pv_seq = -1
        if self.focus:
            self.opf.hide()
            self.pv_title.hide()
            self.bigc = VcCard(self, self.focus, True)
            self.left.insertWidget(0, self.bigc, 0, Qt.AlignLeft | Qt.AlignTop)
        else:
            self.pv_title.show()
            self.opf.show()
        for c in self.cards.values():
            c.seq, c.mode = -1, None
        self.refresh()

    # ---- state
    def loop(self):
        self.win.vc_ensure_hub()
        self.refresh()

    def refresh(self):
        win, srv, T = self.win, self.srv, self.win.T
        th = P.THEMES[win.theme]
        link = srv.link()
        self.link_e.setText(link or T("vc_link_wait"))
        if self.qr_text != link:
            self.qr_text = link
            self.qr.setPixmap(qr_pixmap(link, 128))
        eng = getattr(win, "_vc_engine", None)
        parts, talk = srv.snapshot()
        prods = win.__dict__.get("_vc_prod", {})

        def fmt(kind, last):
            pr = prods.get(kind)
            if srv.choice.get(kind) == "none" or pr is None:
                return T("vc_send_none")
            if pr.error:
                return T("vc_send_err").format(err=pr.error[:70])
            if not parts:
                return T("vc_send_ready")
            return T("vc_send_ok") if time.time() - last < 3 else T("vc_send_wait")
        send_txt = ("   •   " + T("vc_sending").format(v=fmt("video", eng.v_last if eng else 0), a=fmt("audio", eng.a_last if eng else 0))
                    + ("" if talk != "off" else "  " + T("vc_audio_gated")))
        base = {"ok": T("vc_st_ok"), "download": T("vc_st_dl"),
                "error": T("vc_st_err").format(err=srv.tunnel_err or "?")}.get(srv.tunnel_state, T("vc_st_wait"))
        self.st_lbl.setText(base + send_txt)
        win.vc_sync_listed()
        for pid in list(self.cards):
            if pid not in parts:
                c = self.cards.pop(pid)
                c.setParent(None)
                c.deleteLater()
        for pid, p in sorted(parts.items(), key=lambda kv: kv[1].get("t0", 0)):
            c = self.cards.get(pid)
            if c is None:
                c = self.cards[pid] = VcCard(self, pid)
                self.grid.insertWidget(self.grid.count() - 1, c)
            c.style(p, talk, pid == self.focus)
            if self.bigc is not None and pid == self.focus:
                self.bigc.style(p, talk, False)
        self.empty.setVisible(not parts)
        for kind, cb in self.src_cb.items():
            opts = win.vc_src_options(kind)
            self.src_map[kind] = {lab: key for key, lab in opts}
            labels = [lab for _k, lab in opts]
            if [cb.itemText(i) for i in range(cb.count())] != labels:
                cb.blockSignals(True)
                cb.clear()
                cb.addItems(labels)
                cb.blockSignals(False)
            cur = next((lab for key, lab in opts if key == srv.choice.get(kind)), T("vc_src_none"))
            if cb.currentText() != cur and cur in labels:
                cb.setCurrentText(cur)
        win._decorate(self.talk_all, ("● " if talk == "all" else "") + T("vc_talk_all"), "")
        cam_on = srv.choice.get("video") not in (None, "", "none")
        mic_on = srv.choice.get("audio") not in (None, "", "none")
        names = {k: v_["name"] for k, v_ in parts.items()}
        who = (T("vc_op_to_all") if talk == "all" else names.get(talk, "") if talk not in ("off", None, "") else T("vc_op_to_none"))
        self.op_name.setText((srv.op_name or T("vc_operator")) + "  ✎")
        self.op_st.setText("  •  ".join(x for x in (T("vc_op_talking").format(who=who) if mic_on else T("vc_op_mic_is_off"),
                                                     "" if cam_on else T("vc_op_cam_is_off"), T("vc_op_n").format(n=len(parts))) if x))
        self.op_talk.set(("● " if talk == "all" else "") + T("vc_talk_all"), "accent" if talk == "all" else "norm")
        self.op_mic.set(T("vc_op_mic_on" if not mic_on else "vc_op_mic_off"), "red" if not mic_on else "norm")
        self.op_cam.set(T("vc_op_cam_on" if not cam_on else "vc_op_cam_off"), "red" if not cam_on else "norm")
        col = th["ACCENT"] if (talk not in ("off", None, "") and mic_on) else th["PANEL"]
        self.opf.setStyleSheet(f"#opf{{background:{th['PANEL']}; border:2px solid {col};}}")
        self.b_gadd.setText(T("vc_group_rm" if win.vc_items_of("pgroup") else "vc_group_add"))
        self.b_gadd.setVisible(bool(srv.group or win.vc_items_of("pgroup")))
        if self.rb_group.isChecked() != bool(srv.group):
            self.rb_group.blockSignals(True)
            (self.rb_group if srv.group else self.rb_simple).setChecked(True)
            self.rb_group.blockSignals(False)

    # ---- pictures (small JPEGs the room receives) and sound levels
    def pictures(self):
        srv, win, T = self.srv, self.win, self.win.T
        fd = srv.gfeed if srv.group else srv.feed
        fj, fs = fd.jpeg, fd.jseq
        fp = self.focus
        if fp is not None and fp not in self.cards:
            self.set_focus(fp)
            fp = None
        no_op = ((srv.src.get("video", {}) or {}).get("kind") == "none" and not srv.group) or fj is None
        lmsg = {pid: bool(p["listed"] and not p.get("backroom")) for pid, p in srv.snapshot()[0].items()}

        def put_op(lbl, holder, w, h):
            if no_op:
                if holder.get("seq") != -2:
                    lbl.setPixmap(QPixmap())
                    lbl.setText(T("vc_prev_none"))
                    holder["seq"] = -2
            elif fs != holder.get("seq"):
                pm = jpeg_pixmap(fj, w, h)
                if pm is not None:
                    holder["seq"] = fs
                    lbl.setPixmap(pm)

        def put_pt(lbl, holder, pid, w, h, fill):
            if lmsg.get(pid):
                if holder.get("seq") != -3:
                    lbl.setPixmap(QPixmap())
                    lbl.setText(T("vc_in_list"))
                    holder["seq"] = -3
                return
            th = srv.thumbs.get(pid)
            if th is None or time.time() - th[2] > 3:
                if holder.get("seq") not in (-1,):
                    lbl.setPixmap(QPixmap())
                    lbl.setText(T("vc_no_video"))
                    holder["seq"] = -1
            elif th[1] != holder.get("seq"):
                pm = jpeg_pixmap(th[0], w, h, fill)
                if pm is not None:
                    holder["seq"] = th[1]
                    lbl.setPixmap(pm)
        if not hasattr(self, "_pvh"):
            self._pvh = {}
        if fp is None:
            put_op(self.pv, self._pvh, self.big_w, self.big_h)
        elif self.bigc is not None:
            put_pt(self.bigc.pic, self.bigc.__dict__, fp, self.bigc.W, self.bigc.H, False)
        for pid, c in self.cards.items():
            mode = "op" if pid == fp else "pt"
            if c.mode != mode:
                c.mode, c.seq = mode, -9
            if mode == "op":
                put_op(c.pic, c.__dict__, c.W, c.H)
            else:
                put_pt(c.pic, c.__dict__, pid, c.W, c.H, True)
        eng = getattr(win, "_vc_engine", None)
        lvs = getattr(eng, "levels", {}) if eng is not None else {}
        tnow = time.monotonic()
        olv, ott = getattr(eng, "op_level", (0.0, 0.0)) if eng is not None else (0.0, 0.0)
        self.op_lv.set(0.0 if tnow - ott > 0.3 or (srv.choice.get("audio") or "none") == "none" else min(1.0, olv ** 0.5))
        parts = srv.snapshot()[0]
        for pid, c in self.cards.items():
            lv, tt = lvs.get(pid, (0.0, 0.0))
            pp = parts.get(pid) or {}
            c.lv.set(0.0 if (tnow - tt > 0.3 or pp.get("opmute") or pp.get("selfmute")) else min(1.0, lv ** 0.5))

    def closeEvent(self, e):
        self.tm.stop()
        self.ptm.stop()
        VCallDialog._inst = None
        super().closeEvent(e)


class VcLayoutCanvas(QWidget):
    SW, SH = 768, 432

    def __init__(self, dlg):
        super().__init__()
        self.dlg = dlg
        self.setFixedSize(self.SW, self.SH)
        self.drag, self.ghost = None, None
        self.cache = {}
        self.setAcceptDrops(True)

    def paintEvent(self, e):
        d = self.dlg
        th = P.THEMES[d.win.theme]
        p = QPainter(self)
        p.fillRect(self.rect(), QColor("black"))
        p.setPen(QColor("#1c1f26"))
        for g in (1 / 3, 2 / 3):
            p.drawLine(QPointF(g * self.SW, 0), QPointF(g * self.SW, self.SH))
            p.drawLine(QPointF(0, g * self.SH), QPointF(self.SW, g * self.SH))
        names = dict(d.sources())
        f = QFont(P.UI_FONT)
        f.setPointSize(9)
        f.setBold(True)
        p.setFont(f)
        for b in d.boxes:
            r = QRectF(b["x"] * self.SW, b["y"] * self.SH, max(4, b["w"] * self.SW), max(4, b["h"] * self.SH))
            p.fillRect(r, QColor("#14161b"))
            pm = d.photo(b["k"], int(r.width()), int(r.height()), self.cache)
            if pm is not None:
                p.drawPixmap(r.topLeft(), pm)
            sel = self.drag is not None and self.drag.get("b") is b
            p.setPen(QPen(QColor(th["ACCENT"] if sel else "#8a8f99"), 2 if sel else 1))
            p.setBrush(Qt.NoBrush)
            p.drawRect(r)
            nm = names.get(b["k"], "?")
            p.fillRect(QRectF(r.x() + 4, r.y() + 4, 10 + 7 * len(nm), 18), QColor("black"))
            p.setPen(QColor("white"))
            p.drawText(QPointF(r.x() + 7, r.y() + 17), nm)
            p.fillRect(QRectF(r.right() - 12, r.bottom() - 12, 12, 12), QColor(th["ACCENT"]))
        if self.ghost is not None:
            gx, gy = self.ghost
            p.setPen(QPen(QColor(th["ACCENT"]), 2, Qt.DashLine))
            p.drawRect(QRectF(gx - 0.2 * self.SW, gy - 0.2 * self.SH, 0.4 * self.SW, 0.4 * self.SH))
        p.end()

    def hit(self, x, y):
        for b in reversed(self.dlg.boxes):
            x0, y0, x1, y1 = b["x"] * self.SW, b["y"] * self.SH, (b["x"] + b["w"]) * self.SW, (b["y"] + b["h"]) * self.SH
            if x0 <= x <= x1 and y0 <= y <= y1:
                return b, (x >= x1 - 14 and y >= y1 - 14)
        return None, False

    def mousePressEvent(self, e):
        x, y = e.position().x(), e.position().y()
        b, corner = self.hit(x, y)
        if e.button() == Qt.RightButton:
            if b is not None:
                self.dlg.menu(b, e.globalPosition().toPoint())
            return
        self.drag = None if b is None else {"b": b, "mode": "size" if corner else "move", "x": x, "y": y, "o": dict(b)}
        self.update()

    @staticmethod
    def snap(v):
        for t_ in (0.0, 0.5, 1.0, 1 / 3, 2 / 3):
            if abs(v - t_) < 0.015:
                return t_
        return v

    @staticmethod
    def clamp(b):
        b["w"] = max(0.05, min(1.0, b["w"]))
        b["h"] = max(0.05, min(1.0, b["h"]))
        b["x"] = max(0.0, min(1.0 - b["w"], b["x"]))
        b["y"] = max(0.0, min(1.0 - b["h"], b["y"]))

    def mouseMoveEvent(self, e):
        d = self.drag
        if d is None:
            return
        b, o = d["b"], d["o"]
        dx, dy = (e.position().x() - d["x"]) / self.SW, (e.position().y() - d["y"]) / self.SH
        sn = self.snap
        if d["mode"] == "move":
            b["x"], b["y"] = o["x"] + dx, o["y"] + dy
            self.clamp(b)
            nx, ny, ex, ey = sn(b["x"]), sn(b["y"]), sn(b["x"] + b["w"]), sn(b["y"] + b["h"])
            b["x"] = nx if nx != b["x"] else (ex - b["w"] if ex != b["x"] + b["w"] else b["x"])
            b["y"] = ny if ny != b["y"] else (ey - b["h"] if ey != b["y"] + b["h"] else b["y"])
        else:
            keep = self.dlg.keep.isChecked()
            b["w"] = sn(o["x"] + max(0.05, o["w"] + dx)) - o["x"]
            b["h"] = b["w"] if keep else sn(o["y"] + max(0.05, o["h"] + dy)) - o["y"]
            if keep and o["y"] + b["h"] > 1.0:
                b["h"] = b["w"] = 1.0 - o["y"]
        self.clamp(b)
        self.dlg.commit()
        self.update()

    def mouseReleaseEvent(self, e):
        if self.drag is not None:
            self.dlg.commit()
        self.drag = None
        self.update()

    def dragEnterEvent(self, e):
        if e.mimeData().hasText() and e.mimeData().text().startswith("vcsrc:"):
            e.acceptProposedAction()

    def dragMoveEvent(self, e):
        self.ghost = (e.position().x(), e.position().y())
        self.update()
        e.acceptProposedAction()

    def dragLeaveEvent(self, e):
        self.ghost = None
        self.update()

    def dropEvent(self, e):
        self.ghost = None
        key = e.mimeData().text()[6:]
        x, y = e.position().x(), e.position().y()
        d = self.dlg
        b = next((bb for bb in d.boxes if bb["k"] == key), None)
        if b is None:
            b = {"k": key, "w": 0.4, "h": 0.4}
            d.boxes.append(b)
        b["x"], b["y"] = x / self.SW - b["w"] / 2, y / self.SH - b["h"] / 2
        self.clamp(b)
        d.commit()
        d.fill_pal(force=True)
        self.update()


class VcPalItem(QLabel):
    def __init__(self, key):
        super().__init__()
        self.key = key
        self.setFixedSize(92, 92)
        self.setCursor(Qt.PointingHandCursor)
        self.setAlignment(Qt.AlignCenter)

    def mouseMoveEvent(self, e):
        if e.buttons() & Qt.LeftButton:
            from PySide6.QtGui import QDrag
            from PySide6.QtCore import QMimeData
            dr = QDrag(self)
            md = QMimeData()
            md.setText("vcsrc:" + self.key)
            dr.setMimeData(md)
            if self.pixmap() is not None and not self.pixmap().isNull():
                dr.setPixmap(self.pixmap().scaled(60, 60))
            dr.exec(Qt.CopyAction)


class VcLayoutDialog(QDialog):
    """The group call's screen (the classic editor): drag the participants (and the operator) onto a 16:9 screen, move and resize
    them; the group picture follows at once."""
    _inst = None

    def __init__(self, win, srv):
        super().__init__(win)
        self.win, self.srv = win, srv
        T = win.T
        self.setWindowTitle(T("vc_lay_title"))
        v = QVBoxLayout(self)
        v.setContentsMargins(10, 10, 10, 10)
        hl = QLabel(T("vc_lay_hint"))
        hl.setWordWrap(True)
        hl.setProperty("kind", "hint")
        v.addWidget(hl)
        self.need = QLabel(T("vc_lay_need_group"))
        self.need.setWordWrap(True)
        self.need.setStyleSheet("color:#e3b341;")
        v.addWidget(self.need)
        mid = QHBoxLayout()
        self.boxes = [dict(b) for b in (srv.layout or [])]
        self.cv = VcLayoutCanvas(self)
        mid.addWidget(self.cv, 0, Qt.AlignTop)
        self.pal = QVBoxLayout()
        pw = QWidget()
        pw.setLayout(self.pal)
        psc = QScrollArea()
        psc.setWidget(pw)
        psc.setWidgetResizable(True)
        psc.setFixedWidth(130)
        mid.addWidget(psc)
        v.addLayout(mid)
        bot = QHBoxLayout()
        bot.addWidget(win.ibtn("grid_view", "", self.auto_grid, T("vc_lay_grid")))
        bot.addWidget(win.ibtn("delete_sweep", "", self.clear, T("vc_lay_clear")))
        self.keep = QCheckBox(T("vc_lay_keep"))
        self.keep.setChecked(True)
        bot.addWidget(self.keep)
        bot.addStretch(1)
        bot.addWidget(win.ibtn("close", "", self.close, P._ico_split(T("btn_close"))[1]))
        v.addLayout(bot)
        self.pal_keys, self.pal_items, self.pcache = None, {}, {}
        self.tm = QTimer(self)
        self.tm.timeout.connect(self.tick)
        self.tm.start(200)
        self.tick()

    def sources(self):
        parts, _t = self.srv.snapshot()
        lst = [("op", self.srv.op_name or self.win.T("vc_operator"))]
        lst += [(pid, p.get("name", "")) for pid, p in sorted(parts.items(), key=lambda kv: kv[1].get("t0", 0))]
        return lst

    def jpeg_of(self, k):
        srv = self.srv
        if k == "op":
            if (srv.src.get("video", {}) or {}).get("kind") == "none":
                return None, -1
            return srv.feed.jpeg, srv.feed.jseq
        th = srv.thumbs.get(k)
        return (th[0], th[1]) if th is not None and time.time() - th[2] < 3 else (None, -1)

    def photo(self, k, bw, bh, cache):
        jpg, seq = self.jpeg_of(k)
        if jpg is None or bw < 2 or bh < 2:
            return None
        ent = cache.get(k)
        if ent is not None and ent[0] == seq and ent[1] == (bw, bh):
            return ent[2]
        pm = jpeg_pixmap(jpg, bw, bh, True)
        cache[k] = (seq, (bw, bh), pm)
        return pm

    def commit(self):
        self.srv.layout = [{"k": b["k"], "x": round(b["x"], 4), "y": round(b["y"], 4), "w": round(b["w"], 4), "h": round(b["h"], 4)}
                           for b in self.boxes]

    def menu(self, b, gpos):
        T = self.win.T
        m = QMenu(self)

        def act(fn):
            fn()
            self.commit()
            self.cv.update()
            self.fill_pal(force=True)
        m.addAction(T("vc_lay_front"), lambda: act(lambda: (self.boxes.remove(b), self.boxes.append(b))))
        m.addAction(T("vc_lay_back"), lambda: act(lambda: (self.boxes.remove(b), self.boxes.insert(0, b))))
        m.addAction(T("vc_lay_full"), lambda: act(lambda: b.update(x=0.0, y=0.0, w=1.0, h=1.0)))
        m.addSeparator()
        m.addAction(T("vc_lay_rm"), lambda: act(lambda: self.boxes.remove(b)))
        m.exec(gpos)

    def fill_pal(self, force=False):
        th = P.THEMES[self.win.theme]
        src = self.sources()
        keys = [k for k, _n in src]
        if force or keys != self.pal_keys:
            while self.pal.count():
                w = self.pal.takeAt(0).widget()
                if w is not None:
                    w.setParent(None)
                    w.deleteLater()
            self.pal_items = {}
            for k, nm in src:
                it = VcPalItem(k)
                used = any(b["k"] == k for b in self.boxes)
                it.setStyleSheet(f"background:#14161b; border:2px solid {th['GREEN'] if used else '#3b4250'}; color:#8a8f99;")
                self.pal.addWidget(it)
                lb = QLabel(nm)
                lb.setStyleSheet("font-weight:bold;")
                lb.setWordWrap(True)
                lb.setFixedWidth(92)
                self.pal.addWidget(lb)
                self.pal_items[k] = it
            self.pal.addStretch(1)
            self.pal_keys = keys
        for k, it in self.pal_items.items():
            pm = self.photo(k, 88, 88, self.pcache)
            if pm is not None:
                it.setPixmap(pm)
            else:
                it.setText("—")

    def auto_grid(self):
        src = [k for k, _n in self.sources()]
        n = len(src)
        if not n:
            return
        best = (0, 1)
        for cols in range(1, n + 1):
            rows = -(-n // cols)
            sc = min(1.0 / cols, 1.0 / rows)
            if sc > best[0] + 1e-9:
                best = (sc, cols)
        cols = best[1]
        rows = -(-n // cols)
        self.boxes[:] = [{"k": k, "x": (i % cols) / cols, "y": (i // cols) / rows, "w": 1.0 / cols, "h": 1.0 / rows} for i, k in enumerate(src)]
        self.commit()
        self.cv.update()
        self.fill_pal(force=True)

    def clear(self):
        self.boxes[:] = []
        self.commit()
        self.cv.update()
        self.fill_pal(force=True)

    def tick(self):
        here = {k for k, _n in self.sources()}
        if any(b["k"] not in here for b in self.boxes):
            self.boxes[:] = [b for b in self.boxes if b["k"] in here]
            self.commit()
        self.need.setVisible(not self.srv.group)
        if self.cv.drag is None:
            self.cv.update()
        self.fill_pal()

    def closeEvent(self, e):
        self.tm.stop()
        VcLayoutDialog._inst = None
        super().closeEvent(e)


class VideoCall:
    """Video-call (the classic room server, WebRTC engine and participant sources): the room window, participants as list items,
    talk / mute / on-air cue, names on air, what the participants receive, the group call and its layout."""

    def vc(self, start=True):
        srv = self.__dict__.get("_vc_srv")
        if srv is None and start:
            srv = P.VCallServer(os.path.join(P.app_data_dir(), "player_cache", "vcall.json"),
                                os.path.join(P.app_data_dir(), "player_cache", "tools"), log=P.diag_log)
            srv.lang_pt = self.lang == "pt"
            try:
                srv.start()
            except OSError as exc:
                P.diag_log(f"video-call (qt): server failed ({exc})")
                self.status(self.T("vc_srv_fail").format(err=str(exc)[:120]))
                return None
            self._vc_srv = srv
            self._vc_tm = QTimer(self)
            self._vc_tm.timeout.connect(self._vc_tick)
            self._vc_tm.start(500)
        return srv

    @staticmethod
    def vc_of(it):
        cap = (it or {}).get("cap") or {}
        return cap.get("vc", "") if it and it.get("is_capture") and cap.get("kind") == "web" else ""

    def vc_items_of(self, pid):
        return [it for it in self.items if self.vc_of(it) == "p:" + pid]

    def vc_ensure_hub(self):
        srv = self.vc(start=False)
        if srv is None:
            return None
        hub = self.__dict__.get("_vc_engine")
        if hub is None:
            ff = find_ffmpeg()
            hub = self._vc_engine = P.VCEngine(srv, ff, mpv_factory=lambda: P.new_mpv(
                vo="null", video=False, idle=True, volume=100, demuxer="rawaudio", demuxer_rawaudio_format="floatle",
                demuxer_rawaudio_rate=48000, demuxer_rawaudio_channels=2, cache="no", demuxer_readahead_secs=0,
                audio_buffer=0.1, ytdl=False), log=P.diag_log)
        for x in self.items:
            if self.vc_of(x).startswith("p:") and x["id"] not in self.feeds.ls:
                self.feeds.start(x)
        return hub

    def _vc_tick(self):
        n = self.__dict__["_vc_n"] = self.__dict__.get("_vc_n", 0) + 1
        try:
            self._vc_onair()
            if n % 3 == 0:
                self._vc_gone()
                self.vc_names_tick()
                self._vc_idle_check()
        except Exception as exc:
            P.diag_log(f"video-call tick (qt): {exc}")

    def _vc_onair(self):
        srv = self.vc(start=False)
        if srv is None or self.__dict__.get("_vc_engine") is None:
            return
        live = {o.eng.cur["id"] for o in self.outs if o.eng.cur is not None}
        for o in self.outs:
            live |= {it["id"] for it in o.eng.pip_items().values()}
        parts, _t = srv.snapshot()
        for pid in parts:
            srv.set_onair(pid, any(it["id"] in live for it in self.vc_items_of(pid)))

    def _vc_gone(self):
        """A participant who ended the call leaves the list too (the outputs / PiPs showing them stop first)."""
        srv = self.vc(start=False)
        with srv.lock:
            here = set(srv.parts)
            names = {k: v.get("name", "") for k, v in srv.parts.items()}
        now = time.time()
        ch = False
        for it in self.items:
            v = str(self.vc_of(it) or "")
            nm = names.get(v[2:]) if v.startswith("p:") and v != "p:pgroup" else None
            if nm and it.get("name") != nm:
                it["name"] = nm
                ch = True
        miss = self.__dict__.setdefault("_vc_miss", {})
        gone = []
        for it in list(self.items):
            v = str(self.vc_of(it) or "")
            if not v.startswith("p:") or v == "p:pgroup":
                continue
            if v[2:] in here:
                miss.pop(it["id"], None)
            elif now - miss.setdefault(it["id"], now) >= 3.0:
                gone.append(it)
        if gone:
            for it in gone:
                miss.pop(it["id"], None)
            self.remove_ids({it["id"] for it in gone})
        elif ch:
            self.refresh_rows()

    def _vc_idle_check(self):
        srv = self.vc(start=False)
        with srv.lock:
            n = len(srv.parts)
        idle = n == 0 and VCallDialog._inst is None and not any(self.vc_of(it) for it in self.items)
        prods = self.__dict__.setdefault("_vc_prod", {})
        paused = self.__dict__.get("_vc_paused")
        if idle and prods and not paused:
            self._vc_paused = sorted(prods)
            for kind in list(prods):
                try:
                    prods.pop(kind).stop()
                except Exception:
                    pass
        elif not idle and paused:
            self._vc_paused = None
            for kind in paused:
                self.vc_set_src(kind, srv.choice.get(kind) or "dev:")

    def remove_ids(self, ids):
        """Items leave the list (no question): the outputs / PiPs showing them stop first, then their feed."""
        ids = set(ids)
        if not ids:
            return
        for o in self.outs:
            if o.eng.cur is not None and o.eng.cur.get("id") in ids:
                self.stop_output(o)
            for n, it in list(o.eng.pip_items().items()):
                if it.get("id") in ids:
                    self.pip_stop(o, n, fade=False)
        for iid in ids:
            ls = self.feeds.ls.pop(iid, None)
            if ls is not None:
                try:
                    ls.stop()
                except Exception:
                    pass
        self.items = [it for it in self.items if it["id"] not in ids]
        for it in self.items:
            if it.get("group") in ids:
                it["group"] = None
            if it.get("next") in ids:
                it["next"] = "next"
            if it.get("sim") in ids:
                it["sim"] = "none"
        self.sel = min(self.sel, len(self.items) - 1)
        self.mark_dirty()
        self.refresh_rows()

    def vc_sync_listed(self):
        srv = self.vc(start=False)
        if srv is None:
            return
        parts, _t = srv.snapshot()
        for pid in parts:
            srv.set_listed(pid, bool(self.vc_items_of(pid)))

    def vc_add(self, pid):
        srv = self.vc(start=False)
        if srv is None:
            return
        p = srv.snapshot()[0].get(pid)
        if p is None:
            return
        if self.vc_items_of(pid):
            self.status(self.T("vc_already").format(name=p["name"]))
            return
        it = self._add_cap({"kind": "web", "url": "http://127.0.0.1/vc", "amode": "page", "size": "1280x720", "fps": "25",
                            "vc": "p:" + pid}, p["name"])
        if it is not None:
            srv.set_listed(pid, True)
            self.status(self.T("vc_added").format(name=p["name"]))
            QTimer.singleShot(30, lambda: self.feeds.start(it))

    def vc_add_all(self):
        srv = self.vc(start=False)
        if srv is None:
            return
        parts, _t = srv.snapshot()
        for pid in sorted(parts, key=lambda k: parts[k]["t0"]):
            if not self.vc_items_of(pid):
                self.vc_add(pid)

    def vc_remove(self, pid):
        its = self.vc_items_of(pid)
        if its:
            self.remove_ids([it["id"] for it in its])
            self.status(self.T("vc_removed").format(name=its[0].get("name") or ""))
        srv = self.vc(start=False)
        if srv is not None:
            srv.set_listed(pid, False)

    def vc_set_group(self, on):
        srv = self.vc()
        if srv is None:
            return
        srv.set_group(on)
        self.status(self.T("vc_mode_group" if on else "vc_mode_simple"))
        self.vc_refresh_now()

    def vc_add_group(self):
        srv = self.vc()
        if srv is None:
            return
        if self.vc_items_of("pgroup"):
            self.status(self.T("vc_already").format(name=self.T("vc_group_item")))
            return
        it = self._add_cap({"kind": "web", "url": "http://127.0.0.1/vc", "amode": "page", "size": "1280x720", "fps": "25",
                            "vc": "p:pgroup"}, self.T("vc_group_item"))
        if it is not None:
            self.feeds.start(it)

    def vc_remove_group(self):
        self.remove_ids({it["id"] for it in self.vc_items_of("pgroup")})

    def vc_cue(self, item, out, go):
        """Play of a listed participant not on air yet: their page counts «on air in 3 - 2 - 1», then it plays."""
        if getattr(self, "_vc_cue_go", False):
            return False
        v = str(self.vc_of(item) or "")
        srv = self.__dict__.get("_vc_srv")
        if srv is None or not v.startswith("p:") or v == "p:pgroup":
            return False
        pid = v[2:]
        p = srv.parts.get(pid)
        if p is None or p.get("onair") or (out is not None and out.eng.cur is item):
            return False
        srv.push(pid, {"type": "cue", "s": 3})
        self.status(self.T("vc_cue").format(name=item.get("name") or ""))
        iid = item["id"]

        def later():
            if self.item_by_id(iid) is None:
                return
            self._vc_cue_go = True
            try:
                go()
            finally:
                self._vc_cue_go = False
        QTimer.singleShot(3000, later)
        return True

    def vc_end_call(self, pid):
        srv = self.vc(start=False)
        if srv is None:
            return
        name = (srv.snapshot()[0].get(pid) or {}).get("name", "")
        if QMessageBox.question(VCallDialog._inst or self, self.T("vc_title"), self.T("vc_end_ask").format(name=name)) != QMessageBox.Yes:
            return
        self.remove_ids([it["id"] for it in self.vc_items_of(pid)])
        srv.layout = [b for b in (srv.layout or []) if b.get("k") != pid]
        srv.end_call(pid)
        self.vc_refresh_now()

    def vc_names_tick(self):
        """«Names on air»: the participant's name in the bottom-left corner of the output / PiP that shows them."""
        srv = self.__dict__.get("_vc_srv")
        on = bool(srv is not None and srv.names_on_air)
        names = {}
        if srv is not None:
            with srv.lock:
                names = {k: v.get("name", "") for k, v in srv.parts.items()}

        def want(item):
            v = str(self.vc_of(item) or "") if item else ""
            return (names.get(v[2:]) or "") if on and v.startswith("p:") and v != "p:pgroup" else ""
        engs = []
        for o in self.outs:
            engs.append((o.eng, want(o.eng.cur)))
            engs += [(o.eng.pips[n]["eng"], want(it)) for n, it in o.eng.pip_items().items()]
        for e, txt in engs:
            if getattr(e, "_vc_nm", "") == txt:
                continue
            e._vc_nm = txt
            try:
                if txt:
                    t = txt.replace("\\", "").replace("{", "(").replace("}", ")")
                    bw = 60 + 27 * len(t)
                    ass = ("{\\an7\\pos(56,968)\\bord0\\shad0\\1c&H000000&\\1a&H48&\\p1}"
                           f"m 0 0 l {bw} 0 {bw} 76 0 76{{\\p0}}\n"
                           "{\\an4\\pos(86,1006)\\fs46\\b1\\bord0\\shad0\\1c&HFFFFFF&}" + t)
                    e.m.command("osd-overlay", 7, "ass-events", ass, 1920, 1080)
                else:
                    e.m.command("osd-overlay", 7, "none", "")
            except Exception:
                pass

    def vc_backroom(self, pid):
        srv = self.vc(start=False)
        if srv is None:
            return
        parts, talk = srv.snapshot()
        p = parts.get(pid)
        if p is None or not p["listed"]:
            return
        if p.get("backroom"):
            srv.set_backroom(pid, False)
        self.vc_remove(pid)
        if talk != pid:
            srv.set_talk(pid)
        self.status(self.T("vc_back_on").format(name=p["name"]))
        self.vc_refresh_now()

    def vc_talk(self, mode):
        srv = self.vc()
        if srv is None:
            return
        _p, cur = srv.snapshot()
        srv.set_talk("off" if mode == cur else mode)
        self.vc_refresh_now()

    def vc_talk_off(self):
        srv = self.vc()
        if srv is not None:
            srv.set_talk("off")
            self.vc_refresh_now()

    def vc_mute(self, pid, on):
        srv = self.vc()
        if srv is not None:
            srv.set_opmute(pid, on)
            self.vc_refresh_now()

    def vc_kick(self, pid):
        srv = self.vc(start=False)
        if srv is None:
            return
        name = (srv.snapshot()[0].get(pid) or {}).get("name", "")
        if QMessageBox.question(VCallDialog._inst or self, self.T("vc_title"), self.T("vc_kick_ask").format(name=name)) != QMessageBox.Yes:
            return
        self.vc_remove(pid)
        srv.kick(pid)

    def vc_op_toggle(self, kind, on=None):
        srv = self.__dict__.get("_vc_srv")
        if srv is None:
            return
        last = self.__dict__.setdefault("_vc_last_src", {})
        cur = srv.choice.get(kind)
        is_on = bool(cur and cur != "none")
        if on is None:
            on = not is_on
        if on == is_on:
            return
        if is_on:
            last[kind] = cur
            self.vc_set_src(kind, "none")
        else:
            self.vc_set_src(kind, last.get(kind) or "dev:")
        self.vc_refresh_now()

    def vc_refresh_now(self):
        d = VCallDialog._inst
        if d is not None:
            d.refresh()

    def vc_copy_link(self):
        srv = self.vc(start=False)
        link = srv.link() if srv is not None else ""
        if not link:
            self.status(self.T("vc_no_link"))
            return
        QApplication.clipboard().setText(link)
        self.status(self.T("vc_copied"))

    def vc_send_link(self):
        T = self.T
        srv = self.vc()
        if srv is None:
            return
        link = srv.link()
        if not link:
            QMessageBox.information(self, T("vc_title"), T("vc_no_link"))
            return
        d = QDialog(VCallDialog._inst or self)
        d.setWindowTitle(T("vc_link_title"))
        v = QVBoxLayout(d)
        v.setContentsMargins(14, 14, 14, 14)
        hl = QLabel(T("vc_link_hint"))
        hl.setWordWrap(True)
        hl.setProperty("kind", "hint")
        hl.setFixedWidth(520)
        v.addWidget(hl)
        e = QLineEdit(link)
        e.setReadOnly(True)
        v.addWidget(e)
        q = QLabel()
        q.setPixmap(qr_pixmap(link, 260))
        v.addWidget(q, 0, Qt.AlignHCenter)
        ql = QLabel(T("vc_qr_hint"))
        ql.setProperty("kind", "hint")
        v.addWidget(ql, 0, Qt.AlignHCenter)

        def mail():
            import webbrowser
            subj = urllib.parse.quote(T("vc_mail_subject"))
            text = urllib.parse.quote(T("vc_mail_body").format(link=link))
            webbrowser.open(f"mailto:?subject={subj}&body={text}")
        row = QHBoxLayout()
        row.addStretch(1)
        row.addWidget(self.ibtn("content_copy", "accent", self.vc_copy_link, T("vc_copy")))
        row.addWidget(self.ibtn("mail", "", mail, T("vc_mail")))
        row.addWidget(self.ibtn("close", "", d.close, P._ico_split(T("btn_close"))[1]))
        v.addLayout(row)
        self.vc_copy_link()
        d.show()

    def vc_devices(self):
        st = self.__dict__.setdefault("_vc_devs", {"t": 0.0, "v": {"video": [], "audio": []}, "busy": False})
        if time.time() - st["t"] > 15 and not st["busy"]:
            st["busy"] = True
            ff = find_ffmpeg()

            def work():
                try:
                    lst = P.dshow_devices(ff) if ff else []
                    st["v"] = {"video": [n for n, k in lst if k == "video"], "audio": [n for n, k in lst if k == "audio"]}
                except Exception as exc:
                    P.diag_log(f"video-call: device list: {exc}")
                finally:
                    st["t"], st["busy"] = time.time(), False
            threading.Thread(target=work, daemon=True, name="vc-devices").start()
        return st["v"]

    def vc_src_options(self, kind):
        T = self.T
        opts = [("none", T("vc_src_none"))]
        dev_word = T("vc_src_cam" if kind == "video" else "vc_src_mic")
        devs = self.vc_devices()
        if devs.get(kind):
            opts.append(("dev:", f"{dev_word}: {T('vc_src_default')} ({devs[kind][0]})"))
        for name in devs.get(kind, []):
            opts.append(("dev:" + name, f"{dev_word}: {name}"))
        for o in self.outs:
            if o.src is None:
                opts.append((f"out:{o.num}", f"{T('vc_src_out')}: {o.name.text()}"))
        for it in self.items:
            if it.get("is_group") or is_live_item(it) or it.get("is_youtube") or it.get("is_countdown") or it.get("is_slideshow"):
                continue
            path = it.get("path") or ""
            if not os.path.isfile(path):
                continue
            ext = os.path.splitext(path)[1].lower()
            if kind == "video" and not (P.is_image(path) or (ext in P.MEDIA_EXT and ext not in P.AUDIO_EXT)):
                continue
            if kind == "audio" and (P.is_image(path) or ext not in P.MEDIA_EXT):
                continue
            opts.append(("item:" + it["id"], f"{T('vc_src_item')}: {self.item_name(it)}"))
        return opts

    def vc_set_src(self, kind, key):
        srv = self.vc()
        if srv is None:
            return
        prods = self.__dict__.setdefault("_vc_prod", {})
        old = prods.pop(kind, None)
        if old is not None:
            old.stop()
        ff = find_ffmpeg()
        spec = {"kind": "none"}
        try:
            if key.startswith("dev:"):
                name = key[4:]
                if not name:
                    lst = self.vc_devices().get(kind) or ([n for n, k in P.dshow_devices(ff) if k == kind] if ff else [])
                    name = lst[0] if lst else ""
                if not name or not ff:
                    raise ValueError("no device")
                prods[kind] = P.VCProducer(kind, ("dev", name), srv.feed, ff)
                spec = {"kind": "feed"}
            elif key.startswith("out:"):
                num = int(key[4:])
                out = self.out_by_num(num)
                if out is None:
                    raise ValueError("output")
                if kind == "video":
                    comp = TapComp(self, out)
                    prods[kind] = P.VCProducer("video", ("out", num), srv.feed, ff, comp_fn=lambda c=comp: c)
                else:
                    prods[kind] = P.VCProducer("audio", ("out", num), srv.feed, ff,
                                               audio_feed=P.RtmpAudioFeed(ff, out.audio_source, out.audio_pos, P.VC_FEED_SR))
                spec = {"kind": "feed"}
            elif key.startswith("item:"):
                it = self.item_by_id(key[5:])
                if it is None or not ff:
                    raise ValueError("item")
                prods[kind] = P.VCProducer(kind, ("item", it["path"]), srv.feed, ff)
                spec = {"kind": "feed"}
        except (ValueError, StopIteration) as exc:
            P.diag_log(f"video-call source {kind} {key}: {exc}")
            key, spec = "none", {"kind": "none"}
        if spec["kind"] == "none" and kind == "video":
            with srv.feed.cond:
                srv.feed.jpeg = None
        srv.set_src(kind, spec, key)
        P.diag_log(f"video-call (qt): participants receive {kind} = {key}")

    def vc_apply_saved_src(self):
        if self.__dict__.get("_vc_src_applied"):
            return
        srv = self.vc(start=False)
        if srv is None:
            return
        self._vc_src_applied = True
        for kind in ("video", "audio"):
            self.vc_set_src(kind, srv.choice.get(kind) or "dev:")

    def open_vcall_room(self):
        T = self.T
        if not find_ffmpeg():
            QMessageBox.critical(self, T("vc_title"), T("rtmp_no_ffmpeg"))
            return
        if not P.yt_find_browser():
            QMessageBox.critical(self, T("vc_title"), T("web_no_browser"))
            return
        d = VCallDialog._inst
        if d is not None:
            d.raise_()
            d.activateWindow()
            return
        srv = self.vc()
        if srv is None:
            return
        self.remove_ids([it["id"] for it in self.items if self.vc_of(it) == "room"])
        self.vc_ensure_hub()
        if self.__dict__.get("_vc_paused"):
            paused, self._vc_paused = self._vc_paused, None
            for kind in paused:
                self.vc_set_src(kind, srv.choice.get(kind) or "dev:")
        self.vc_apply_saved_src()
        d = VCallDialog._inst = VCallDialog(self, srv)
        d.show()

    def vc_layout_editor(self):
        srv = self.vc(start=False)
        if srv is None:
            return
        d = VcLayoutDialog._inst
        if d is not None:
            d.raise_()
            return
        d = VcLayoutDialog._inst = VcLayoutDialog(self, srv)
        d.show()

    def vc_close(self):
        for o in (VCallDialog._inst, VcLayoutDialog._inst):
            if o is not None:
                o.close()
        for p in list(self.__dict__.get("_vc_prod", {}).values()):
            try:
                p.stop()
            except Exception:
                pass
        eng = self.__dict__.get("_vc_engine")
        if eng is not None:
            try:
                eng.stop()
            except Exception:
                pass
        srv = self.__dict__.get("_vc_srv")
        if srv is not None:
            try:
                srv.stop()
            except Exception:
                pass

    # ---- control API (Companion): the classic «vc_…» commands
    def api_vc_parts(self):
        srv = self.__dict__.get("_vc_srv")
        if srv is None:
            return [], "off", None
        parts, talk = srv.snapshot()
        return sorted(parts.items(), key=lambda kv: kv[1].get("t0", 0)), talk, srv

    def api_vc(self):
        lst, talk, srv = self.api_vc_parts()
        if srv is None:
            return {"on": False, "participants": []}
        eng = self.__dict__.get("_vc_engine")
        lvs = getattr(eng, "levels", {}) if eng is not None else {}
        now = time.monotonic()
        out = []
        for k, (pid, p) in enumerate(lst):
            lv, tt = lvs.get(pid, (0.0, 0.0))
            out.append({"num": k + 1, "id": pid, "name": p.get("name", ""), "listed": bool(p.get("listed")),
                        "on_air": bool(p.get("onair")), "conn": p.get("conn", ""), "via": p.get("via", ""),
                        "talk": talk in ("all", pid), "opmute": bool(p.get("opmute")), "selfmute": bool(p.get("selfmute")),
                        "selfvideo_off": bool(p.get("selfvideo")), "opvideo_off": bool(p.get("opvideo")),
                        "level": round(lv, 3) if now - tt < 0.4 else 0.0})
        return {"on": True, "link": srv.link(), "group": bool(srv.group), "group_item": bool(self.vc_items_of("pgroup")),
                "talk": "all" if talk == "all" else ("off" if talk in ("off", None, "") else "one"),
                "op_mic": (srv.choice.get("audio") or "none") != "none", "op_cam": (srv.choice.get("video") or "none") != "none",
                "op_name": srv.op_name, "participants": out}

    def api_vc_do(self, cmd, q, state):
        srv = self.__dict__.get("_vc_srv")
        if srv is None:
            return

        def part():
            lst, _t, _s = self.api_vc_parts()
            v = str(q.get("participant") or "").strip()
            if not v:
                return None
            if v.isdigit():
                k = int(v)
                return lst[k - 1][0] if 1 <= k <= len(lst) else None
            for pid, p in lst:
                if pid == v or str(p.get("name", "")).lower() == v.lower():
                    return pid
            return next((pid for pid, p in lst if str(p.get("name", "")).lower().startswith(v.lower())), None)
        if cmd == "vc_talk":
            m = str(q.get("mode") or "all").lower()
            _p, cur = srv.snapshot()
            if m == "off":
                self.vc_talk_off()
            elif m == "all":
                if cur != "all":
                    self.vc_talk("all")
            else:
                pid = part()
                if pid is not None:
                    want = state(cur == pid)
                    if want != (cur == pid):
                        self.vc_talk(pid) if want else self.vc_talk_off()
        elif cmd == "vc_group":
            on = state(bool(srv.group))
            if on != bool(srv.group):
                self.vc_set_group(on)
        elif cmd == "vc_group_item":
            has = bool(self.vc_items_of("pgroup"))
            if state(has) != has:
                self.vc_remove_group() if has else self.vc_add_group()
        elif cmd in ("vc_op_mic", "vc_op_cam"):
            kind = "audio" if cmd == "vc_op_mic" else "video"
            self.vc_op_toggle(kind, state((srv.choice.get(kind) or "none") != "none"))
        elif cmd == "vc_room":
            self.open_vcall_room()
        else:
            pid = part()
            p = srv.snapshot()[0].get(pid) if pid else None
            if p is None:
                return
            if cmd == "vc_mute":
                on = state(bool(p.get("opmute")))
                if on != bool(p.get("opmute")):
                    self.vc_mute(pid, on)
            elif cmd == "vc_list":
                on = state(bool(p.get("listed")))
                if on != bool(p.get("listed")):
                    self.vc_add(pid) if on else self.vc_remove(pid)
            elif cmd == "vc_back":
                self.vc_backroom(pid)
            elif cmd == "vc_video":
                on = state(bool(p.get("opvideo")))
                if on != bool(p.get("opvideo")):
                    srv.set_opvideo(pid, on)
                    self.vc_refresh_now()
            elif cmd == "vc_rename" and str(q.get("to") or "").strip():
                srv.rename(pid, q.get("to"))


class ItemXfTarget:
    """«Input Transform» of a list item through the Output Transform window: the item's picture changes before any output / tile /
    slice sees it (its preview: the output that shows it, else the preview player)."""

    def __init__(self, win, it):
        self.win, self.it = win, it
        o = next((x for x in win.outs if x.eng.cur is it), None)
        self.eng = o.eng if o is not None else win.pv_eng
        self.xf = dict(it.get("xf") or P.xf_default())
        self.name = QLabel(f"{win.item_name(it)} — {P._ico_split(win.T('xf_item_title'))[1]}")

    def set_xf(self, xf):
        self.xf = xf
        if P.xf_is_default(xf):
            self.it.pop("xf", None)
        else:
            self.it["xf"] = xf
        self.win.item_xf_changed(self.it)


class InputTransform:
    def apply_item_xf(self, eng, it):
        """The item's Input Transform as a filter in front of the player's chain (removed for an item without one)."""
        xf = (it or {}).get("xf")
        f = P.xf_chain([xf]) if xf and not P.xf_is_default(xf) else []
        key = tuple(f)
        if getattr(eng, "_itxf", ()) == key:
            return
        eng._itxf = key
        try:
            eng.m.command("vf", "remove", "@itxf")
        except Exception:
            pass
        if f:
            try:
                eng.m.command("vf", "pre", f"@itxf:lavfi=[{','.join(f)}]")
            except Exception as exc:
                P.diag_log(f"qt input transform refused: {exc}")

    def item_xf_changed(self, it):
        for o in self.outs:
            if o.eng.cur is it:
                self.apply_item_xf(o.eng, it)
            for n, x in o.eng.pip_items().items():
                if x is it:
                    self.apply_item_xf(o.eng.pips[n]["eng"], it)
        if self.pv_item is it:
            self.apply_item_xf(self.pv_eng, it)
        self.mark_dirty()
        self.refresh_rows()

    def open_item_transform(self, it):
        tgt = ItemXfTarget(self, it)
        d = TransformDialog(tgt)
        TransformDialog._open[id(tgt)] = d
        d.show()

    def items_flip(self, its, key, on):
        for it in its:
            xf = P.xf_clean(it.get("xf") or P.xf_default())
            xf[key] = bool(on)
            if P.xf_is_default(xf):
                it.pop("xf", None)
            else:
                it["xf"] = xf
            self.item_xf_changed(it)

    def items_xf_reset(self, its):
        for it in its:
            it.pop("xf", None)
            self.item_xf_changed(it)


class ItemMenu:
    """The list's item menu (right click), as the classic interface's: play / stop, duplicate, rename, remove, clear, output,
    the columns' options (icon views), aspect, input transform, the options of each kind of input, groups, NDI, hardware
    decoding, YouTube quality and subtitles."""

    def _view_items(self):
        k = self.stack.currentIndex()
        if k == 0:
            rows = {i.row() for i in self.table.selectedIndexes()}
        else:
            lst = self.icons if k == 1 else self.pv_list
            rows = {lst.row(w) for w in lst.selectedItems()}
        return [self.items[r] for r in sorted(rows) if 0 <= r < len(self.items)]

    def _menu(self, w, pos):
        if w is self.table:
            r = self.table.rowAt(pos.y())
        else:
            wi = w.itemAt(pos)
            r = w.row(wi) if wi is not None else -1
        if not (0 <= r < len(self.items)):
            return
        it = self.items[r]
        chosen = self._view_items()
        if it not in chosen:
            chosen = [it]
            if w is self.table:
                self.table.selectRow(r)
            else:
                w.setCurrentRow(r)
        self.sel = r
        m = self.item_menu(chosen, r)
        m.exec(w.viewport().mapToGlobal(pos))

    def item_menu(self, chosen, r):
        T = self.T
        mk = lambda on: "✓  " if on else "     "
        m = QMenu(self)
        one = chosen[0] if len(chosen) == 1 else None
        ids = {id(x) for x in chosen}
        m.addAction(self.T("ctx_play"), lambda: self.play_row(r))
        playing = [o for o in self.outs if o.eng.cur is not None and id(o.eng.cur) in ids]
        a = m.addAction(T("ctx_stop"), lambda: [o._stop() for o in playing])
        a.setEnabled(bool(playing))
        m.addAction(T("ctx_duplicate"), self.duplicate_selected)
        m.addAction(T("ctx_rename"), lambda: self.rename(r))
        m.addAction(T("ctx_remove"), self.delete_selected)
        m.addAction(P._ico_split(T("btn_clear"))[1] or T("btn_clear"), self.clear_list_ask)
        m.addSeparator()
        om = m.addMenu(T("ctx_output"))
        outs = {x.get("output") for x in chosen}
        for o in self.outs:
            a = om.addAction(mk(outs == {o.num}) + o.name.text(), lambda n=o.num: self.set_items_output(chosen, n))
            a.setEnabled(o.src is None)
        om.setEnabled(bool(self.outs))
        its = [x for x in chosen if not x.get("is_group")]
        if self.stack.currentIndex() != 0 and its:      # icon views (no columns): the columns' options here
            m.addSeparator()
            self._ctx_next(m, its)
            if one is not None and not one.get("is_group"):
                self._ctx_loop(m, one)
                self._ctx_sim(m, one, mk)
            self._ctx_rest(m, its, one, mk)
            m.addSeparator()
        else:
            self._ctx_next(m, its)
            if one is not None and not one.get("is_group"):
                self._ctx_loop(m, one)
        am = m.addMenu(T("ctx_aspect"))
        modes = {x.get("aspect") or "fit" for x in chosen}
        for mode in P.ASPECTS:
            am.addAction(mk(modes == {mode}) + T("asp_" + mode), lambda md=mode: self.set_items_aspect(chosen, md))
        if its:
            xm = m.addMenu(T("ctx_input_xf").rstrip("…") + ("  •" if any(not P.xf_is_default(x.get("xf")) for x in its) else ""))
            if len(its) == 1:
                xm.addAction(T("xf_open_win"), lambda: self.open_item_transform(its[0]))
                xm.addSeparator()
            for key, lab in (("fh", "co_flip_h"), ("fv", "co_flip_v")):
                on_ = all((x.get("xf") or {}).get(key) for x in its)
                xm.addAction(mk(on_) + T(lab), lambda k=key, v=not on_: self.items_flip(its, k, v))
            xm.addSeparator()
            a = xm.addAction(T("xf_reset"), lambda: self.items_xf_reset(its))
            a.setEnabled(not all(P.xf_is_default(x.get("xf")) for x in its))
        m.addAction(mk(one is not None and one.get("fade_in_on")) + self.t("fade_in") + "…", lambda: self.ask_fade(chosen[0], "fade_in"))
        m.addAction(mk(one is not None and one.get("fade_out_on")) + self.t("fade_out") + "…", lambda: self.ask_fade(chosen[0], "fade_out"))
        cap = (one or {}).get("cap") or {}
        if one is not None and one.get("is_slideshow"):
            m.addAction(T("ctx_options"), lambda: SlideshowDialog.open_for(self, one))
            m.addAction(T("ctx_ss_start"), lambda: self.ss_start_now(one))
        if one is not None and one.get("is_capture") and cap.get("kind") in ("video", "audio", "screen", "window"):
            m.addAction(T("ctx_options"), lambda: self.open_capture_dialog(cap["kind"], one))
            if P.IS_WIN and cap.get("kind") == "video" and not P.mf_available():
                a = m.addAction(T("ctx_cap_direct"), lambda: self.cap_apply(one, dict(one["cap"], direct=not one["cap"].get("direct", True))))
                a.setCheckable(True)
                a.setChecked(bool(cap.get("direct", True)))
        if one is not None and one.get("is_capture") and cap.get("kind") == "stream":
            m.addAction(T("ctx_stream_url"), lambda: self._ctx_stream_url(one))
        for o in self.outs:
            for n_, pit in list(o.eng.pip_items().items()):
                if id(pit) in ids:
                    m.addAction(self.t("pip_stop_n", n=n_), lambda o=o, n=n_: self.pip_stop(o, n))
        if one is not None and cap.get("kind") == "web":
            if not self.vc_of(one):
                m.addAction(T("ctx_web_show"), lambda: self.web_show(one))
                m.addAction(T("ctx_web_reload"), lambda: self.web_reload(one))
                m.addAction(T("ctx_options"), lambda: self.add_web(one))
            vcp = self.vc_of(one)
            if vcp.startswith("p:") and self.__dict__.get("_vc_srv") is not None:
                pid = vcp[2:]
                talk = self._vc_srv.snapshot()[1]
                m.addAction(mk(talk == pid) + T("vc_talk_one"), lambda: self.vc_talk(pid))
                m.addAction(T("vc_remove_one"), lambda: self.vc_remove(pid))
                m.addAction(T("vc_room_win"), self.open_vcall_room)
        if one is not None and cap.get("kind") == "isf":
            m.addAction(T("ctx_isf_panel"), lambda: self.open_isf_panel(one))
        if one is not None and cap.get("kind") == "spotify":
            m.addAction(T("ctx_spweb"), lambda: self.web_show(one))
            m.addAction(T("ctx_options"), lambda: self.spotify_options(one))
        if one is not None and one.get("is_ndi"):
            m.addAction(T("ctx_options"), lambda: self.add_ndi(one))
            self._ndi_ctx_menu(m, one)
        if one is not None and one.get("is_rtmp"):
            m.addAction(T("ctx_options"), lambda: self.add_rtmp(one))
        if one is not None and one.get("is_countdown"):
            if (one.get("cd") or {}).get("tp") is not None:
                m.addAction(T("ctx_tp_panel"), lambda: TpDialog.open_for(self, one))
            else:
                m.addAction(T("ctx_cd_panel"), lambda: self.open_cd_panel(one))
        if one is not None and one.get("stems") is not None:
            m.addAction("Stems…", lambda: StemsDialog.open_for(self, one))
        heads = [x for x in chosen if x.get("is_group")]
        if len(heads) == 1:
            m.addSeparator()
            m.addAction(T("ctx_group_toggle"), lambda: self._toggle_group(heads[0]))
            m.addAction(T("ctx_group_ungroup"), lambda: self._ungroup(heads[0]))
        glist = [h for h in self.items if h.get("is_group")]
        if its and glist:
            gm = m.addMenu(T("ctx_group_add"))
            gm.addAction(T("ctx_group_none"), lambda: self.set_items_group(its, None))
            gm.addSeparator()
            for h in glist:
                gm.addAction(h.get("name") or T("grp_default"), lambda g=h["id"]: self.set_items_group(its, g))
        nd = [x for x in chosen if x.get("is_ndi")]
        if nd:
            low = all(x.get("ndi_low_bw") for x in nd)
            m.addAction(mk(low) + T("ndi_low_bw"), lambda: self._ndi_flags(nd, "ndi_low_bw", not low))
            ll = all(x.get("ndi_lowlat") for x in nd)
            m.addAction(mk(ll) + T("ndi_low_lat"), lambda: self._ndi_flags(nd, "ndi_lowlat", not ll))
        yt = [x for x in chosen if x.get("is_youtube")]
        if yt:
            m.addSeparator()
            hw = all(x.get("yt_hw") for x in yt)
            m.addAction(mk(hw) + T("ctx_yt_hw"), lambda: self.set_items_hw(yt, not hw, "yt_hw"))
        pc = [x for x in chosen if not (x.get("is_youtube") or x.get("is_group") or x.get("is_slideshow") or x.get("is_countdown")
                                         or x.get("is_capture") or x.get("is_ndi") or x.get("is_rtmp") or P.is_image(str(x.get("path") or "")))]
        if pc:
            if not yt:
                m.addSeparator()
            hw = all(x.get("hw", True) for x in pc)
            m.addAction(mk(hw) + T("ctx_yt_hw"), lambda: self.set_items_hw(pc, not hw, "hw"))
        if yt:
            self._ctx_yt_quality(m, yt)
        if one is not None and one.get("is_youtube") and not one.get("yt_live"):
            self._ctx_yt_subs(m, one)
        return m

    # ---- the pieces
    def clear_list_ask(self):
        if not self.items:
            return
        if QMessageBox.question(self, P._ico_split(self.T("btn_clear"))[1] or self.T("btn_clear"), self.T("ask_clear_all")) \
                != QMessageBox.Yes:
            return
        on_air = {id(o.eng.cur) for o in self.outs if o.eng.cur is not None}
        self.items = [x for x in self.items if id(x) in on_air]
        self.mark_dirty()
        self.refresh_rows()

    def set_items_output(self, its, n):
        for x in its:
            x["output"] = n
        self.mark_dirty()
        self.refresh_rows()
        o = self.out_by_num(n)
        self.status(self.t("st_output_set", out=o.name.text() if o else n, n=len(its)) if "st_output_set" in P.STR["pt"] else "")

    def set_items_aspect(self, its, mode):
        for x in its:
            x["aspect"] = mode
        ids = {id(x) for x in its}
        for o in self.outs:
            if o.eng.cur is not None and id(o.eng.cur) in ids:
                o.eng.aspect = mode
                o.eng.changed()
        if id(self.__dict__.get("ip_item")) in ids:
            self.ip_eng.aspect = mode
            self.ip_eng.changed()
        self.mark_dirty()
        self.refresh_rows()
        self.status(self.t("st_aspect_set", mode=self.T("asp_" + mode), n=len(its)))

    def set_items_group(self, its, gid):
        for x in its:
            if not x.get("is_group"):
                x["group"] = gid
        self._regroup_order()
        self.mark_dirty()
        self.refresh_rows()

    def _ndi_flags(self, its, key, on):
        for x in its:
            x[key] = bool(on)
        self.mark_dirty()
        self.refresh_rows()
        for o in self.outs:
            if o.eng.cur is not None and any(o.eng.cur is x for x in its):
                self._start(o, o.eng.cur)

    def set_items_hw(self, its, on, key):
        for x in its:
            x[key] = bool(on)
        ids = {id(x) for x in its}
        for eng in [o.eng for o in self.outs] + [self.ip_eng]:
            cur = eng.cur if eng is not self.ip_eng else self.__dict__.get("ip_item")
            if cur is not None and id(cur) in ids:
                try:
                    eng.m.hwdec = "auto-safe" if on else "no"
                except Exception:
                    pass
        self.mark_dirty()
        self.status(self.t("st_hw_on" if on else "st_hw_off", n=len(its)))

    def _ctx_stream_url(self, it):
        u, ok = QInputDialog.getText(self, P._ico_split(self.T("btn_stream"))[1], self.T("stream_ask"), text=it["cap"].get("url", ""))
        if ok and u.strip():
            if not P.is_stream_url(u.strip()):
                P.STREAM_EXTRA.add(u.strip())
            self.cap_apply(it, dict(it["cap"], url=u.strip()))

    def cap_apply(self, it, cap):
        """New settings of a capture item: the source restarts where it shows."""
        if isinstance(cap, dict) and "direct" not in cap:
            cap = dict(cap, direct=(it.get("cap") or {}).get("direct", True))
        cap = P.cap_clean(cap)
        if cap is None:
            return
        old = it.get("cap") or {}
        if (it.get("name") or "") == P.cap_label(old)[:80]:
            it["name"] = P.cap_label(cap)[:80]
        it["cap"], it["path"] = cap, f"capture://{cap['kind']}/{P.cap_label(cap)}"
        ls = self.feeds.ls.pop(it["id"], None)
        if ls is not None:
            try:
                ls.stop()
            except Exception:
                pass
        for o in self.outs:
            if o.eng.cur is it:
                self._start(o, it)
        self.mark_dirty()
        self.refresh_rows()
        self.status(self.t("st_cap_applied", name=it["name"]))

    def _ndi_ctx_menu(self, m, it):
        sub = m.addMenu(self.T("ndi_ctx_inputs"))
        names = list(self.__dict__.get("_ndi_cache") or [])
        cur = it.get("ndi_source")
        if not names:
            sub.addAction(self.T("ndi_ctx_none")).setEnabled(False)
        for n in names:
            sub.addAction(("✓  " if n == cur else "     ") + n, lambda nn=n: self._ndi_switch(it, nn))
        sub.addSeparator()
        sub.addAction(self.T("ndi_ctx_refresh"), self._ndi_refresh_cache)
        sub.addAction(self.T("ndi_ctx_window"), lambda: self.add_ndi())

    def _ndi_refresh_cache(self):
        def work():
            try:
                names = [n for n, _s in P.NDI.sources(1500)] if P.NDI.init() else []
            except Exception:
                names = []
            self.ui_call.emit(lambda: self.__dict__.__setitem__("_ndi_cache", names))
        threading.Thread(target=work, daemon=True).start()

    def _ndi_switch(self, it, name):
        it["ndi_source"], it["path"] = name, "ndi://" + name
        if (it.get("name") or "") == (it.get("_ndi_old") or ""):
            it["name"] = name
        self.mark_dirty()
        self.refresh_rows()
        for o in self.outs:
            if o.eng.cur is it:
                self._start(o, it)

    # ---- the columns in a menu (icon views) and «Next» / «Loop»
    def set_item_next(self, it, key):
        it["next"] = key
        if key == "none":
            it["ms"] = 0
        else:
            it["repeat"] = it["fl"] = False
        self.mark_dirty()
        self.refresh_rows()

    def _ctx_next(self, m, its):
        if not its:
            return
        mk = lambda on: "✓  " if on else "     "
        nm = m.addMenu(self.T("col_next"))
        curs = {x.get("next") for x in its}
        for key in ("none", "prev", "next", "first", "last"):
            nm.addAction(mk(curs == {key}) + self.T("nx_menu_none" if key == "none" else "nx_" + key),
                         lambda k=key: [self.set_item_next(x, k) for x in its])
        if all(x.get("is_youtube") for x in its):
            nm.addAction(mk(curs == {"ytnext"}) + self.T("nx_ytnext"), lambda: [self.set_item_next(x, "ytnext") for x in its])
        nm.addSeparator()
        for k, other in enumerate(self.items[:60]):
            if other.get("is_group"):
                continue
            name = self.item_name(other)
            nm.addAction(mk(curs == {other["id"]}) + f"{k + 1}   ·   {name if len(name) <= 34 else name[:33] + '…'}",
                         lambda key=other["id"]: [self.set_item_next(x, key) for x in its if x["id"] != key])

    def _ctx_loop(self, m, it):
        lm = m.addMenu(self.T("col_rep"))
        cur = 0 if not it.get("repeat") else (int(it.get("rep_n") or 0) if P.loop_finite(it) else -1)
        mk = lambda on: "● " if on else "     "
        lm.addAction(mk(cur == 0) + self.T("loop_off"), lambda: self.set_item_loop(it, 0))
        lm.addAction(mk(cur == -1) + self.T("loop_inf") + "  ∞", lambda: self.set_item_loop(it, -1))
        lm.addSeparator()
        for n in (2, 3, 4, 5, 10):
            lm.addAction(mk(cur == n) + self.t("loop_n", n=n), lambda n_=n: self.set_item_loop(it, n_))
        odd = cur > 0 and cur not in (2, 3, 4, 5, 10)
        lm.addAction(mk(odd) + self.T("loop_other") + (f"  ({cur}×)" if odd else ""), lambda: self._loop_other(it, cur))
        lm.addSeparator()
        lm.addAction(self.T("col_mkloop")).setEnabled(False)
        self.fill_mkloop_menu(lm, it)

    def _loop_other(self, it, cur):
        v, ok = QInputDialog.getInt(self, self.T("col_rep"), self.T("loop_times_q"), max(2, cur if cur > 0 else 2), 1, 9999)
        if ok:
            self.set_item_loop(it, v)

    def set_item_loop(self, it, n):
        if n == 0:
            it["repeat"] = False
        else:
            it["rep_n"] = 0 if n < 0 else n
            it["repeat"] = True
            it["fl"], it["ms"] = False, 0
            if not P.loop_finite(it):
                it["next"] = "none"
        for o in self.outs:
            if o.eng.cur is it:
                try:
                    o.eng.m.loop_file = ("inf" if not P.loop_finite(it) else max(0, int(it.get("rep_n") or 0) - 1)) if it["repeat"] else "no"
                except Exception:
                    pass
        self.mark_dirty()
        self.refresh_rows()

    def fill_mkloop_menu(self, m, it):
        marks = it.get("marks") or []
        cur = P.mkloop_clean(it.get("mkloop"), marks)
        mk = lambda on: "● " if on else "     "
        m.addAction(mk(not cur) + self.T("mk_loop_off"), lambda: self.set_mkloop(it, None))
        m.addSeparator()
        if len(marks) < 2:
            m.addAction(self.T("mk_loop_hint")).setEnabled(False)
            return
        for i in range(len(marks)):
            for j in range(i + 1, len(marks)):
                a, b = marks[i], marks[j]
                on = cur is not None and set(cur) == {a["id"], b["id"]}
                extra = " · ".join(x for x in (a["text"], b["text"]) if x)
                m.addAction(mk(on) + f"{i + 1} ↔ {j + 1}   ({P.fmt_ms(a['t'])} → {P.fmt_ms(b['t'])})" + (f"   {extra[:40]}" if extra else ""),
                            lambda v=[a["id"], b["id"]]: self.set_mkloop(it, v))

    def set_mkloop(self, it, v):
        it["mkloop"] = v
        self.mark_dirty()
        self.refresh_rows()
        self.__dict__.get("wave_refresh", lambda: None)()

    def _ctx_sim(self, m, one, mk):
        sm = m.addMenu(self.T("col_sim"))
        cur = one.get("sim", "none")
        sm.addAction(mk(cur in (None, "none")) + self.T("nx_none"), lambda: (one.__setitem__("sim", "none"), self.mark_dirty()))
        sm.addSeparator()
        for k, other in enumerate(self.items[:60]):
            if other.get("output") == one.get("output") or other is one or other.get("is_group"):
                continue
            name = self.item_name(other)
            sm.addAction(mk(cur == other["id"]) + f"{k + 1}   ·   {name if len(name) <= 34 else name[:33] + '…'}",
                         lambda key=other["id"]: (one.__setitem__("sim", key), self.mark_dirty()))

    def _ctx_rest(self, m, its, one, mk):
        for col in ("rep", "mute", "f1", "fl"):
            key = {"rep": "repeat"}.get(col, col)
            on = all(x.get(key) for x in its)
            m.addAction(mk(on) + self.T("col_" + col), lambda c=col, k=key, v=not on: self._ctx_flag(its, c, k, v))
        for col in ("fade_in", "fade_out"):
            on = all(x.get(col + "_on") for x in its)
            ms = int((one or its[0]).get(col, 0) or 0)
            fm = m.addMenu(mk(on) + self.T("col_" + col) + (f"  {ms / 1000:g} s" if on and ms else ""))
            fm.addAction(mk(on) + self.T("ctx_on"), lambda c=col, v=not on: self._ctx_fade_on(its, c, v))
            fm.addAction(self.T("ctx_fade_ms") + f"  ({ms / 1000:g} s)…", lambda c=col: self._ctx_fade_ms(its, c))
        pm = m.addMenu(self.T("col_pips"))
        pips = {int(x.get("pip") or 0) for x in its}
        pm.addAction(mk(pips == {0}) + self.T("ctx_pip_none"), lambda: self._ctx_set(its, "pip", 0))
        for n in (1, 2, 3, 4):
            pm.addAction(mk(pips == {n}) + f"PiP {n}", lambda n=n: self._ctx_set(its, "pip", n))
        om = m.addMenu(self.T("col_opacity") + f"  ({int(its[0].get('opacity', 100))} %)")
        for v in (100, 90, 80, 75, 70, 60, 50, 40, 30, 25, 20, 10, 0):
            om.addAction(("● " if int(its[0].get("opacity", 100)) == v else "     ") + f"{v} %",
                         lambda v=v: [self._set_opacity(x, v) for x in its])
        om.addSeparator()
        om.addAction("     " + self.T("loop_other"), lambda: self.opacity_other(its))
        if one is not None:
            sch = m.addMenu(mk(one.get("sched_on")) + self.T("col_sched"))
            sch.addAction(mk(one.get("sched_on")) + self.T("ctx_on"), lambda: self._ctx_set([one], "sched_on", not one.get("sched_on")))
            sch.addAction(self.T("ctx_sched_time") + f"  ({one.get('sched') or '00:00:00'})…", lambda: self._ctx_sched(one))
            sch.addAction(self.T("col_dow") + "…", lambda: self.edit_dow(one))
            if P.is_image(one.get("path") or ""):
                m.addAction(self.T("col_dur") + "…", lambda: self._ctx_dur(one))

    def _ctx_set(self, its, key, v):
        for x in its:
            x[key] = v
        self.mark_dirty()
        self.refresh_rows()

    def _ctx_flag(self, its, col, key, on):
        for x in its:
            x[key] = bool(on)
            if col == "rep" and on:
                x["fl"], x["ms"] = False, 0
                if not P.loop_finite(x):
                    x["next"] = "none"
            if col == "fl" and on:
                x["repeat"], x["next"], x["ms"] = False, "none", 0
        self.mark_dirty()
        self.refresh_rows()

    def _ctx_fade_on(self, its, col, on):
        for x in its:
            x[col + "_on"] = bool(on)
            if on and not int(x.get(col) or 0):
                x[col] = 1000
        self.mark_dirty()
        self.refresh_rows()

    def _ctx_fade_ms(self, its, col):
        v, ok = QInputDialog.getDouble(self, self.T("col_" + col), self.T("ctx_fade_ms"), (int(its[0].get(col, 0) or 1000)) / 1000.0, 0, 60, 2)
        if ok:
            for x in its:
                x[col] = int(round(v * 1000))
                x[col + "_on"] = v > 0
            self.mark_dirty()
            self.refresh_rows()

    def _ctx_sched(self, it):
        v, ok = QInputDialog.getText(self, self.T("col_sched"), self.T("ctx_sched_time"), text=it.get("sched") or "00:00:00")
        if not ok:
            return
        secs = P.parse_clock(v.strip()) if v.strip() else None
        if v.strip() and secs is None:
            self.status(self.T("st_sched_invalid"))
            return
        it["sched"], it["sched_on"] = (P.fmt_clock(secs), True) if secs is not None else ("00:00:00", False)
        it.pop("sched_day", None)
        self.mark_dirty()
        self.refresh_rows()

    def _ctx_dur(self, it):
        d = float(it.get("dur") or 0)
        v, ok = QInputDialog.getText(self, self.T("col_dur"), self.T("col_dur"), text=P.fmt_duration(d) if d > 0 else "")
        if not ok:
            return
        d = P.parse_duration(v.strip())
        if d is None:
            self.status(self.T("st_dur_invalid"))
            return
        it["dur"] = d
        self.mark_dirty()
        self.refresh_rows()

    def opacity_other(self, its):
        v, ok = QInputDialog.getInt(self, self.T("col_opacity"), self.T("opacity_q"), int(its[0].get("opacity", 100)), 0, 100)
        if ok:
            for x in its:
                self._set_opacity(x, v)

    def edit_dow(self, it):
        """The days of the week the scheduled item may start (the classic small window)."""
        d = QDialog(self)
        d.setWindowTitle(self.T("dow_title"))
        lay = QVBoxLayout(d)
        h = QLabel(self.T("dow_hint"))
        h.setWordWrap(True)
        h.setFixedWidth(260)
        lay.addWidget(h)
        cbs = []
        for k, nm in enumerate(self.T("dow_names").split()):
            c = QCheckBox(nm)
            c.setChecked(k in (it.get("sched_dow") or []))
            lay.addWidget(c)
            cbs.append(c)
        row = QHBoxLayout()
        row.addWidget(self.kbtn("dow_all", lambda: [c.setChecked(False) for c in cbs], ""))
        row.addStretch(1)
        row.addWidget(self.kbtn("btn_ok", d.accept, "accent"))
        lay.addLayout(row)
        if d.exec() == QDialog.Accepted:
            it["sched_dow"] = [k for k, c in enumerate(cbs) if c.isChecked()]
            self.mark_dirty()
            self.refresh_rows()

    # ---- YouTube: quality, subtitles
    def _yt_formats_fetch(self, its):
        """yt-dlp reads the qualities of these items (in the background; the menu shows them next time)."""
        todo = [x for x in its if not x.get("_fmt_req")]
        for x in todo:
            x["_fmt_req"] = True

        def work():
            for x in todo:
                try:
                    _e, ck, ex = yt_args()
                    r = yt_run(["-J", "--no-playlist", "--no-warnings"] + ck + ex + [x["path"]])
                    info = json.loads(r.stdout) if r.returncode == 0 and (r.stdout or "").strip() else None
                except Exception:
                    info = None
                if info:
                    def put(x=x, info=info):
                        x["ytdl_formats"] = P.App._yt_formats(info)
                        x["ytdl_info"] = {k: info.get(k) for k in ("subtitles", "automatic_captions")}
                        x["yt_live"] = P.yt_info_is_live(info)
                    self.ui_call.emit(put)
        if todo:
            threading.Thread(target=work, daemon=True).start()

    def _ctx_yt_quality(self, m, yt):
        need = [x for x in yt if not x.get("ytdl_formats") or not x.get("ytdl_info")]
        if need:
            self._yt_formats_fetch(need)
        mk = lambda on: "✓  " if on else "     "
        if len(yt) == 1 and not yt[0].get("ytdl_formats"):
            m.addAction(self.T("ctx_quality") + " …").setEnabled(False)
            return
        qm = m.addMenu(self.T("ctx_quality") + (f" ({len(yt)})" if len(yt) > 1 else ""))
        curs = {x.get("ytdl_format", "best") for x in yt}
        qm.addAction(mk(curs == {"best"}) + self.T("quality_best"), lambda: [self.set_yt_quality(x, "best") for x in yt])
        qm.addSeparator()
        if len(yt) > 1:
            hs = sorted({f["height"] for x in yt for f in (x.get("ytdl_formats") or []) if P.hw_codec_ok(f.get("vc"))}
                        or set(P.YT_VIDEO_HEIGHTS[1:]), reverse=True)
            for h in hs[:16]:
                sel = P.yt_build_format(h, None)
                qm.addAction(mk(curs == {sel}) + f"{h}p", lambda sel=sel: [self.set_yt_quality(x, sel) for x in yt])
            return
        it = yt[0]
        cur = it.get("ytdl_format", "best")
        live = bool(it.get("yt_live"))
        fl = [f for f in it["ytdl_formats"] if P.hw_codec_ok(f.get("vc"))] or it["ytdl_formats"]
        for h in sorted({f["height"] for f in fl}, reverse=True):
            fh = [f for f in fl if f["height"] == h]
            auto = P.yt_build_format(h, None)
            if not any(f.get("vc") for f in fh):
                qm.addAction(mk(cur == auto) + f"{h}p", lambda sel=auto: self.set_yt_quality(it, sel))
                continue
            codecs = sorted({f["vc"] + (" HDR" if f.get("hdr") else "") for f in fh})
            hm = qm.addMenu(f"{h}p   ({', '.join(codecs)})")
            hm.addAction(mk(cur == auto) + f"{h}p  ·  {self.T('yt_codec_auto')}", lambda sel=auto: self.set_yt_quality(it, sel))
            hm.addSeparator()
            for f in fh:
                sel = P.yt_fmt_select(f, live)
                hm.addAction(mk(cur == sel and (it.get("ytdl_client") or None) == (f.get("client") or None)) + P.yt_fmt_label(f, live),
                             lambda sel=sel, c=f.get("client"): self.set_yt_quality(it, sel, c))

    def set_yt_quality(self, it, fmt, client=None):
        it["ytdl_format"] = fmt
        if client:
            it["ytdl_client"] = client
        else:
            it.pop("ytdl_client", None)
        for k in [k for k in YT_CACHE if k[0] == it.get("path")]:
            YT_CACHE.pop(k, None)
        self.mark_dirty()
        self.refresh_rows()
        for o in self.outs:                             # on air: it starts again where it was, at the new quality
            if o.eng.cur is it:
                pos = o.eng._pos[0]
                self.yt_load(o.eng, it, "out", loop=bool(it.get("repeat")), start=pos if pos > 1 else None)
        self.status(self.T("st_ready_short"))

    def _ctx_yt_subs(self, m, it):
        info = it.get("ytdl_info") or {}
        if "automatic_captions" not in info and "subtitles" not in info:
            m.addAction(self.T("yt_subs") + " …").setEnabled(False)
            self._yt_formats_fetch([it])
            return
        cur = it.get("yt_sub")
        mk = lambda on: "✓  " if on else "     "
        sm = m.addMenu(self.T("yt_subs") + (f":  {cur[0]}" if cur else ""))
        sm.addAction(mk(not cur) + self.T("yt_sub_off"), lambda: self.set_yt_sub(it, None))
        subs = {k: v for k, v in (info.get("subtitles") or {}).items() if v and k != "live_chat"}
        auto = {k: v for k, v in (info.get("automatic_captions") or {}).items() if v}
        first_ = ("pt-PT", "pt", "pt-BR", "en", "es", "fr", "de", "it")

        def name_of(lst, k):
            return str(next((x.get("name") for x in lst if x.get("name")), "") or k)

        def order(keys):
            f = [k for k in first_ if k in keys]
            return f + sorted((k for k in keys if k not in f), key=lambda k: k.lower())
        sm.addSeparator()
        sm.addAction(self.T("yt_sub_orig")).setEnabled(False)
        if subs:
            for k in order(subs):
                sm.addAction(mk(cur == [k, False]) + f"{name_of(subs[k], k)}  ({k})", lambda k=k: self.set_yt_sub(it, [k, False]))
        else:
            sm.addAction("     " + self.T("yt_sub_none")).setEnabled(False)
        for k in [k for k in auto if k.endswith("-orig")]:
            sm.addAction(mk(cur == [k, True]) + name_of(auto[k], k), lambda k=k: self.set_yt_sub(it, [k, True]))
        tr = [k for k in auto if not k.endswith("-orig")]
        if tr:
            sm.addSeparator()
            tm = sm.addMenu(self.T("yt_sub_auto"))
            for k in order(tr):
                tm.addAction(mk(cur == [k, True]) + name_of(auto[k], k), lambda k=k: self.set_yt_sub(it, [k, True]))

    def set_yt_sub(self, it, sel):
        it["yt_sub"] = list(sel) if sel else None
        self.mark_dirty()
        for o in self.outs:
            if o.eng.cur is it:
                self.yt_sub_apply(o.eng, it)

    def yt_sub_apply(self, eng, it):
        """The chosen subtitles on a playing output: fetched by yt-dlp into a local file first (YouTube's addresses need a token)."""
        sel = it.get("yt_sub")
        try:
            for t in list(eng.m.track_list or []):
                if t.get("type") == "sub" and t.get("external") and str(t.get("title") or "").startswith("YouTube"):
                    eng.m.command("sub-remove", t.get("id"))
        except Exception:
            pass
        if not sel:
            return
        vid = P.yt_video_id(it.get("path") or "") or "x"
        lang = re.sub(r"[^\w-]", "_", str(sel[0]))
        cdir = os.path.join(P.app_data_dir(), "player_cache", "yt")
        os.makedirs(cdir, exist_ok=True)
        dst = os.path.join(cdir, f"{vid}.{lang}{'.auto' if sel[1] else ''}.vtt")
        title = f"YouTube {sel[0]}{' (auto)' if sel[1] else ''}"

        def add(path):
            if it.get("yt_sub") != sel or eng.cur is not it:
                return
            try:
                eng.m.command("sub-add", path, "select", title, sel[0])
                eng.m.sub_visibility = True
            except Exception:
                self.status(self.T("st_yt_sub_fail"))
        if os.path.isfile(dst) and os.path.getsize(dst) > 20:
            add(dst)
            return
        self.status(self.T("st_yt_sub_get"))

        def work():
            _e, ck, ex = yt_args()
            base = dst[:-4]
            try:
                yt_run(["--skip-download", "--no-playlist", "--no-warnings", "--write-auto-subs" if sel[1] else "--write-subs",
                        "--sub-langs", sel[0], "--sub-format", "vtt/srt/best", "-o", base + ".%(ext)s"] + ck + ex + [it["path"]])
            except Exception:
                pass
            got = next((os.path.join(cdir, f) for f in os.listdir(cdir) if f.startswith(os.path.basename(base))
                        and f.split(".")[-1] in ("vtt", "srt")), None)
            if got and got != dst:
                try:
                    os.replace(got, dst)
                    got = dst
                except OSError:
                    pass
            self.ui_call.emit(lambda: add(got) if got else self.status(self.T("st_yt_sub_fail")))
        threading.Thread(target=work, daemon=True).start()


class CaptureDialog(QDialog):
    """Import › Capture › camera / audio / screen / window (the classic window): the device and its options, a live preview;
    an existing capture item: «Apply» instead of «Add»."""
    FPS = ["60", "50", "30", "29.97", "25", "24", "23.976", "15", "10", "5"]

    def __init__(self, win, kind, item=None):
        super().__init__(win)
        self.win, self.kind, self.item = win, kind, item
        self._closed = False
        T = win.T
        self.ff = find_ffmpeg()
        self.init = P.cap_clean(item.get("cap")) if item is not None else None
        self.cap = None
        self.setWindowTitle(T("cap_kind_" + kind))
        self.resize(*{"audio": (640, 580), "video": (580, 640), "screen": (580, 560), "window": (580, 660)}.get(kind, (580, 560)))
        self.auto = T("cap_auto")
        lay = QVBoxLayout(self)
        self.body = QVBoxLayout()
        lay.addLayout(self.body)
        init = self.init or {}
        self.fps = QComboBox()
        self.fps.setEditable(True)
        self.fps.addItems(([self.auto] if kind == "video" else []) + self.FPS)
        self.fps.setCurrentText(init.get("fps") or ("30" if kind != "video" or item is None else self.auto))
        self.fps.currentTextChanged.connect(self.changed)
        self.mouse = QCheckBox(T("cap_mouse"))
        self.mouse.setChecked(bool(init.get("mouse", True)))
        self.mouse.toggled.connect(self.changed)
        self.own = {}
        self.status = QLabel(T("cap_loading"))
        self.add_btn = win.kbtn("cap_apply" if item is not None else "cap_add", self.do_add, "accent")
        self._pv_it = None
        self._tm = QTimer(self)
        self._tm.setSingleShot(True)
        self._tm.timeout.connect(self.preview_now)
        win.feeds.changed.connect(self._feed_changed)
        getattr(self, "_build_" + kind)()
        gb = QGroupBox(T("cap_preview"))
        gl = QVBoxLayout(gb)
        self.pv_eng = OutputEngine(muted=True)
        self.pv_view = VideoView(self.pv_eng, "")
        if kind == "audio":
            self.pv_view.setFixedHeight(46)
        else:
            self.pv_view.setMinimumHeight(int(P.num(load_cfg().get("cap_pv_h"), 220, 120, 1400)))
        gl.addWidget(self.pv_view)
        lay.addWidget(gb, 0 if kind == "audio" else 1)
        self.status.setProperty("kind", "hint")
        self.status.setWordWrap(True)
        lay.addWidget(self.status)
        foot = QHBoxLayout()
        foot.addStretch(1)
        foot.addWidget(win.kbtn("btn_close", self.reject, ""))
        self.add_btn.setEnabled(item is not None or kind == "screen")
        foot.addWidget(self.add_btn)
        lay.addLayout(foot)

    # ---- the kinds
    def _fps_row(self, lay):
        r = QHBoxLayout()
        r.addWidget(QLabel("FPS"))
        r.addWidget(self.fps)
        r.addStretch(1)
        lay.addLayout(r)

    def _build_video(self):
        T, b = self.win.T, self.body
        b.addWidget(QLabel(T("cap_device")))
        r = QHBoxLayout()
        self.dev = QComboBox()
        self.dev.setMinimumWidth(340)
        r.addWidget(self.dev, 1)
        self.devbtn = self.win.kbtn("cap_dev_opts", self.dev_opts, "")
        self.devbtn.setEnabled(False)
        self.devbtn.setVisible(P.IS_WIN)
        r.addWidget(self.devbtn)
        b.addLayout(r)
        b.addWidget(QLabel(T("cap_mode")))
        self.mode = QComboBox()
        b.addWidget(self.mode)
        b.addWidget(QLabel(T("cap_audio_in")))
        self.aud = QComboBox()
        self.aud.addItem(T("cap_audio_none"))
        b.addWidget(self.aud)
        self._fps_row(b)
        self.modes = []
        self.want = ((self.init or {}).get("size", ""), (self.init or {}).get("vfmt", ""))
        self.dev.activated.connect(lambda _i: self.modes_for())
        self.mode.activated.connect(lambda _i: self.mode_picked())
        self.aud.activated.connect(lambda _i: self.changed())
        self._bg(lambda: P.dshow_devices(self.ff), self._found_video)

    def _found_video(self, devs):
        init = self.init or {}
        an = [n for n, k in devs if k == "audio"]
        if init.get("audio") and init["audio"] not in an:
            an.insert(0, init["audio"])
        self.aud.addItems(an)
        if init.get("audio") in an:
            self.aud.setCurrentIndex(1 + an.index(init["audio"]))
        names = [n for n, k in devs if k == "video"]
        if init.get("device") and init["device"] not in names:
            names.insert(0, init["device"])
        if P.IS_WIN:
            for o in self.win.outs:
                cn = o.vcam_name_get()
                self.own[cn] = o
                if cn not in names:
                    names.append(cn)
        self.dev.addItems(names)
        if names:
            self.dev.setCurrentIndex(names.index(init["device"]) if init.get("device") in names else 0)
            self.status.setText("")
            self.modes_for()
        else:
            self.status.setText(self.win.T("cap_none"))

    def modes_for(self):
        name = self.dev.currentText()
        o = self.own.get(name)
        if o is not None and o in self.win.outs and o.vcam is None and not self.own.get("_busy"):
            self.own["_busy"] = True
            if o.vcam_start(silent=True):
                self.status.setText(self.win.t("cap_vcam_starting", out=o.name.text()))
                QTimer.singleShot(2500, lambda: (self.own.pop("_busy", None), self.modes_for() if self.dev.currentText() == name else None))
                return
            self.own.pop("_busy", None)
        if o is not None:
            self.fps.setCurrentText(self.auto)
        self.mode.clear()
        self.mode.addItem(self.auto)
        self.add_btn.setEnabled(bool(name))
        self.devbtn.setEnabled(bool(name))
        self.changed()

        def work():
            txt = P.dshow_options(self.ff, "video", name)
            return P.avf_parse_modes(txt) if P.IS_MAC else P.dshow_parse_modes(txt)

        def apply(parsed):
            if self.dev.currentText() != name:
                return
            self.modes = parsed
            self.mode.addItems([P.dshow_mode_label(m) for m in parsed])
            want, self.want = self.want, None
            if want and want[0]:
                for k, m in enumerate(parsed):
                    if m["size"] == want[0] and (not want[1] or m["fmt"] == want[1]):
                        self.mode.setCurrentIndex(k + 1)
                        self._fps_values(P.dshow_mode_fps(m))
                        break
        self._bg(work, apply)

    def _mode_sel(self):
        k = self.mode.currentIndex()
        return self.modes[k - 1] if 0 < k <= len(self.modes) else None

    def _fps_values(self, vals):
        cur = self.fps.currentText()
        self.fps.blockSignals(True)
        self.fps.clear()
        self.fps.addItems(list(vals))
        self.fps.setCurrentText(cur)
        self.fps.blockSignals(False)

    def mode_picked(self):
        m = self._mode_sel()
        self._fps_values(P.dshow_mode_fps(m) if m else [self.auto] + self.FPS)
        if m:
            cur = P.cap_fps_norm("" if self.fps.currentText().strip() == self.auto else self.fps.currentText())
            if cur in (None, "") or not (m["fmin"] - 0.01 <= float(cur) <= m["fmax"] + 0.01):
                self.fps.setCurrentText(f"{min(30.0, m['fmax']):g}")
        self.changed()

    def dev_opts(self):
        name = self.dev.currentText()
        if not name:
            return
        self.devbtn.setEnabled(False)
        self.status.setText(self.win.T("cap_dev_opts_busy"))
        self.stop_preview()

        def work():
            import subprocess
            try:
                r = subprocess.run([self.ff, "-hide_banner", "-f", "dshow", "-show_video_device_dialog", "true", "-i", "video=" + name,
                                    "-frames:v", "1", "-f", "null", "-"], capture_output=True, timeout=900, creationflags=P._NOWIN,
                                   stdin=subprocess.DEVNULL)
                if r.returncode != 0:
                    ln = (r.stderr or b"").decode("utf-8", "replace").strip().splitlines()
                    return (ln[-1] if ln else f"ffmpeg exit {r.returncode}")[:120]
            except Exception as exc:
                return str(exc)[:120]
            return ""

        def done(err):
            self.devbtn.setEnabled(True)
            self.status.setText(self.win.t("cap_dev_opts_fail", err=err) if err else "")
            self.changed()
        self._bg(work, done)

    def _build_audio(self):
        T, b = self.win.T, self.body
        self.tv = QTreeWidget()
        self.tv.setRootIsDecorated(False)
        self.tv.setHeaderLabels([T("cap_col_dev"), T("cap_col_ch"), T("cap_col_bits"), T("cap_col_rate")])
        self.tv.setColumnWidth(0, 330)
        b.addWidget(self.tv, 1)
        h = QLabel(T("cap_hint_audio"))
        h.setProperty("kind", "hint")
        h.setWordWrap(True)
        b.addWidget(h)
        self.tv.itemSelectionChanged.connect(self._audio_sel)

        def found(devs):
            names = [n for n, k in devs if k == "audio"]
            init = self.init or {}
            if init.get("device") and init["device"] not in names:
                names.insert(0, init["device"])
            if P.IS_WIN:
                for o in self.win.outs:
                    mn = o.vmic_name_get()
                    self.own[mn] = o
                    if mn not in names:
                        names.append(mn)
            rows = {}
            for n in names:
                rows[n] = QTreeWidgetItem([n, "…", "…", "…"])
                self.tv.addTopLevelItem(rows[n])
            if init.get("device") in rows:
                self.tv.setCurrentItem(rows[init["device"]])
            self.status.setText("" if names else self.win.T("cap_none"))

            def rng(r_, unit=""):
                return f"{r_[0]}{unit}" if r_[0] == r_[1] else f"{r_[0]}–{r_[1]}{unit}"

            def details():
                for n in names:
                    info = P.dshow_parse_audio_modes(P.dshow_options(self.ff, "audio", n))
                    if info:
                        self.win.ui_call.emit(lambda n=n, i=info: (rows[n].setText(1, rng(i["ch"])), rows[n].setText(2, rng(i["bits"])),
                                                                     rows[n].setText(3, rng(i["rate"], " Hz"))))
            threading.Thread(target=details, daemon=True).start()
        self._bg(lambda: P.dshow_devices(self.ff), found)

    def _audio_sel(self):
        c = self.tv.currentItem()
        self.add_btn.setEnabled(c is not None or self.item is not None)
        o = self.own.get(c.text(0)) if c is not None else None
        if o is not None and o in self.win.outs and o.vmic is None and o.vmic_start(silent=True):
            self.status.setText(self.win.t("cap_vmic_starting", out=o.name.text()))
            QTimer.singleShot(2500, self.changed)
            return
        self.changed()

    def _build_screen(self):
        T, b = self.win.T, self.body
        b.addWidget(QLabel(T("mv_screen")))
        self.mons = []
        try:
            from screeninfo import get_monitors
            self.mons = [(m.x, m.y, m.width, m.height) for m in get_monitors()]
        except Exception:
            for sc in QGuiApplication.screens():
                g, r = sc.geometry(), sc.devicePixelRatio()
                self.mons.append((int(g.x() * r), int(g.y() * r), int(g.width() * r), int(g.height() * r)))
        self.labels = [T("cap_screen_all")] + [self.win.t("screen_label", n=i + 1, w=w, h=h, tag="") for i, (_x, _y, w, h) in enumerate(self.mons)]
        self.scr = QComboBox()
        self.scr.addItems(self.labels)
        self.scr.setCurrentIndex(1 if len(self.labels) > 1 else 0)
        if self.init and self.init.get("device") in self.labels:
            self.scr.setCurrentIndex(self.labels.index(self.init["device"]))
        self.scr.activated.connect(lambda _i: self.changed())
        b.addWidget(self.scr)
        self._fps_row(b)
        b.addWidget(self.mouse)
        b.addStretch(1)
        QTimer.singleShot(0, lambda: self.status.setText("" if P.IS_WIN else T("cap_windows_only")))
        QTimer.singleShot(300, self.changed)

    def _build_window(self):
        b = self.body
        self.lb = QListWidget()
        b.addWidget(self.lb, 1)
        r = QHBoxLayout()
        r.addWidget(QLabel("FPS"))
        r.addWidget(self.fps)
        r.addWidget(self.mouse)
        r.addWidget(self.win.kbtn("cap_refresh", self.refresh_windows, ""))
        r.addStretch(1)
        b.addLayout(r)
        self.lb.itemSelectionChanged.connect(lambda: (self.add_btn.setEnabled(bool(self.lb.selectedItems())), self.changed()))
        self.titles = []
        QTimer.singleShot(0, self.refresh_windows)

    def refresh_windows(self):
        cur = self.lb.currentItem()
        keep = cur.text() if cur is not None else (self.init or {}).get("title")
        self.titles = sorted({t for _h, t in P.list_windows() if t.strip()}, key=str.lower)
        if keep and keep not in self.titles:
            self.titles.insert(0, keep)
        self.lb.clear()
        self.lb.addItems(self.titles)
        if keep in self.titles:
            self.lb.setCurrentRow(self.titles.index(keep))
        self.status.setText("" if (self.titles or P.IS_WIN) else self.win.T("cap_windows_only"))

    # ---- the result
    def _fps_value(self):
        v = self.fps.currentText().strip()
        return P.cap_fps_norm("" if v == self.auto else v)

    def build(self, quiet=False):
        fps = self._fps_value()
        if self.kind != "audio" and fps is None:
            if not quiet:
                self.status.setText(self.win.T("cap_fps_bad"))
            return None
        if self.kind == "video":
            if not self.dev.currentText():
                return None
            m = self._mode_sel()
            if m and fps and not (m["fmin"] - 0.01 <= float(fps) <= m["fmax"] + 0.01):
                if not quiet:
                    self.status.setText(self.win.t("cap_fps_range", lo=f"{m['fmin']:g}", hi=f"{m['fmax']:g}"))
                return None
            return {"kind": "video", "device": self.dev.currentText(), "size": m["size"] if m else "", "vfmt": m["fmt"] if m else "",
                    "fps": fps, "audio": self.aud.currentText() if self.aud.currentIndex() > 0 else ""}
        if self.kind == "audio":
            c = self.tv.currentItem()
            return {"kind": "audio", "device": c.text(0)} if c is not None else None
        if self.kind == "screen":
            i = self.scr.currentIndex()
            cap = {"kind": "screen", "device": self.labels[i], "fps": fps or "30", "mouse": self.mouse.isChecked()}
            if i > 0:
                x, y, w, h = self.mons[i - 1]
                cap.update(x=x, y=y, w=w, h=h)
            return cap
        c = self.lb.currentItem()
        if c is None:
            return None
        return {"kind": "window", "title": c.text(), "fps": fps or "30", "mouse": self.mouse.isChecked()}

    def changed(self, *_a):
        self._tm.start(500)

    def preview_now(self):
        cap = P.cap_clean(self.build(True)) if self.build(True) else None
        self.stop_preview()
        if cap is None:
            return
        it = {"id": "_cap_pv", "is_capture": True, "cap": cap, "path": "capture://" + cap["kind"], "name": "preview"}
        self._pv_it = it
        try:
            if P.cap_is_direct(it):
                url, opts = P.cap_direct_load(cap)
                self.pv_eng.play(url, opts=opts)
            else:
                self.win.feeds.start(it)
                self.win.feeds.load(self.pv_eng, it, audio=False)
            self.status.setText(self.win.T("cap_prev_live"))
        except Exception as exc:
            self.status.setText(self.win.t("cap_prev_err", err=str(exc)[:120]))

    def _feed_changed(self, iid):
        if iid == "_cap_pv" and self._pv_it is not None and not self._closed:
            self.win.feeds.load(self.pv_eng, self._pv_it, audio=False)

    def stop_preview(self):
        try:
            self.pv_eng.stop()
        except Exception:
            pass
        ls = self.win.feeds.ls.pop("_cap_pv", None)
        if ls is not None:
            try:
                ls.stop()
            except Exception:
                pass
        self._pv_it = None

    def do_add(self):
        cap = self.build(False)
        if cap is None:
            return
        self.cap = cap
        self.accept()

    def done(self, r):
        self._closed = True
        try:
            self.win.feeds.changed.disconnect(self._feed_changed)
        except Exception:
            pass
        self.stop_preview()
        if self.kind != "audio":
            save_cfg({"cap_pv_h": int(self.pv_view.height())})
        self.pv_eng.close()
        super().done(r)

    def _bg(self, fn, then):
        def work():
            try:
                res = fn()
            except Exception:
                res = None
            self.win.ui_call.emit(lambda: then(res) if not self._closed else None)
        threading.Thread(target=work, daemon=True).start()


class CaptureMixin:
    def open_capture_dialog(self, kind, item=None):
        if not find_ffmpeg():
            QMessageBox.critical(self, P._ico_split(self.T("btn_capture"))[1], self.T("rtmp_no_ffmpeg"))
            return
        d = CaptureDialog(self, kind, item)
        if d.exec() != QDialog.Accepted or d.cap is None:
            return
        if item is not None:
            self.cap_apply(item, d.cap)
        else:
            self._add_cap(d.cap, P.cap_label(d.cap)[:80])
            self.status(self.t("st_cap_added", name=P.cap_label(d.cap)[:80]))

    def add_camera(self):
        self.open_capture_dialog("video")

    def add_screen(self):
        self.open_capture_dialog("screen")

    def add_window(self):
        self.open_capture_dialog("window")

    def add_audio_capture(self):
        self.open_capture_dialog("audio")


class IsfPanel(QDialog):
    """The ISF input's own panel (the classic window): shader (library / .fs file / code), picture size and fps, one control
    per ISF input; the running effect changes live."""
    _open = {}

    @classmethod
    def open_for(cls, win, it):
        old = cls._open.get(it["id"])
        if old is not None:
            old.show()
            old.raise_()
            old.activateWindow()
            return old
        d = cls(win, it)
        cls._open[it["id"]] = d
        d.show()
        return d

    def __init__(self, win, it):
        super().__init__(win)
        self.win, self.it = win, it
        T = win.T
        self.setAttribute(Qt.WA_DeleteOnClose)
        self.destroyed.connect(lambda *_a, i=it["id"]: IsfPanel._open.pop(i, None))
        self.setWindowTitle(win.t("isf_title", name=it.get("name") or "ISF"))
        self.resize(560, 640)
        self.setMinimumSize(460, 420)
        lay = QVBoxLayout(self)
        g = QGridLayout()
        g.addWidget(QLabel(T("isf_shader")), 0, 0)
        self.file_lbl = T("isf_file")
        self.lib = QComboBox()
        self.lib.addItems(list(P.ISF_LIBRARY) + [self.file_lbl])
        cap = it["cap"]
        self.lib.setCurrentText(cap.get("lib") if cap.get("lib") in P.ISF_LIBRARY else self.file_lbl)
        self.lib.activated.connect(lambda _i: self.on_lib())
        g.addWidget(self.lib, 0, 1)
        bf = QHBoxLayout()
        for key, fn in (("isf_open", self.open_file), ("isf_code", self.edit_code), ("isf_save", self.save_file)):
            bf.addWidget(win.kbtn(key, fn, ""))
        g.addLayout(bf, 0, 2)
        g.addWidget(QLabel(T("isf_size")), 1, 0)
        sf = QHBoxLayout()
        self.size = QComboBox()
        self.size.addItems(list(P.ISF_SIZES))
        self.size.setCurrentText(cap.get("size") or "1280x720")
        sf.addWidget(self.size)
        sf.addWidget(QLabel(T("web_fps")))
        self.fps = QComboBox()
        self.fps.addItems(list(P.ISF_FPS))
        self.fps.setCurrentText(cap.get("fps") or "30")
        sf.addWidget(self.fps)
        sf.addStretch(1)
        g.addLayout(sf, 1, 1, 1, 2)
        self.size.activated.connect(lambda _i: self.on_size())
        self.fps.activated.connect(lambda _i: self.on_size())
        self.desc = QLabel("")
        self.desc.setProperty("kind", "hint")
        self.desc.setWordWrap(True)
        g.addWidget(self.desc, 2, 0, 1, 3)
        g.setColumnStretch(1, 1)
        lay.addLayout(g)
        sep = QFrame()
        sep.setFrameShape(QFrame.HLine)
        lay.addWidget(sep)
        sc = QScrollArea()
        sc.setWidgetResizable(True)
        sc.setFrameShape(QFrame.NoFrame)
        self.bodyw = QWidget()
        sc.setWidget(self.bodyw)
        lay.addWidget(sc, 1)
        self.status = QLabel("")
        self.status.setProperty("kind", "hint")
        self.status.setWordWrap(True)
        lay.addWidget(self.status)
        bot = QHBoxLayout()
        bot.addWidget(win.kbtn("isf_reset", self.reset_vals, ""))
        bot.addWidget(win.kbtn("isf_restart", self.restart_t, ""))
        bot.addStretch(1)
        bot.addWidget(win.kbtn("btn_close", self.close, ""))
        lay.addLayout(bot)
        self.build_controls()
        self._tm = QTimer(self)
        self._tm.timeout.connect(self.refresh)
        self._tm.start(500)
        if it["id"] not in win.feeds.ls:
            win.feeds.start(it)
        self.refresh()

    def live(self):
        src = self.win.feeds.ls.get(self.it["id"])
        return src if isinstance(src, P.IsfSource) else None

    def set_param(self, name, value):
        self.it["cap"].setdefault("params", {})[name] = value
        s_ = self.live()
        if s_ is not None:
            s_.params[name] = value
        self.win.mark_dirty()

    def build_controls(self):
        old = self.bodyw.layout()
        if old is not None:
            QWidget().setLayout(old)                    # (the old controls go with a throw-away widget)
        g = QGridLayout(self.bodyw)
        g.setColumnStretch(1, 1)
        T, it = self.win.T, self.it
        try:
            meta, _code = P.isf_parse(it["cap"].get("src") or "")
        except ValueError as exc:
            self.desc.setText("")
            e = QLabel(str(exc))
            e.setStyleSheet(f"color:{P.THEMES[self.win.theme]['RED']}")
            e.setWordWrap(True)
            g.addWidget(e, 0, 0)
            return
        bits = [str(meta.get("DESCRIPTION") or "").strip()]
        if meta.get("CREDIT"):
            bits.append(self.win.t("isf_credit", c=str(meta["CREDIT"]).strip()))
        self.desc.setText("   ·   ".join(b for b in bits if b))
        if not meta["INPUTS"]:
            h = QLabel(T("isf_no_inputs"))
            h.setProperty("kind", "hint")
            g.addWidget(h, 0, 0)
        for r, d in enumerate(meta["INPUTS"]):
            name, ty = d["NAME"], d["TYPE"]
            lab = str(d.get("LABEL") or name)
            if self.win.lang != "pt":
                lab = P.ISF_LABEL_EN.get(lab, lab)
            g.addWidget(QLabel(lab[:40]), r, 0)
            cell = QHBoxLayout()
            g.addLayout(cell, r, 1)
            v = (it["cap"].get("params") or {}).get(name)
            v = P.isf_default(d) if v is None else v
            if ty == "float":
                try:
                    lo, hi = float(d.get("MIN", 0.0)), float(d.get("MAX", 1.0))
                except (TypeError, ValueError):
                    lo, hi = 0.0, 1.0
                if hi <= lo:
                    hi = lo + 1.0
                s = QSlider(Qt.Horizontal)
                s.setRange(0, 1000)
                fv = float(v) if isinstance(v, (int, float)) else lo
                s.setValue(int(round((fv - lo) / (hi - lo) * 1000)))
                lb = QLabel(f"{fv:.3f}")
                lb.setFixedWidth(56)
                s.valueChanged.connect(lambda x, n=name, lo=lo, hi=hi, lb=lb: (lb.setText(f"{lo + (hi - lo) * x / 1000:.3f}"),
                                                                              self.set_param(n, round(lo + (hi - lo) * x / 1000, 5))))
                cell.addWidget(s, 1)
                cell.addWidget(lb)
            elif ty == "bool":
                c = QCheckBox()
                c.setChecked(bool(v))
                c.toggled.connect(lambda on, n=name: self.set_param(n, bool(on)))
                cell.addWidget(c)
                cell.addStretch(1)
            elif ty == "event":
                cell.addWidget(self.win.kbtn("isf_fire", lambda n=name: self.live() is not None and self.live().fire(n), ""))
                cell.addStretch(1)
            elif ty == "long":
                vals = list(d.get("VALUES") or [])
                labs = [str(x) for x in (d.get("LABELS") or [])]
                if not vals:
                    try:
                        vals = list(range(int(d.get("MIN", 0)), int(d.get("MAX", 10)) + 1))[:200]
                    except (TypeError, ValueError):
                        vals = [0]
                labs = labs if len(labs) == len(vals) else [str(x) for x in vals]
                cb = QComboBox()
                cb.addItems(labs)
                try:
                    cb.setCurrentIndex(vals.index(int(v)))
                except (ValueError, TypeError):
                    cb.setCurrentIndex(0)
                cb.activated.connect(lambda k, n=name, vs=vals: self.set_param(n, int(vs[max(0, k)])))
                cell.addWidget(cb)
                cell.addStretch(1)
            elif ty == "color":
                col = (list(v) if isinstance(v, list) else [0, 0, 0, 1]) + [1.0] * 4
                sw = QPushButton("")
                sw.setFixedSize(46, 22)
                qc = QColor.fromRgbF(*[max(0.0, min(1.0, float(x))) for x in col[:3]])
                sw.setStyleSheet(f"background:{qc.name()}; border:1px solid #888;")

                def pick(_c=False, n=name, s=sw, a=float(col[3])):
                    from PySide6.QtWidgets import QColorDialog
                    c = QColorDialog.getColor(QColor(s.styleSheet().split(":")[1].split(";")[0]), self, self.win.t("isf_title", name=n))
                    if c.isValid():
                        s.setStyleSheet(f"background:{c.name()}; border:1px solid #888;")
                        self.set_param(n, [round(c.redF(), 4), round(c.greenF(), 4), round(c.blueF(), 4), a])
                sw.clicked.connect(pick)
                cell.addWidget(sw)
                cell.addWidget(self.win.kbtn("isf_pick", pick, ""))
                cell.addStretch(1)
            elif ty == "point2D":
                try:
                    mn = [float(x) for x in (d.get("MIN") or [0, 0])][:2]
                    mx = [float(x) for x in (d.get("MAX") or [])][:2]
                except (TypeError, ValueError):
                    mn, mx = [0, 0], []
                if len(mx) < 2:
                    sw_, sh_ = (int(x) for x in (it["cap"].get("size") or "1280x720").split("x"))
                    mx = [float(sw_), float(sh_)]
                mn = (mn + [0, 0])[:2]
                p = (list(v) if isinstance(v, list) else [0, 0]) + [0, 0]
                cur = [float(p[0]), float(p[1])]
                for k_, lab_ in enumerate(("X", "Y")):
                    cell.addWidget(QLabel(lab_))
                    s = QSlider(Qt.Horizontal)
                    s.setRange(0, 1000)
                    span = (mx[k_] - mn[k_]) or 1.0
                    s.setValue(int(round((cur[k_] - mn[k_]) / span * 1000)))
                    s.valueChanged.connect(lambda x, k_=k_, n=name, cur=cur, lo=mn[k_], sp=span:
                                           (cur.__setitem__(k_, lo + sp * x / 1000), self.set_param(n, [round(cur[0], 4), round(cur[1], 4)])))
                    cell.addWidget(s, 1)
            elif ty == "image":
                lb = QLabel(os.path.basename(v) if isinstance(v, str) and v else T("isf_no_image"))
                lb.setMinimumWidth(200)

                def choose(_c=False, n=name, lb=lb):
                    f, _ = QFileDialog.getOpenFileName(self, T("isf_image"), "", T("isf_image") + " (*.png *.jpg *.jpeg *.bmp *.gif *.webp *.tif *.tiff);;* (*.*)")
                    if f:
                        lb.setText(os.path.basename(f))
                        self.set_param(n, f)
                cell.addWidget(lb)
                cell.addWidget(self.win.kbtn("isf_choose", choose, ""))
                cell.addStretch(1)
            else:
                h = QLabel(self.win.t("isf_unsupported", t=ty))
                h.setProperty("kind", "hint")
                cell.addWidget(h)
        g.setRowStretch(len(meta["INPUTS"]) + 1, 1)

    def use_shader(self, src, lib="", path=""):
        try:
            P.isf_parse(src)
        except ValueError as exc:
            QMessageBox.critical(self, self.win.t("isf_title", name=""), str(exc))
            return False
        it = self.it
        auto = (it.get("name") or "") == f"ISF · {P.cap_label(it['cap'])}"[:80]
        it["cap"] = P.cap_clean(dict(it["cap"], src=src, lib=lib, path=path, params={})) or it["cap"]
        if auto:
            it["name"] = f"ISF · {P.cap_label(it['cap'])}"[:80]
            self.win.refresh_rows()
            self.setWindowTitle(self.win.t("isf_title", name=it["name"]))
        s_ = self.live()
        if s_ is not None:
            s_.params = {}
            s_.set_shader(src)
            s_.restart_time()
        self.win.mark_dirty()
        self.build_controls()
        return True

    def on_lib(self):
        name = self.lib.currentText()
        if name in P.ISF_LIBRARY:
            self.use_shader(P.ISF_LIBRARY[name], lib=name)
        else:
            self.open_file()

    def open_file(self):
        T = self.win.T
        f, _ = QFileDialog.getOpenFileName(self, T("isf_open"), "", "ISF (*.fs *.frag *.isf *.glsl *.txt);;* (*.*)")
        if not f:
            cap = self.it["cap"]
            self.lib.setCurrentText(cap.get("lib") if cap.get("lib") in P.ISF_LIBRARY else self.file_lbl)
            return
        try:
            with open(f, encoding="utf-8", errors="replace") as fh:
                src = fh.read(400000)
        except OSError as exc:
            QMessageBox.critical(self, T("isf_open"), str(exc))
            return
        if self.use_shader(src, path=f):
            self.lib.setCurrentText(self.file_lbl)

    def edit_code(self):
        T = self.win.T
        d = QDialog(self)
        d.setWindowTitle(T("isf_code"))
        d.resize(760, 620)
        lay = QVBoxLayout(d)
        txt = QPlainTextEdit(self.it["cap"].get("src") or "")
        txt.setLineWrapMode(QPlainTextEdit.NoWrap)
        f = QFont("Consolas" if P.IS_WIN else "Menlo" if P.IS_MAC else "Monospace")
        f.setPointSize(10)
        txt.setFont(f)
        lay.addWidget(txt, 1)
        bb = QHBoxLayout()
        h = QLabel(T("isf_code_hint"))
        h.setProperty("kind", "hint")
        bb.addWidget(h)
        bb.addStretch(1)

        def apply_code(close=False):
            if self.use_shader(txt.toPlainText(), lib="", path=self.it["cap"].get("path") or ""):
                self.lib.setCurrentText(self.file_lbl)
                if close:
                    d.accept()
        bb.addWidget(self.win.kbtn("isf_apply", lambda: apply_code(False), ""))
        bb.addWidget(self.win.kbtn("btn_apply_close", lambda: apply_code(True), "accent"))
        bb.addWidget(self.win.kbtn("btn_close", d.reject, ""))
        lay.addLayout(bb)
        d.exec()

    def save_file(self):
        T, it = self.win.T, self.it
        src = it["cap"].get("src") or ""
        base = it["cap"].get("lib") or os.path.splitext(os.path.basename(it["cap"].get("path") or ""))[0] or "shader"
        f, _ = QFileDialog.getSaveFileName(self, T("isf_save"), re.sub(r'[\\/:*?"<>|]+', "_", base) + ".fs", "ISF (*.fs);;* (*.*)")
        if not f:
            return
        vals = it["cap"].get("params") or {}
        m_ = re.search(r"/\*\s*(\{.*?\})\s*\*/", src, re.S)
        if vals and m_:
            try:
                meta, _c = P.isf_parse(src)
                for d in meta["INPUTS"]:
                    if d["NAME"] in vals and d["TYPE"] in ("float", "bool", "long", "color", "point2D"):
                        d["DEFAULT"] = vals[d["NAME"]]
                src = src[:m_.start()] + "/*" + json.dumps(meta, indent=2, ensure_ascii=False) + "*/" + src[m_.end():]
            except (ValueError, TypeError):
                pass
        try:
            with open(f, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(src)
        except OSError as exc:
            QMessageBox.critical(self, T("isf_save"), str(exc))
            return
        self.win.status(self.win.t("isf_saved", p=f))

    def on_size(self):
        it = self.it
        new = P.cap_clean(dict(it["cap"], size=self.size.currentText(), fps=self.fps.currentText()))
        if new is None or (new["size"], new["fps"]) == (it["cap"].get("size"), it["cap"].get("fps")):
            return
        s_ = self.live()
        if new["size"] == it["cap"].get("size") and s_ is not None:     # only the rate: the running shader renders at it
            it["cap"]["fps"] = new["fps"]
            s_.fps = float(new["fps"] or 30) or 30.0
            self.win.mark_dirty()
            return
        self.win.cap_apply(it, new)
        self.win.feeds.start(it)

    def reset_vals(self):
        self.it["cap"]["params"] = {}
        s_ = self.live()
        if s_ is not None:
            s_.params = {}
        self.build_controls()

    def restart_t(self):
        s_ = self.live()
        if s_ is not None:
            s_.restart_time()

    def refresh(self):
        th = P.THEMES[self.win.theme]
        s_ = self.live()
        if s_ is None:
            txt, col = self.win.T("isf_idle"), th.get("MUTED", "#999")
        elif s_.compile_error:
            txt, col = self.win.t("isf_err", e=s_.compile_error[:600]), th["RED"]
        elif s_.state == "error":
            txt, col = s_.error, th["RED"]
        else:
            txt, col = s_.progress or self.win.T("isf_starting"), th.get("MUTED", "#999")
        self.status.setText(txt)
        self.status.setStyleSheet(f"color:{col}")


class IsfMixin:
    def open_isf_panel(self, it):
        return IsfPanel.open_for(self, it)

    def add_isf(self):
        """Import › ISF: a new effect input (the library's first effect); its panel opens right away (as the classic one)."""
        name = next(iter(P.ISF_LIBRARY))
        it = self._add_cap({"kind": "isf", "lib": name, "src": P.ISF_LIBRARY[name], "size": "1280x720", "fps": "30"}, f"ISF · {name}")
        if it is not None:
            self.feeds.start(it)
            self.open_isf_panel(it)


class NdiInputDialog(QDialog):
    """Import › NDI Input (the classic window): every NDI source on the network, a preview of the clicked one, Low Bandwidth /
    Low Latency, Import (several at once) or a typed source; item given = its Options («Apply and close»)."""
    PV_ID = "_ndi_pv"

    def __init__(self, win, item=None):
        super().__init__(win)
        self.win, self.item = win, item
        T = win.T
        self.setWindowTitle(P._ico_split(T("btn_ndi"))[1] or T("btn_ndi"))
        self.resize(940, 520)
        self.setMinimumSize(780, 400)
        self._closed = False
        self.opened = time.time()
        self.busy = False
        self.seeded = False
        lay = QVBoxLayout(self)
        top = QHBoxLayout()
        left = QVBoxLayout()
        left.addWidget(QLabel(T("ndi_edit_hint" if item else "ndi_win_hint")))
        self.lb = QListWidget()
        self.lb.setSelectionMode(QAbstractItemView.SingleSelection if item else QAbstractItemView.ExtendedSelection)
        left.addWidget(self.lb, 1)
        self.low = QCheckBox(T("ndi_low_bw"))
        self.low.setChecked(bool(item.get("ndi_low_bw")) if item else False)
        left.addWidget(self.low)
        self.ll = QCheckBox(T("ndi_low_lat"))
        self.ll.setChecked(bool(item.get("ndi_lowlat")) if item else False)
        left.addWidget(self.ll)
        self.status = QLabel("")
        self.status.setWordWrap(True)
        left.addWidget(self.status)
        self.diag = QLabel("")
        self.diag.setWordWrap(True)
        self.diag.setProperty("kind", "hint")
        left.addWidget(self.diag)
        top.addLayout(left, 1)
        right = QVBoxLayout()
        right.addWidget(QLabel(T("ndi_preview")))
        self.pv_eng = OutputEngine(muted=True)
        self.pv_view = VideoView(self.pv_eng, T("ndi_preview_pick"))
        self.pv_view.setFixedSize(480, 270)
        right.addWidget(self.pv_view)
        self.pv_name = QLabel("")
        self.pv_name.setProperty("kind", "hint")
        right.addWidget(self.pv_name)
        right.addStretch(1)
        top.addLayout(right)
        lay.addLayout(top, 1)
        row = QHBoxLayout()
        row.addWidget(win.kbtn("btn_apply_close" if item else "ndi_btn_import", self.do_import, "accent"))
        row.addStretch(1)
        row.addWidget(win.kbtn("ndi_manual", self.manual, ""))
        row.addWidget(win.kbtn("ndi_btn_close", self.reject, ""))
        lay.addLayout(row)
        self.lb.itemDoubleClicked.connect(lambda _w: self.do_import())
        self.lb.itemSelectionChanged.connect(self.on_pick)
        self.low.toggled.connect(lambda _v: self.pv_start(self._pv_name, force=True) if self._pv_name else None)
        self._pv_name, self._pv_low = None, None
        win.feeds.changed.connect(self._feed_changed)
        self.scan(5000 if P.NDI._find is None else 2500)
        self._auto = QTimer(self)
        self._auto.timeout.connect(lambda: self.scan(300, quiet=True))
        self._auto.start(3000)

    def _feed_changed(self, iid):
        if iid == self.PV_ID and not self._closed and self._pv_name:
            ls = self.win.feeds.ls.get(self.PV_ID)
            if ls is not None and ls.state == "live":
                self.win.feeds.load(self.pv_eng, self._pv_item, audio=False)
            elif ls is not None:
                self.pv_view.note = self.win.T("ndi_preview_err" if ls.state == "error" else "ndi_preview_wait")
                self.pv_view.update()

    def pv_stop(self):
        ls = self.win.feeds.ls.pop(self.PV_ID, None)
        if ls is not None:
            try:
                ls.stop()
            except Exception:
                pass
        try:
            self.pv_eng.stop()
        except Exception:
            pass

    def pv_start(self, name, force=False):
        low = self.low.isChecked()
        if not force and self._pv_name == name and self._pv_low == low:
            return
        self.pv_stop()
        self._pv_name, self._pv_low = name, low
        self._pv_item = {"id": self.PV_ID, "path": "ndi://" + name, "is_ndi": True, "ndi_source": name, "ndi_low_bw": low, "name": name}
        self.pv_name.setText(name)
        self.pv_view.note = self.win.T("ndi_preview_wait")
        self.win.feeds.start(self._pv_item)
        self._feed_changed(self.PV_ID)

    def on_pick(self):
        sel = self.lb.selectedItems()
        if sel:
            self.pv_start(sel[-1].text())

    def fill(self, found, err):
        self.diag.setText(P.NDI.diagnostics(self.win.T))
        keep = {w.text() for w in self.lb.selectedItems()}
        if self.item is not None:
            if self.item["ndi_source"] not in found:
                found = found + [self.item["ndi_source"]]
            if not self.seeded:
                self.seeded = True
                keep = {self.item["ndi_source"]}
        self.lb.blockSignals(True)
        self.lb.clear()
        for name in sorted(found, key=str.lower):
            w = QListWidgetItem(name)
            self.lb.addItem(w)
            w.setSelected(name in keep)
        self.lb.blockSignals(False)
        if err:
            self.status.setText(self.win.t("ndi_err_item", err=err.strip().splitlines()[-1][:90]))
        elif found:
            self.status.setText(self.win.t("ndi_win_found", n=len(found)))
        else:
            self.status.setText(self.win.T("ndi_win_none_hint" if time.time() - self.opened > 8 else "ndi_win_none"))
        if keep and not self._pv_name:
            self.on_pick()

    def scan(self, wait_ms, quiet=False):
        if self.busy:
            return
        self.busy = True
        if not quiet:
            self.status.setText(self.win.T("ndi_win_searching"))

        def work():
            found, err = [], ""
            try:
                found = [n for n, _s in P.NDI.sources(wait_ms=wait_ms)]
                self.win.__dict__["_ndi_cache"] = list(found)
            except Exception:
                import traceback
                err = traceback.format_exc()
            self.win.ui_call.emit(lambda: self._done(found, err))
        threading.Thread(target=work, daemon=True).start()

    def _done(self, found, err):
        self.busy = False
        if not self._closed:
            self.fill(found, err)

    def do_import(self):
        names = [w.text() for w in self.lb.selectedItems()]
        if not names:
            self.status.setText(self.win.T("ndi_win_pick"))
            return
        if self.item is not None:
            self.win.ndi_apply(self.item, names[0], self.low.isChecked(), self.ll.isChecked())
            self.accept()
            return
        for n in names:
            self.win.ndi_add_source(n, self.low.isChecked(), self.ll.isChecked())
        self.status.setText(self.win.t("ndi_win_imported", n=len(names)))

    def manual(self):
        name, ok = QInputDialog.getText(self, P._ico_split(self.win.T("btn_ndi"))[1], self.win.T("ask_ndi_manual"))
        name = (name or "").strip()[:200]
        if ok and name:
            if self.item is not None:
                self.win.ndi_apply(self.item, name, self.low.isChecked(), self.ll.isChecked())
                self.accept()
            else:
                self.win.ndi_add_source(name, self.low.isChecked(), self.ll.isChecked())

    def done(self, r):
        self._closed = True
        self._auto.stop()
        try:
            self.win.feeds.changed.disconnect(self._feed_changed)
        except Exception:
            pass
        self.pv_stop()
        self.pv_eng.close()
        super().done(r)


class NdiInMixin:
    def add_ndi(self, item=None):
        if not (P.NDI.available and P.NDI.init()):
            QMessageBox.critical(self, P._ico_split(self.T("btn_ndi"))[1], self.t("no_ndi"))
            return
        if not find_ffmpeg():
            QMessageBox.critical(self, P._ico_split(self.T("btn_ndi"))[1], self.T("rtmp_no_ffmpeg"))
            return
        NdiInputDialog(self, item).exec()

    def ndi_add_source(self, name, low=False, lowlat=False):
        self._add_item(self._new_item("ndi://" + name, is_ndi=True, ndi_source=name, ndi_low_bw=bool(low), ndi_lowlat=bool(lowlat),
                                      name=name))
        self.status(self.t("st_ndi_added", name=name))

    def ndi_apply(self, it, source, low, lowlat):
        if (it.get("name") or "") == it.get("ndi_source"):
            it["name"] = source
        it["ndi_source"], it["path"], it["ndi_low_bw"], it["ndi_lowlat"] = source, "ndi://" + source, bool(low), bool(lowlat)
        ls = self.feeds.ls.pop(it["id"], None)
        if ls is not None:
            try:
                ls.stop()
            except Exception:
                pass
        for o in self.outs:
            if o.eng.cur is it:
                self._start(o, it)
        self.mark_dirty()
        self.refresh_rows()
        self.status(self.t("st_ndi_applied", name=it["name"]))


class UndoMixin:
    """Undo / redo of the item list (Ctrl+Z · Ctrl+Shift+Z / Ctrl+Y) and the session's history of actions (About › History),
    as the classic interface: a snapshot every 0.4 s when the list changed; a slider being dragged is one step."""
    UR_KEYS = P.App.UR_KEYS
    UR_NAMES = P.App.UR_NAMES

    def log_action(self, text):
        log = self.__dict__.setdefault("_act_log", [])
        log.append((time.strftime("%H:%M:%S"), str(text)))
        if len(log) > 3000:
            del log[:500]

    @staticmethod
    def _ur_val(it, k):
        v = it.get(k)
        if k == "cd" and isinstance(v, dict):
            v = {a: b for a, b in v.items() if a not in ("running", "acc", "t0") and not str(a).startswith("_")}
        return v

    def _ur_sig1(self, it):
        try:
            return json.dumps({k: self._ur_val(it, k) for k in self.UR_KEYS}, sort_keys=True, default=str)
        except Exception:
            return str(id(it))

    def _ur_take(self):
        import copy
        order, data, sig = [], {}, {}
        for it in self.items:
            iid = it["id"]
            order.append(iid)
            d = {}
            for k, v in it.items():
                if str(k).startswith("_"):
                    continue
                try:
                    d[k] = copy.deepcopy(v)
                except Exception:
                    d[k] = v
            data[iid] = d
            sig[iid] = self._ur_sig1(it)
        return order, data, sig

    def _ur_name(self, d):
        n = d.get("name") or os.path.basename(str(d.get("path") or "")) or "?"
        return n if len(n) <= 40 else n[:39] + "…"

    def _ur_describe(self, old, new):
        o_ord, o_dat, o_sig = old
        n_ord, n_dat, n_sig = new
        added = [i for i in n_ord if i not in o_sig]
        removed = [i for i in o_ord if i not in n_sig]
        names = lambda ids, dat: ", ".join(self._ur_name(dat[i]) for i in ids[:3]) + (f" (+{len(ids) - 3})" if len(ids) > 3 else "")
        if added:
            return self.t("ur_added", names=names(added, n_dat)), ("add", tuple(added)), False
        if removed:
            return self.t("ur_removed", names=names(removed, o_dat)), ("rem", tuple(removed)), False
        changed, keys, bg = [], [], True
        for i in n_ord:
            if o_sig.get(i) == n_sig.get(i):
                continue
            changed.append(i)
            for k in self.UR_KEYS:
                a_, b_ = self._ur_val(o_dat[i], k), self._ur_val(n_dat[i], k)
                if a_ != b_:
                    if not (k == "name" and not a_):
                        bg = False
                    lab = self.UR_NAMES.get(self.lang, {}).get(k) or self.UR_NAMES["pt"].get(k, k)
                    if lab not in keys:
                        keys.append(lab)
        if changed:
            return (self.t("ur_changed", names=names(changed, n_dat), keys=", ".join(keys[:4])), ("chg", tuple(changed), tuple(keys)), bg)
        if o_ord != n_ord:
            return self.T("ur_moved"), ("mov",), False
        return "", None, True

    def ur_check(self):
        base = self.__dict__.get("_ur_base")
        if base is None:
            self._ur_base = self._ur_take()
            return
        order = [it["id"] for it in self.items]
        sig = {it["id"]: self._ur_sig1(it) for it in self.items}
        if base[0] == order and base[2] == sig:
            return
        new = self._ur_take()
        text, key, bg = self._ur_describe(base, new)
        self._ur_base = new
        if bg or key is None:
            return
        undo = self.__dict__.setdefault("_ur_undo", [])
        now = time.monotonic()
        if undo and undo[-1]["key"] == key and now - undo[-1]["t"] < 1.2 and key[0] == "chg":
            undo[-1]["t"], undo[-1]["text"] = now, text
        else:
            undo.append({"state": base, "text": text, "key": key, "t": now})
            if len(undo) > 100:
                del undo[0]
            self.log_action(text)
        self.__dict__["_ur_redo"] = []

    def _ur_apply(self, state):
        import copy
        order, data, _sig = state
        cur = {it["id"]: it for it in self.items}
        new_items = []
        for iid in order:
            d = data[iid]
            it = cur.get(iid)
            if it is None:
                it = copy.deepcopy(d)
                try:
                    self._id = max(self._id, int(str(iid).lstrip("qi")))
                except ValueError:
                    pass
            else:
                for k in self.UR_KEYS:
                    if k not in d:
                        continue
                    if k == "cd" and isinstance(it.get("cd"), dict) and isinstance(d.get("cd"), dict):
                        it["cd"].update({a: copy.deepcopy(b) for a, b in d["cd"].items()
                                         if a not in ("running", "acc", "t0") and not str(a).startswith("_")})
                    else:
                        it[k] = copy.deepcopy(d[k])
            new_items.append(it)
        self.items = new_items
        if self.__dict__.get("ip_item") is not None and not any(it is self.ip_item for it in self.items):
            try:
                self.ip_clear()
            except Exception:
                pass
        self.sel = min(self.sel, len(self.items) - 1)
        self.mark_dirty()
        self.refresh_rows()
        self._ur_base = self._ur_take()

    def undo(self):
        self.ur_check()
        undo = self.__dict__.setdefault("_ur_undo", [])
        if not undo:
            self.status(self.T("ur_none_undo"))
            return
        step = undo.pop()
        cur = self._ur_take()
        self._ur_apply(step["state"])
        self.__dict__.setdefault("_ur_redo", []).append({"state": cur, "text": step["text"], "key": step["key"], "t": 0.0})
        self.log_action(self.t("ur_do_undo", what=step["text"]))
        self.status(self.t("st_undone", what=step["text"]))

    def redo(self):
        self.ur_check()
        redo = self.__dict__.setdefault("_ur_redo", [])
        if not redo:
            self.status(self.T("ur_none_redo"))
            return
        step = redo.pop()
        cur = self._ur_take()
        self._ur_apply(step["state"])
        self.__dict__.setdefault("_ur_undo", []).append({"state": cur, "text": step["text"], "key": step["key"], "t": 0.0})
        self.log_action(self.t("ur_do_redo", what=step["text"]))
        self.status(self.t("st_redone", what=step["text"]))

    def ur_init(self):
        """The timer, the built-in keys and the other actions in the history (play, stop, views, outputs, shows)."""
        self._ur_tm = QTimer(self)
        self._ur_tm.timeout.connect(lambda: self.ur_check() if not self.__dict__.get("_ur_off") else None)
        self._ur_tm.start(400)

        def text_focus():
            fw = QApplication.focusWidget()
            return isinstance(fw, (QLineEdit, QPlainTextEdit, QSpinBox, QDoubleSpinBox)) or (
                isinstance(fw, QComboBox) and fw.isEditable())
        for combo, fn in ((("Ctrl+Z",), self.undo), (("Ctrl+Shift+Z", "Ctrl+Y"), self.redo),
                          (("Ctrl+T",) if self.lang == "pt" else ("Ctrl+A",), lambda: self.table.selectAll()),
                          (("Ctrl+Shift+G",), self.run_gdi_probe)):
            for c in combo:
                sc = QShortcut(QKeySequence(c), self)
                sc.setContext(Qt.WindowShortcut)
                sc.activated.connect(lambda fn=fn: None if (self.kb_locked or text_focus()) else fn())

        def wrap(name, fmt):
            fn = getattr(self, name, None)
            if fn is None:
                return

            def w(*a, **k):
                res = fn(*a, **k)
                try:
                    txt = fmt(res, *a, **k)
                    if txt:
                        self.log_action(txt)
                except Exception:
                    pass
                return res
            setattr(self, name, w)
        wrap("_start", lambda _r, o, it, *a, **k: self.t("ur_play", name=self._ur_name(it), out=f" · {o.name.text()}"))
        wrap("_set_view", lambda _r, k, save=True: self.t("ur_view", v=self.T("view_" + VIEWS[k]) if 0 <= k < len(VIEWS) else k))
        wrap("add_output", lambda r, *a, **k: (self.ur_hook_card(r), self.t("ur_out_add", name=r.name.text()))[1]
             if r is not None and hasattr(r, "name") else None)
        wrap("load_data", lambda _r, d, path: self.t("ur_pl_open", p=os.path.basename(str(path or ""))))
        wrap("save_show", lambda _r, *a, **k: self.t("ur_pl_save", p=os.path.basename(str(self.show_path or ""))))
        for o in self.outs:
            self.ur_hook_card(o)

    def run_gdi_probe(self):
        """Ctrl+Shift+G (Windows): runs a few interface operations 200 times each and reports how many GDI objects each one
        leaves behind (0 = clean) - the classic diagnostic, on this interface's widgets."""
        if sys.platform != "win32":
            return
        w = QDialog(self)
        w.setWindowTitle("GDI probe")
        lay = QVBoxLayout(w)
        tl = Timeline()
        tl.set(1.0, 100.0)
        lab = QLabel("x")
        lay.addWidget(tl)
        lay.addWidget(lab)
        w.resize(360, 200)
        w.show()
        QApplication.processEvents()
        res = []

        def run(name, fn, n=200):
            for _ in range(5):
                fn(0)
            QApplication.processEvents()
            before = P.gdi_count()
            for i in range(n):
                fn(i)
                if i % 10 == 0:
                    QApplication.processEvents()
            QApplication.processEvents()
            res.append((name, P.gdi_count() - before))
        run("native_monitors()", lambda i: P.native_monitors(), 100)
        run("QLabel text", lambda i: lab.setText(f"00:{i % 60:02d} / 01:00"))
        run("QLabel style", lambda i: lab.setStyleSheet("color:red;" if i % 2 else "color:white;"))
        run("Timeline redraw", lambda i: (tl.set(float(i % 100), 100.0), tl.repaint()))
        w.close()
        P.diag_log("qt GDI probe (objects left behind per 200 runs): " + " | ".join(f"{n}: {d:+d}" for n, d in res))
        QMessageBox.information(self, "GDI probe", "\n".join(f"{n}: {d:+d}" for n, d in res) + "\n\n(0 = clean)")

    def ur_hook_card(self, o):
        if getattr(o, "_ur_hooked", False):
            return
        o._ur_hooked = True
        fn = o._stop

        def st(*a, **k):
            r = fn(*a, **k)
            self.log_action(self.t("ur_stop", out=o.name.text()))
            return r
        o._stop = st


class StartupMixin:
    """The classic interface's start-up windows: another copy already open, the first start's installs (one administrator
    prompt), the welcome (new / open / last show), a graphics card that limits the app; and the notices of later: hardware
    decoding refused, Deno for YouTube."""

    def startup_windows(self):
        QTimer.singleShot(100, self.show_welcome)
        QTimer.singleShot(400, self.other_copy_check)
        QTimer.singleShot(700, self.first_setup)
        QTimer.singleShot(2500, self.dual_info)

    def _center(self, d, third=True):
        d.adjustSize()
        g = self.frameGeometry()
        d.move(g.x() + max(0, (g.width() - d.width()) // 2), g.y() + max(0, (g.height() - d.height()) // (3 if third else 2)))

    def other_copy_check(self):
        if not P._LOG.get("other_instance"):
            return
        if self.__dict__.get("_welcome") is not None:
            QTimer.singleShot(300, self.other_copy_check)
            return
        r = QMessageBox.warning(self, self.T("dup_title"), self.T("dup_q"), QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if r != QMessageBox.Yes:
            P.diag_log("another copy was already open: this one closes (user's choice)")
            QTimer.singleShot(50, self.close)

    def first_setup(self):
        jobs = list(P._FIRST_SETUP["jobs"])
        if not jobs:
            return
        if self.__dict__.get("_welcome") is not None:
            QTimer.singleShot(300, self.first_setup)
            return
        P._FIRST_SETUP["jobs"] = []
        T = self.T
        d = QDialog(self)
        d.setWindowTitle(T("fs_title"))
        d.setWindowFlag(Qt.WindowStaysOnTopHint, True)
        lay = QVBoxLayout(d)
        h = QLabel(T("fs_head"))
        f = h.font()
        f.setPointSize(11)
        f.setBold(True)
        h.setFont(f)
        h.setWordWrap(True)
        h.setFixedWidth(520)
        lay.addWidget(h)
        kinds = [k for k, _n, _f in jobs]
        for k in ("vcam", "fw"):
            if k in kinds:
                lb = QLabel("•  " + T("fs_" + k))
                lb.setWordWrap(True)
                lay.addWidget(lb)
        u = QLabel(T("fs_uac"))
        u.setProperty("kind", "hint")
        u.setWordWrap(True)
        lay.addWidget(u)
        st = QLabel("")
        st.setWordWrap(True)
        lay.addWidget(st)
        row = QHBoxLayout()
        row.addStretch(1)
        go_b = self.kbtn("fs_go", lambda: go(), "accent")
        later_b = self.kbtn("fs_later", d.close, "")
        row.addWidget(go_b)
        row.addWidget(later_b)
        lay.addLayout(row)
        threads = []

        def watch():
            if any(t.is_alive() for t in threads):
                QTimer.singleShot(400, watch)
                return
            ok = "vcam" not in kinds or P._mmpvcam_registered()
            st.setText(T("fs_done" if ok else "fs_warn"))
            st.setStyleSheet(f"color:{'#2fbf71' if ok else P.THEMES[self.theme]['RED']}")
            QTimer.singleShot(2500 if ok else 6000, d.close)

        def go():
            go_b.setEnabled(False)
            later_b.setEnabled(False)
            st.setText(T("fs_working"))
            for k in ("fw", "vcam"):
                for kk, name, fn in jobs:
                    if kk == k:
                        t = threading.Thread(target=fn, daemon=True, name=name)
                        t.start()
                        threads.append(t)
            QTimer.singleShot(400, watch)
        d.setAttribute(Qt.WA_DeleteOnClose)
        d.show()
        self._center(d)

    def _gl_probe(self):
        """Which OpenGL this computer gives (Qt's own context): bad = Windows' software «GDI Generic» / no OpenGL 2; no33 = no 3.3."""
        try:
            ctx = QOpenGLContext()
            if not ctx.create():
                return {"bad": True, "ver": "—", "ren": "?"}
            surf = QOffscreenSurface()
            surf.create()
            ctx.makeCurrent(surf)
            f = ctx.functions()
            GL_VERSION, GL_RENDERER = 0x1F02, 0x1F01
            ver = str(f.glGetString(GL_VERSION) or "")
            ren = str(f.glGetString(GL_RENDERER) or "")
            fmt = ctx.format()
            ctx.doneCurrent()
            m_ = re.match(r"\s*(\d+)\.(\d+)", ver)
            major, minor = (int(m_.group(1)), int(m_.group(2))) if m_ else (fmt.majorVersion(), fmt.minorVersion())
            res = {"ver": ver.split(" ")[0] or ver, "ren": ren, "bad": bool(major and (major < 2 or "GDI Generic" in ren))}
            if not res["bad"] and not P.IS_MAC:
                res["no33"] = (major, minor) < (3, 3)
            P.diag_log(f"qt OpenGL check: {ren} · {ver}" + (" -> limited" if res["bad"] else ""))
            return res
        except Exception as exc:
            P.diag_log(f"qt OpenGL check: {exc}")
            return {}

    def dual_info(self):
        if self.__dict__.get("_welcome") is not None:
            QTimer.singleShot(500, self.dual_info)
            return
        probe = self._gl_probe()
        if not probe.get("bad") and not probe.get("no33"):
            return
        err = self.t("di_gl", ren=probe.get("ren") or "?", ver=probe.get("ver") or "?")
        sig = (probe.get("ren") or "") + "|" + (probe.get("ver") or "")
        off = load_cfg().get("dual_info_off")
        if off and (off is True or off == sig):
            return
        T = self.T
        d = QDialog(self)
        d.setWindowTitle(T("di_title"))
        lay = QVBoxLayout(d)
        for txt, hint in ((T("di_head"), False), (T("di_list") + ("\n" + T("di_cda") if probe.get("no33") else ""), False),
                          (self.t("di_reason", err=err[:500]), True), (T("di_tip"), True)):
            lb = QLabel(txt)
            lb.setWordWrap(True)
            lb.setFixedWidth(560)
            if hint:
                lb.setProperty("kind", "hint")
            lay.addWidget(lb)
        row = QHBoxLayout()
        dont = QCheckBox(T("di_dont"))
        row.addWidget(dont)
        row.addStretch(1)
        ok = QPushButton("OK")
        ok.setProperty("kind", "accent")
        ok.clicked.connect(d.accept)
        row.addWidget(ok)
        lay.addLayout(row)
        d.finished.connect(lambda _r: save_cfg({"dual_info_off": sig}) if dont.isChecked() else None)
        d.setAttribute(Qt.WA_DeleteOnClose)
        d.show()
        self._center(d)

    def show_welcome(self):
        """New show / Open a show / Open the last show (the classic window, on top of the app at start)."""
        T = self.T
        d = QDialog(self)
        self._welcome = d
        d.setWindowTitle(T("welcome_title"))
        d.setFixedSize(420, 280)
        d.setWindowFlag(Qt.WindowStaysOnTopHint, True)
        lay = QVBoxLayout(d)
        h = QLabel(T("welcome_title"))
        f = h.font()
        f.setPointSize(14)
        f.setBold(True)
        h.setFont(f)
        h.setAlignment(Qt.AlignCenter)
        lay.addSpacing(18)
        lay.addWidget(h)
        lay.addSpacing(14)
        last = load_cfg().get("qt_last_show") or load_cfg().get("last_playlist") or ""
        res = {"v": "new"}

        def pick(v):
            res["v"] = v
            d.accept()
        for key, v, kind in (("welcome_new", "new", "accent"), ("welcome_load", "load", ""), ("welcome_last", "last", "")):
            b = self.kbtn(key, lambda v=v: pick(v), kind)
            b.setFixedWidth(230)
            if v == "last":
                b.setEnabled(bool(last) and os.path.exists(last))
            lay.addWidget(b, 0, Qt.AlignHCenter)
        lay.addStretch(1)
        d.finished.connect(lambda _r: self.__dict__.__setitem__("_welcome", None))
        d.show()
        self._center(d, third=False)
        d.exec()
        self.raise_()
        self.activateWindow()
        if res["v"] == "load":
            self.ask_open()
        elif res["v"] == "last":
            if last and os.path.exists(last):
                if os.path.abspath(last) != os.path.abspath(self.show_path or ""):
                    self.open_show(last)
            else:
                self.status(self.t("st_pl_open_err", err="no last show"))

    # ---- later notices
    def gpu_warn(self, key, popup=False, **kw):
        seen = self.__dict__.setdefault("_gpu_warned", set())
        txt = self.t("gpu_" + key, **kw)
        P.diag_log("graphics card: " + txt)
        if key in seen:
            return
        seen.add(key)
        self.status(txt)
        if popup and not any(o.eng.cur is not None for o in self.outs):
            QTimer.singleShot(200, lambda: QMessageBox.warning(self, self.T("gpu_title"), txt))

    def gpu_check_hw(self, o):
        """After a video started: the graphics card could not decode it (said once per codec), or HAP / DXV this libmpv cannot open."""
        cur = o.eng.cur
        if cur is None or (cur.get("is_youtube") and not cur.get("yt_hw", True)) or cur.get("hw", True) is False \
                or load_cfg().get("hw_warn_off") or cur.get("is_capture") or cur.get("is_countdown") or cur.get("is_slideshow"):
            return
        try:
            m = o.eng.m
            codec = str(m["video-codec"] or "")
            hwc = str(m["hwdec-current"] or "")
            fmt = next((str(t.get("codec") or "").lower() for t in (m["track-list"] or [])
                        if isinstance(t, dict) and t.get("type") == "video" and t.get("selected")), "")
        except Exception:
            return
        if fmt in P.GPU_TEX_CODECS:
            if not codec:
                self.gpu_warn("texcodec_" + fmt, codec=fmt.upper())
            return
        if codec and hwc in ("", "no") and not P.is_image(str(cur.get("path") or "")):
            short = codec.split()[0][:20]
            seen = self.__dict__.setdefault("_gpu_codecs", set())
            if short not in seen:
                seen.add(short)
                self.__dict__.setdefault("_gpu_warned", set()).discard("hwdec")
                self.gpu_warn("hwdec", codec=short)

    def deno_check(self):
        """YouTube needs a JavaScript runtime for yt-dlp (Deno): none on this PC -> offer to download it (asked once)."""
        if self.__dict__.get("_deno_asked") or sys.platform not in ("win32", "darwin"):
            return
        self._deno_asked = True

        def work():
            try:
                need = not P.yt_js_runtimes()
            except Exception:
                need = False
            if need:
                self.ui_call.emit(self.deno_offer)
        threading.Thread(target=work, daemon=True).start()

    def deno_offer(self):
        if QMessageBox.question(self, "YouTube", self.T("deno_ask")) != QMessageBox.Yes:
            P.diag_log("Deno: the user declined the download")
            return
        self.status(self.T("st_deno_dl"))

        def work():
            import zipfile
            import shutil
            import subprocess
            ok, err = False, ""
            try:
                os.makedirs(P.DENO_DIR, exist_ok=True)
                tmp = os.path.join(P.DENO_DIR, "deno.zip")
                req = urllib.request.Request(P.DENO_URL, headers={"User-Agent": "Mozilla/5.0"})
                with urllib.request.urlopen(req, timeout=120, context=P._ssl_context()) as r, open(tmp, "wb") as fh:
                    shutil.copyfileobj(r, fh)
                exe = "deno.exe" if sys.platform == "win32" else "deno"
                with zipfile.ZipFile(tmp) as z:
                    z.extract(exe, P.DENO_DIR)
                os.remove(tmp)
                if sys.platform != "win32":
                    os.chmod(os.path.join(P.DENO_DIR, exe), 0o755)
                    subprocess.run(["xattr", "-d", "com.apple.quarantine", os.path.join(P.DENO_DIR, exe)], capture_output=True)
                P._YT_CACHE.pop("rt", None)
                ok = bool(P.deno_local())
            except Exception as exc:
                err = str(exc)[:200]
            P.diag_log(f"Deno download: {'ok' if ok else 'failed (' + err + ')'}")
            if ok:
                YT_CACHE.clear()
            self.ui_call.emit(lambda: self.status(self.T("st_deno_ok" if ok else "st_deno_fail")))
        threading.Thread(target=work, daemon=True, name="deno-download").start()


class ListOutMixin:
    """List and output details of the classic interface: removing items asks first; the column headers' menu (all / selected);
    «Also on» in the Output column; the output's colour; the screen menu (screens taken, Split); marker jumps on the output."""

    def delete_selected(self):
        chosen = [x for x in self._view_items()]
        if not chosen:
            return
        names = [self.item_name(x) for x in chosen]
        if len(names) == 1:
            msg = self.t("ask_remove_one", name=names[0])
        else:
            shown = "\n".join("• " + (n if len(n) <= 60 else n[:59] + "…") for n in names[:8]) + ("\n…" if len(names) > 8 else "")
            msg = self.t("ask_remove_many", n=len(names), names=shown)
        if QMessageBox.warning(self, self.T("dlg_remove_items"), msg, QMessageBox.Yes | QMessageBox.No) != QMessageBox.Yes:
            return
        ids = {x["id"] for x in chosen}
        for o in self.outs:                             # (what plays them stops)
            if o.eng.cur is not None and o.eng.cur.get("id") in ids:
                o._stop()
            for n, pit in list(o.eng.pip_items().items()):
                if pit.get("id") in ids:
                    self.pip_stop(o, n)
        self.items = [x for x in self.items if x["id"] not in ids]
        relinked = 0
        for x in self.items:
            if x.get("group") in ids:
                x["group"] = None
            if x.get("next") in ids:
                x["next"] = "next"
                relinked += 1
            if x.get("sim") in ids:
                x["sim"] = "none"
        if self.__dict__.get("ip_item") is not None and self.ip_item.get("id") in ids:
            try:
                self.ip_clear()
            except Exception:
                pass
        self.sel = min(self.sel, len(self.items) - 1)
        self.mark_dirty()
        self.refresh_rows()
        if relinked:
            self.status(self.t("st_relinked", n=relinked))

    # ---- the headers' menu: the flag for all / the selected items
    def header_menu(self, pos):
        h = self.table.horizontalHeader()
        c = h.logicalIndexAt(pos)
        if c <= 0:
            return
        col = TCOLS[c - 1][0]
        if col not in P.BULK_FLAG_COLS and col != "next":
            return
        sel = bool(self._view_items())
        m = QMenu(self)
        if col == "next":
            for k, key in enumerate(("none", "prev", "next", "first", "last")):
                if k:
                    m.addSeparator()
                m.addAction(self.T(f"nx_hd_{key}_all"), lambda kk=key: self.bulk_next(kk, "all"))
                m.addAction(self.T(f"nx_hd_{key}_sel"), lambda kk=key: self.bulk_next(kk, "sel")).setEnabled(sel)
        else:
            m.addAction(self.T("ctx_scope_all"), lambda: self.bulk_flag(col, "all"))
            m.addAction(self.T("ctx_scope_sel"), lambda: self.bulk_flag(col, "sel")).setEnabled(sel)
        m.exec(h.mapToGlobal(pos))

    def _targets(self, scope):
        its = self._view_items() if scope == "sel" else list(self.items)
        return [x for x in its if not x.get("is_group")]

    def bulk_flag(self, col, scope):
        targets = self._targets(scope)
        if not targets:
            return
        key = col + "_on" if col in ("fade_in", "fade_out") else col
        value = not all(bool(x.get(key)) for x in targets)
        for x in targets:
            x[key] = value
            if col in ("fade_in", "fade_out"):
                if value and not x.get(col):
                    x[col] = 1000
            elif value and col == "fl":
                x["next"], x["repeat"], x["ms"] = "none", False, 0
        self.mark_dirty()
        self.refresh_rows()
        self.status(self.t("st_hdr_applied", n=len(targets)))

    def bulk_next(self, key, scope):
        targets = self._targets(scope)
        for x in targets:
            self.set_item_next(x, key)
        if targets:
            self.status(self.t("st_hdr_applied", n=len(targets)))

    # ---- Output column: the output and «Also on»
    def out_cell_menu(self, it, pos):
        chosen = self._view_items()
        if it not in chosen:
            chosen = [it]
        m = QMenu(self)
        if not self.outs:
            m.addAction(self.T("outs_none")).setEnabled(False)
        for o in self.outs:
            a = m.addAction(("✓  " if it.get("output") == o.num else "     ") + o.name.text(), lambda n=o.num: self.set_items_output(chosen, n))
            a.setEnabled(o.src is None)
        if len(self.outs) > 1:
            m.addSeparator()
            am = m.addMenu(self.T("also_on"))
            for o in self.outs:
                if o.src is not None or o.num == it.get("output"):
                    continue
                on = o.num in (it.get("also") or [])
                am.addAction(("✓  " if on else "     ") + o.name.text(), lambda n=o.num, v=not on: self.set_also(chosen, n, v))
        m.exec(pos)

    def set_also(self, its, num, on):
        for x in its:
            cur = [n for n in (x.get("also") or []) if n != num]
            x["also"] = sorted(cur + [num]) if on else cur
        self.mark_dirty()
        self.refresh_rows()
        self.status(self.t("st_also_set", n=len(its), o=num))

    # ---- the output's colour (click on its swatch)
    def out_color_menu(self, o):
        m = QMenu(self)
        for c in P.App.OUT_COLORS:
            pm = QPixmap(16, 16)
            pm.fill(QColor(c))
            m.addAction(QIcon(pm), "  ✓" if c.lower() == o.color.lower() else "   ", lambda cc=c: self.set_out_color(o, cc))
        m.addSeparator()

        def other():
            from PySide6.QtWidgets import QColorDialog
            c = QColorDialog.getColor(QColor(o.color), self)
            if c.isValid():
                self.set_out_color(o, c.name())
        m.addAction(self.T("out_color_other"), other)
        m.exec(o.swatch.mapToGlobal(o.swatch.rect().bottomLeft()))

    def set_out_color(self, o, color):
        o.color = color
        o.swatch.setStyleSheet(f"background:{color};")
        o.setStyleSheet(f"QFrame#panel {{ border:2px solid {color}; }}")
        self.mark_dirty()
        self.refresh_rows()

    # ---- ⇤◆ / ◆⇥: the item's markers
    def out_marker_jump(self, o, d):
        it = o.eng.cur
        if it is None or not it.get("marks"):
            self.status(self.T("mk_none"))
            return
        pos = float(o.eng._pos[0] or 0.0)
        ts = [mk["t"] for mk in it["marks"]]
        if d < 0:
            cand = [t for t in ts if t < pos - 0.6]
            t = cand[-1] if cand else ts[0]
        else:
            cand = [t for t in ts if t > pos + 0.05]
            if not cand:
                return
            t = cand[0]
        o.eng.seek(t)

    # ---- the screen menu: screens taken by another output / Multiview / Composite, and Split Output
    def screen_label(self, i, sc, short=False):
        g, r = sc.geometry(), sc.devicePixelRatio()
        w, h = int(g.width() * r), int(g.height() * r)
        if short:
            return self.t("screen_short", n=i + 1, w=w, h=h)
        return self.t("screen_label", n=i + 1, w=w, h=h, tag=self.T("tag_primary") if sc is QGuiApplication.primaryScreen() else "")

    def out_screen_menu(self, o):
        m = QMenu(self)
        m.addAction(("✓  " if o.screen_idx is None and o.src is None else "     ") + self.T("screen_none"), lambda: o._pick_screen(None))
        scs = QGuiApplication.screens()
        if scs:
            m.addSeparator()
        co_scr = set()
        co = self.__dict__.get("co")
        if co is not None and co.on:
            for s_ in co.screens:
                k_ = screen_index_from_geo(s_.get("geo")) if s_.get("on") else None
                if k_ is not None:
                    co_scr.add(k_)
        for i, sc in enumerate(scs):
            owner = next((x for x in self.outs if x is not o and x.screen_idx == i and x.src is None
                          and x.screen_win is not None), None)
            lab = self.screen_label(i, sc)
            taken = False
            if owner is not None:
                lab += self.t("pick_taken", o=owner.name.text())
                taken = True
            elif i in co_scr:
                lab += self.T("pick_taken_co")
                taken = True
            a = m.addAction(("✓  " if o.screen_idx == i else "     ") + lab, lambda i=i: o._pick_screen(i))
            a.setEnabled(not taken)
        others = [x for x in self.outs if x is not o and x.src is None]
        if others:
            m.addSeparator()
            m.addAction(("✓  " if o.src is None else "     ") + self.T("split_none"), lambda: self.set_split(o, None))
            for x in others:
                loop = x.src is o
                a = m.addAction(("✓  " if o.src is x else "     ") + self.T("split_of").format(n=x.name.text()), lambda x=x: self.set_split(o, x))
                a.setEnabled(not loop)
        m.exec(o.screen.mapToGlobal(o.screen.rect().bottomLeft()))

    def set_split(self, o, src):
        """Split Output: the output shows another output's picture (no inputs of its own), or back to a normal output."""
        if (src is None and o.src is None) or src is o or (src is not None and src is o.src):
            return
        spec = o.spec_out()
        spec["split"] = src.num if src is not None else None
        if src is not None:
            for x in self.items:                        # its inputs go to the first free output
                if not x.get("is_group") and x.get("output") == o.num:
                    free = next((y.num for y in self.outs if y.src is None and y is not o and y is not src), src.num)
                    x["output"] = free
        k = self.outs.index(o)
        o.close_()
        self.outs.remove(o)
        o.setParent(None)
        o.deleteLater()
        card = self.add_output(spec)
        self.outs.remove(card)
        self.outs.insert(k, card)
        self._layout_outs()
        self.mark_dirty()
        self.refresh_rows()
        self.status(self.t("st_split_on", name=card.name.text(), src=src.name.text()) if src is not None
                    else self.t("st_split_off", name=card.name.text()))


class WaveStrip(QWidget):
    """The waveform laid under an item's row (Details view): one lane per channel, a time ruler, the item's markers (drag them;
    right click: add / edit / remove / go to / loop) and the play cursor (click or drag: seek)."""
    X0 = 34

    def __init__(self, win, it):
        super().__init__(win.table.viewport())
        self.win, self.it = win, it
        self.drag = None
        self.pos_ = None
        self.setCursor(Qt.PointingHandCursor)
        self.setMouseTracking(False)

    def _secs(self):
        data = self.win.wave_channels(self.it)
        return float((data or {}).get("secs") or self.it.get("dur") or 0), data

    def _t_at(self, x, secs):
        ww = max(1, self.width() - 40)
        return max(0.0, min(1.0, (x - self.X0) / ww)) * secs

    def _x_of(self, t, secs):
        return self.X0 + max(10, self.width() - 40) * min(1.0, t / secs)

    def paintEvent(self, _e):
        th = P.THEMES[self.win.theme]
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        w, h = self.width(), self.height()
        p.fillRect(self.rect(), QColor(th.get("TREE_BG", th["BG"])))
        secs, data = self._secs()
        f = QFont(P.UI_FONT)
        f.setPointSize(9)
        p.setFont(f)
        if data is None or not data.get("ch"):
            p.setPen(QColor(th["MUTED"]))
            p.drawText(QRectF(40, 0, w - 40, h), Qt.AlignVCenter | Qt.AlignLeft, self.win.T("wf_reading" if data is None else "wf_none"))
            return
        RUL = 14 if h >= 40 else 0
        ch = data["ch"]
        lane = (h - RUL) / ch
        x0, ww = self.X0, max(10, w - 40)
        cols = ["#42a5f5", "#2fbf71", "#ff9f1c", "#ab47bc", "#ef5350", "#1fb5c9", "#e6a700", "#8d99ae"]
        fb = QFont(P.UI_FONT)
        fb.setPointSize(8)
        fb.setBold(True)
        from PySide6.QtGui import QPolygonF
        from PySide6.QtCore import QPointF
        for c in range(ch):
            top = c * lane
            mid = top + lane / 2
            p.fillRect(QRectF(x0, top + 1, ww, lane - 2), QColor(th["PANEL"]))
            p.setPen(QColor(th["MUTED"]))
            p.drawLine(QPointF(x0, mid), QPointF(x0 + ww, mid))
            names = data.get("names") or []
            p.setFont(fb)
            p.setPen(QColor(cols[c % len(cols)]))
            p.drawText(QRectF(0, top, x0 - 6, lane), Qt.AlignVCenter | Qt.AlignRight, names[c] if c < len(names) else str(c + 1))
            pk = data["peaks"][c]
            n = len(pk)
            if n < 2:
                continue
            amp = lane / 2 - 2
            step = max(1, n // int(ww))
            top_pts, bot_pts = [], []
            for k in range(0, n, step):
                v = max(pk[k:k + step])
                x = x0 + ww * k / (n - 1)
                top_pts.append(QPointF(x, mid - v * amp))
                bot_pts.append(QPointF(x, mid + v * amp))
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(cols[c % len(cols)]))
            p.drawPolygon(QPolygonF(top_pts + bot_pts[::-1]))
        p.setBrush(Qt.NoBrush)
        if secs > 0 and RUL:                            # minutes:seconds ruler
            fr = QFont(P.UI_FONT)
            fr.setPointSize(7)
            p.setFont(fr)
            p.setPen(QColor(th["MUTED"]))
            stepv = next((s_ for s_ in (1, 2, 5, 10, 15, 30, 60, 120, 300, 600, 900, 1800, 3600) if ww * s_ / secs >= 60), 3600)
            t = 0.0
            while t <= secs + 0.001:
                x = x0 + ww * t / secs
                p.drawLine(QPointF(x, h - RUL + 1), QPointF(x, h - RUL + 4))
                p.drawText(QPointF(x + 2, h - 2), fmt_t(t))
                t += stepv
        it = self.it
        if secs > 0:
            lt = P.mkloop_times(it)
            org = QColor(th.get("ORANGE", "#ff9f1c"))
            if lt:
                c_ = QColor(org)
                c_.setAlpha(70)
                p.fillRect(QRectF(self._x_of(lt[0], secs), 0, self._x_of(lt[1], secs) - self._x_of(lt[0], secs), h - RUL), c_)
            p.setFont(fb)
            for k, mk in enumerate(it.get("marks") or []):
                x = self._x_of(mk["t"], secs)
                p.setPen(QPen(org, 2))
                p.drawLine(QPointF(x, 0), QPointF(x, h - RUL))
                lab = (f"{k + 1}" + (f"  {mk['text']}" if mk["text"] else ""))[:60]
                fm = QFontMetricsF(fb)
                r = QRectF(x + 2, 1, fm.horizontalAdvance(lab) + 4, fm.height())
                p.fillRect(r, org)
                p.setPen(QColor("white"))
                p.drawText(r, Qt.AlignCenter, lab)
        if self.pos_ is not None and secs > 0:
            p.setPen(QPen(QColor("#ffffff" if self.win.theme == "dark" else "#000000"), 2))
            x = self._x_of(self.pos_, secs)
            p.drawLine(QPointF(x, 0), QPointF(x, h - RUL))

    def mousePressEvent(self, e):
        self.win.wave_select(self.it)
        secs, _d = self._secs()
        x = e.position().x()
        if e.button() == Qt.RightButton:
            self.win.wave_menu(self.it, x, secs, e.globalPosition().toPoint(), self.width())
            return
        if secs <= 0:
            return
        for mk in self.it.get("marks") or []:
            if abs(self._x_of(mk["t"], secs) - x) <= 5:
                self.drag = {"id": mk["id"], "x": x, "moved": False, "secs": secs}
                return
        self.drag = None
        self.win.wave_seek(self.it, self._t_at(x, secs), True)

    def mouseMoveEvent(self, e):
        secs, _d = self._secs()
        x = e.position().x()
        if secs <= 0:
            return
        if self.drag is not None:
            mk = next((m for m in self.it.get("marks") or [] if m["id"] == self.drag["id"]), None)
            if mk is None:
                return
            if abs(x - self.drag["x"]) > 3:
                self.drag["moved"] = True
            if self.drag["moved"]:
                mk["t"] = round(self._t_at(x, secs), 3)
                self.update()
            return
        self.win.wave_seek(self.it, self._t_at(x, secs), False)

    def mouseReleaseEvent(self, e):
        d, self.drag = self.drag, None
        if d is None:
            return
        it = self.it
        mk = next((m for m in it.get("marks") or [] if m["id"] == d["id"]), None)
        if mk is None:
            return
        if d["moved"]:
            lp = it.get("mkloop")
            it["marks"] = P.marks_clean(it["marks"])
            it["mkloop"] = P.mkloop_clean(lp, it["marks"])
            self.win.mark_dirty()
            self.update()
        else:
            self.win.wave_seek(it, mk["t"], True)

    def wheelEvent(self, e):
        self.win.table.verticalScrollBar().event(e)


class WaveMixin:
    WFC_N = 1600

    def wave_eligible(self, it):
        if not it or it.get("is_group") or is_live_item(it) or it.get("is_countdown") or it.get("is_slideshow") or it.get("spotify"):
            return False
        if it.get("stems") is not None or it.get("is_youtube"):
            return True
        ext = os.path.splitext(str(it.get("path") or ""))[1].lower()
        return ext in P.VIDEO_EXT or ext in P.AUDIO_EXT

    def wave_toggle(self, it):
        if it.get("stems") is not None:                 # (Stems: the arrow opens their editor)
            StemsDialog.open_for(self, it)
            return
        st = self.__dict__.setdefault("_wf_open", set())
        if it["id"] in st:
            st.discard(it["id"])
        else:
            st.add(it["id"])
            self.wave_channels(it)
        self.refresh_rows()

    def wave_channels(self, item):
        """Per-channel peaks {"ch", "names", "peaks", "secs"} ({"ch": 0}: no sound; None: being read in the background)."""
        if item is None or not self.wave_eligible(item):
            return None
        cache = self.__dict__.setdefault("_wfc_cache", {})
        vid = None
        if item.get("is_youtube"):
            m = re.search(r"(?:v=|youtu\.be/|shorts/|live/)([\w-]{11})", str(item.get("path") or ""))
            vid = m.group(1) if m else None
            key = ("yt", vid) if vid else ("p", item.get("path"))
            local = None
        else:
            local = str(item.get("path") or "")
            try:
                key = (local, os.path.getmtime(local))
            except OSError:
                return {"ch": 0}
        if key in cache:
            return cache[key]
        cache[key] = None
        ff = find_ffmpeg()
        np_ = getattr(P, "np", None)
        if not ff or np_ is None:
            cache[key] = {"ch": 0}
            return cache[key]
        ydir = os.path.join(P.app_data_dir(), "player_cache", "yt")
        jpath = os.path.join(ydir, vid + ".wavech.json") if vid else None
        if jpath and os.path.isfile(jpath):
            try:
                with open(jpath, encoding="utf-8") as fh:
                    cache[key] = json.load(fh)
                return cache[key]
            except Exception:
                pass
        dur = float(item.get("dur") or 0)

        def analyse(path):
            import subprocess
            fp = P.ffprobe_path(ff)
            ch, layout = 2, ""
            if fp:
                try:
                    r = subprocess.run([fp, "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=channels,channel_layout",
                                        "-of", "json", path], capture_output=True, stdin=subprocess.DEVNULL, text=True, timeout=30,
                                       creationflags=P._NOWIN)
                    st = (json.loads(r.stdout or "{}").get("streams") or [{}])[0]
                    ch, layout = int(st.get("channels") or 0), str(st.get("channel_layout") or "")
                except Exception:
                    pass
            if ch <= 0:
                return {"ch": 0}
            ch = min(ch, 16)
            rate = 1000 if dur <= 1200 else 200
            r = subprocess.run([ff, "-hide_banner", "-loglevel", "error", "-nostdin", "-i", path, "-map", "0:a:0", "-vn", "-ac", str(ch),
                                "-ar", str(rate), "-f", "s16le", "pipe:1"], capture_output=True, stdin=subprocess.DEVNULL, timeout=600,
                               creationflags=P._NOWIN)
            a = np_.frombuffer(r.stdout[: len(r.stdout) // (2 * ch) * 2 * ch], dtype=np_.int16)
            if len(a) < 200 * ch:
                return {"ch": 0}
            a = np_.abs(a.reshape(-1, ch).astype(np_.float32))
            n = min(self.WFC_N, len(a))
            edges = np_.linspace(0, len(a), n + 1).astype(np_.int64)
            pk = np_.maximum.reduceat(a, edges[:-1], axis=0)
            top = float(np_.percentile(pk, 99.5)) or 1.0
            pk = np_.clip(pk / top, 0.0, 1.0) ** 0.7
            names = {"mono": ["M"], "stereo": ["L", "R"], "2.1": ["L", "R", "LFE"], "quad": ["FL", "FR", "BL", "BR"],
                     "5.0": ["FL", "FR", "FC", "BL", "BR"], "5.1": ["FL", "FR", "FC", "LFE", "BL", "BR"],
                     "5.1(side)": ["FL", "FR", "FC", "LFE", "SL", "SR"],
                     "7.1": ["FL", "FR", "FC", "LFE", "BL", "BR", "SL", "SR"]}.get(layout) or (
                {1: ["M"], 2: ["L", "R"]}.get(ch) or [str(k + 1) for k in range(ch)])
            if len(names) != ch:
                names = [str(k + 1) for k in range(ch)]
            return {"ch": ch, "names": names, "peaks": [[round(float(v), 3) for v in pk[:, c]] for c in range(ch)],
                    "secs": len(a) / float(rate)}

        def work():
            got = None
            try:
                if local:
                    cache[key] = analyse(local)
                    return
                os.makedirs(ydir, exist_ok=True)
                _e, ck, ex = yt_args()
                r = yt_run(["-f", "worstaudio/bestaudio/worst", "--no-playlist", "--no-part", "--no-mtime", "--quiet", "--no-warnings",
                            "-o", os.path.join(ydir, f"wavech_{vid}.%(ext)s"), "--print", "after_move:filepath"] + ck + ex + [item["path"]])
                lines = [x.strip() for x in (r.stdout or "").splitlines() if x.strip()]
                got = next((x for x in reversed(lines) if os.path.isabs(x) and os.path.isfile(x)), None)
                if not got:
                    cache[key] = {"ch": 0}
                    return
                res = analyse(got)
                cache[key] = res
                if res.get("ch") and jpath:
                    try:
                        with open(jpath, "w", encoding="utf-8") as fh:
                            json.dump(res, fh)
                    except OSError:
                        pass
            except Exception as exc:
                P.diag_log(f"qt channel waveform {str(item.get('path'))[-40:]}: {exc}")
                cache[key] = {"ch": 0}
            finally:
                if got:
                    try:
                        os.remove(got)
                    except OSError:
                        pass
                self.ui_call.emit(self.wave_layout)
        threading.Thread(target=work, daemon=True, name="waveform-ch").start()
        return None

    def wave_height(self, it):
        data = self.wave_channels(it)
        ch = (data or {}).get("ch") or 2
        return max(64, min(16, ch) * 30) + 14

    def wave_layout(self):
        """The open items' strips laid over the lower part of their (taller) rows, after a refresh / scroll / resize."""
        strips = self.__dict__.setdefault("_wf_strips", {})
        opened = self.__dict__.setdefault("_wf_open", set())
        details = self.stack.currentIndex() == 0
        rows = {it["id"]: r for r, it in enumerate(self.items)}
        for iid in list(strips):
            if iid not in opened or iid not in rows or not details:
                strips.pop(iid).deleteLater()
        if not details:
            return
        vp = self.table.viewport()
        base = self.table.verticalHeader().defaultSectionSize()
        for iid in list(opened):
            r = rows.get(iid)
            if r is None or not self.wave_eligible(self.items[r]):
                opened.discard(iid)
                continue
            it = self.items[r]
            H = self.wave_height(it)
            if self.table.rowHeight(r) != base + H:
                self.table.setRowHeight(r, base + H)
            st = strips.get(iid)
            if st is None or st.it is not it:
                if st is not None:
                    st.deleteLater()
                st = strips[iid] = WaveStrip(self, it)
            y = self.table.rowViewportPosition(r) + base
            hidden = self.table.isRowHidden(r) or y + H < 0 or y > vp.height()
            st.setVisible(not hidden)
            if not hidden:
                st.setGeometry(2, y, max(50, vp.width() - 4), H)
                st.update()

    def wave_refresh(self):
        for st in (self.__dict__.get("_wf_strips") or {}).values():
            st.update()

    def wave_tick(self):
        """The play cursor of each open strip (an output playing the item, else the item's preview), and the loops between markers."""
        for o in self.outs:
            self.mk_loop_tick(o)
        for st in (self.__dict__.get("_wf_strips") or {}).values():
            it = st.it
            pos = next((o.eng._pos[0] for o in self.outs if o.eng.cur is it and o.src is None), None)
            if pos is None and self.__dict__.get("ip_item") is it:
                pos = self.ip_eng._pos[0]
            if pos != st.pos_:
                st.pos_ = pos
                st.update()

    def mk_loop_tick(self, o):
        it = o.eng.cur if o.src is None else None
        want = P.mkloop_times(it) if it is not None and not is_live_item(it) else None
        key = (id(it) if it is not None else None, want)
        if getattr(o, "_mkl_key", None) == key:
            return
        o._mkl_key = key
        try:
            if want is None:
                if getattr(o, "_mkl_on", False):
                    o.eng.m.ab_loop_a, o.eng.m.ab_loop_b = "no", "no"
                    o._mkl_on = False
                return
            a, b = want
            o.eng.m.ab_loop_a, o.eng.m.ab_loop_b = f"{a:.3f}", f"{b:.3f}"
            o._mkl_on = True
            if float(o.eng._pos[0] or 0) > b + 0.2:
                o.eng.seek(a)
            P.diag_log(f"{o.name.text()}: loop between markers {P.fmt_ms(a)} -> {P.fmt_ms(b)}")
        except Exception as exc:
            P.diag_log(f"loop between markers failed ({exc})")

    def wave_select(self, it):
        r = next((k for k, x in enumerate(self.items) if x is it), None)
        if r is not None and r != self.sel:
            self.table.selectRow(r)
            self._select(r)

    def wave_seek(self, it, t, final):
        outs = [o for o in self.outs if o.eng.cur is it and o.src is None]
        if outs:
            for o in outs:
                o.eng.seek(t)
        elif self.__dict__.get("ip_item") is it:
            self.ip_eng.seek(t)
        st = (self.__dict__.get("_wf_strips") or {}).get(it["id"])
        if st is not None:
            st.pos_ = t
            st.update()

    def wave_menu(self, it, x, secs, gpos, width):
        """Right click on the waveform: add a marker there / go to · edit · remove the one under the mouse / the markers / loop."""
        if it.get("stems") is not None or secs <= 0:
            return
        ww = max(10, width - 40)
        t = max(0.0, min(secs, (x - WaveStrip.X0) / ww * secs))
        marks = list(it.get("marks") or [])
        near = None
        for k, mk in enumerate(marks):
            if abs(WaveStrip.X0 + ww * mk["t"] / secs - x) <= 6:
                near = (k, mk)
        m = QMenu(self)

        def ask(initial=""):
            v, ok = QInputDialog.getText(self, self.T("mk_title"), self.T("mk_prompt"), text=initial)
            return v if ok else None

        def changed():
            self.mark_dirty()
            self.refresh_rows()

        def add():
            txt = ask()
            if txt is None:
                return
            nid = max([x_["id"] for x_ in marks] + [0]) + 1
            it["marks"] = P.marks_clean(marks + [{"id": nid, "t": t, "text": txt}])
            changed()

        def edit(k):
            txt = ask(marks[k]["text"])
            if txt is None:
                return
            new = [dict(x_) for x_ in marks]
            new[k]["text"] = txt[:200]
            it["marks"] = new
            changed()

        def delete(k):
            new = [x_ for j, x_ in enumerate(marks) if j != k]
            it["marks"], it["mkloop"] = new, P.mkloop_clean(it.get("mkloop"), new)
            changed()

        def clear():
            it["marks"], it["mkloop"] = [], None
            changed()
        if near is not None:
            k, mk = near
            m.addAction(self.t("mk_go", n=k + 1), lambda: self.wave_seek(it, mk["t"], True))
            m.addAction(self.t("mk_edit", n=k + 1), lambda: edit(k))
            m.addAction(self.t("mk_del", n=k + 1), lambda: delete(k))
            m.addSeparator()
        m.addAction(self.t("mk_add", t=P.fmt_ms(t)), add)
        if marks:
            m.addSeparator()
            for k, mk in enumerate(marks):
                m.addAction(f"◆ {k + 1}   {P.fmt_ms(mk['t'])}   {mk['text'][:40]}", lambda tt=mk["t"]: self.wave_seek(it, tt, True))
            m.addSeparator()
            lm = m.addMenu(self.T("col_mkloop"))
            self.fill_mkloop_menu(lm, it)
            m.addAction(self.T("mk_clear"), clear)
        m.exec(gpos)


class ApiFfMixin:
    """The Companion indicator as the classic one (green with clients, red when the API could not start, yellow for a wrong key,
    a flash on each command; hover = details, click = how to connect) and ffmpeg downloaded when a live input needs it."""

    def api_clients(self, within=4.0):
        api = getattr(self, "api", None)
        if api is None:
            return []
        now = time.time()
        res = []
        for k, v in list(api.httpd.seen.items()):
            t, ok = (v if isinstance(v, tuple) else (v, True))
            ip, who = (k if isinstance(k, tuple) else (k, ""))
            if now - t <= within:
                res.append((ip, who, ok))
        return res

    def api_indicator(self):
        lbl = self.api_lbl
        th = P.THEMES[self.theme]
        api = getattr(self, "api", None)
        c = load_cfg() if not hasattr(self, "_api_cfg_t") or time.time() - self._api_cfg_t > 5 else self._api_cfg
        self._api_cfg, self._api_cfg_t = c, time.time()

        def put(text, fg, bg, tip):
            lbl.setText(text)
            lbl.setStyleSheet(f"color:{fg}; background:{bg}; font-weight:bold; padding:2px 8px;")
            lbl.setToolTip(tip)
        if c.get("api_on") is False:
            put("○ Companion", th["MUTED"], th["PANEL"], self.T("api_tip_disabled"))
            return
        if api is None:
            put("⚠ Companion", "white", th["RED"], self.t("api_tip_fail", port=c.get("api_port") or P.API_PORT))
            return
        cl = self.api_clients()
        good = [x for x in cl if x[2]]
        bad = [x for x in cl if not x[2]]
        lc = getattr(api.httpd, "last_cmd", None)
        flash = lc is not None and time.time() - lc[0] < 0.6
        if good:
            name = "Companion" if any("companion" in str(w).lower() for _i, w, _o in good) else "API"
            lines = [self.t("api_tip_on", port=api.port)] + [f"• {ip}  ({w})" for ip, w, _o in good]
            if lc is not None:
                lines.append(self.t("api_tip_last", cmd=lc[1], ago=int(time.time() - lc[0])))
            put(f"● {name}" + (f" ×{len(good)}" if len(good) > 1 else ""), "white", th["ACCENT"] if flash else th["GREEN"], "\n".join(lines))
        elif bad:
            put("⚠ Companion", "black", "#f5c518", self.t("api_tip_key", who=", ".join(ip for ip, _w, _o in bad)))
        else:
            put("○ Companion", th["MUTED"], th["PANEL"], self.t("api_tip_wait", port=api.port))

    def api_info(self):
        api = getattr(self, "api", None)
        ips = []
        try:
            for _f, _t, _p, _c, addr in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
                if addr[0] not in ips and not addr[0].startswith("127."):
                    ips.append(addr[0])
        except OSError:
            pass
        port = api.port if api is not None else (load_cfg().get("api_port") or P.API_PORT)
        cl = self.api_clients(10.0)
        txt = self.t("api_info", port=port, ips=", ".join(ips) or "127.0.0.1",
                     lan=self.T("api_lan_yes") if (api is not None and api.lan) else self.T("api_lan_no"),
                     akey=self.T("api_key_yes") if (api is not None and api.key) else self.T("api_key_no"),
                     clients="\n".join(f"• {ip} ({w}){'' if ok else ' — ' + self.T('api_bad_key')}" for ip, w, ok in cl) or self.T("api_none"))
        if api is None:
            txt = self.t("api_tip_fail", port=port) + "\n\n" + txt
        QMessageBox.information(self, "Companion", txt)

    def ffmpeg_missing(self, it):
        if self.__dict__.get("_ff_dl"):
            return
        self._ff_dl = "busy"
        P.diag_log(f"qt ffmpeg missing: needed by '{(it.get('name') or it.get('path') or '')[:50]}', downloading it")
        self.status(self.t("st_ffmpeg_dl", msg=""))

        def work():
            try:
                err = P._install_ffmpeg(lambda m: self.ui_call.emit(lambda m=m: self.status(self.t("st_ffmpeg_dl", msg=m))))
            except Exception as exc:
                err = str(exc)[:200]
            ok = bool(find_ffmpeg())

            def done():
                self._ff_dl = None if ok else "failed"
                if ok:
                    self.status(self.T("st_ffmpeg_ok"))
                    if any(x is it for x in self.items):
                        self.feeds.start(it)
                else:
                    self.status(self.t("st_ffmpeg_fail", err=(err or "")[:160]))
            self.ui_call.emit(done)
        threading.Thread(target=work, daemon=True, name="ffmpeg-download").start()


class SpotifyImportDialog(QDialog):
    """A Spotify track / album / playlist link (or the account's playlists / liked songs): the song names come from Spotify,
    each song is found on YouTube and imported (audio only, or the video) - the classic window."""

    def __init__(self, win, initial=""):
        super().__init__(win)
        self.win = win
        T = win.T
        self.setWindowTitle(T("dlg_spotify"))
        self.resize(560, 480)
        lay = QVBoxLayout(self)
        lay.addWidget(QLabel(T("ask_spotify_url")))
        self.e = QLineEdit(initial)
        lay.addWidget(self.e)
        acc = win.account_line("spotify")
        ar = QHBoxLayout()
        al = QLabel(win.t("lg_using", name=acc) if acc else T("lg_none_hint"))
        al.setProperty("kind", "hint")
        ar.addWidget(al)
        ar.addStretch(1)
        if acc:
            ar.addWidget(win.kbtn("lg_liked", lambda: self.e.setText("spotify:collection:tracks"), ""))
            ar.addWidget(win.kbtn("lg_my_playlists", self.pick_playlist, ""))
        lay.addLayout(ar)
        self.info = QLabel(T("sp_hint"))
        self.info.setProperty("kind", "hint")
        self.info.setWordWrap(True)
        lay.addWidget(self.info)
        self.lb = QListWidget()
        self.lb.setSelectionMode(QAbstractItemView.ExtendedSelection)
        lay.addWidget(self.lb, 1)
        self.video = QCheckBox(T("sp_video"))
        lay.addWidget(self.video)
        row = QHBoxLayout()
        row.addStretch(1)
        row.addWidget(win.kbtn("yt_btn_cancel", self.reject, ""))
        self.imp = win.kbtn("sp_import", self.do_import, "accent")
        self.imp.setEnabled(False)
        row.addWidget(self.imp)
        lay.addLayout(row)
        self.res, self.tok, self._closed = None, 0, False
        self._tm = QTimer(self)
        self._tm.setSingleShot(True)
        self._tm.timeout.connect(self.look)
        self.e.textChanged.connect(lambda _t: self._tm.start(250))
        self.e.returnPressed.connect(self.do_import)
        self.lb.itemDoubleClicked.connect(lambda _w: self.do_import())
        if initial:
            self.look()

    def _bg(self, fn, then):
        def work():
            try:
                r, err = fn(), None
            except Exception as exc:
                r, err = None, exc
            self.win.ui_call.emit(lambda: then(r, err) if not self._closed else None)
        threading.Thread(target=work, daemon=True).start()

    def pick_playlist(self):
        tok = P.spotify_token()
        if not tok:
            QMessageBox.warning(self, self.win.T("dlg_spotify"), self.win.T("lg_expired"))
            return
        self.info.setText(self.win.T("sp_reading"))

        def choose(items, err):
            if err or not items:
                self.info.setText(self.win.t("sp_err", err=str(err or "-")[:160]))
                return
            self.info.setText(self.win.T("sp_hint"))
            labels = [f"{nm}  ({n})" for _id, nm, n in items]
            lab, ok = QInputDialog.getItem(self, self.win.T("lg_my_playlists"), self.win.T("lg_my_playlists"), labels, 0, False)
            if ok:
                self.e.setText("https://open.spotify.com/playlist/" + items[labels.index(lab)][0])
        self._bg(lambda: P.sp_my_playlists(tok), choose)

    def look(self):
        link = self.e.text().strip()
        T = self.win.T
        if not P.spotify_parse_link(link):
            self.lb.clear()
            self.info.setText(T("sp_hint") if not link else T("sp_not_link"))
            self.imp.setEnabled(False)
            return
        self.tok += 1
        tok = self.tok
        self.info.setText(T("sp_reading"))

        def show(res, err):
            if tok != self.tok:
                return
            self.lb.clear()
            self.res = res
            if err:
                self.info.setText(self.win.t("sp_err", err=str(err)[:160]))
                self.imp.setEnabled(False)
                return
            for k, t in enumerate(res["tracks"], 1):
                self.lb.addItem(f"{k:>3}. {t['artist']} – {t['title']}" + (f"   ({P.fmt_ms(t['dur'])[:-4]})" if t.get("dur") else ""))
            self.lb.selectAll()
            self.info.setText(self.win.t("sp_found", title=res["title"][:70], n=len(res["tracks"])) +
                              (T("lg_via") if res.get("via") == "account" else ""))
            self.imp.setEnabled(True)
        self._bg(lambda: P.fetch_spotify(link), show)

    def do_import(self):
        if not self.res:
            return
        rows = sorted(self.lb.row(w) for w in self.lb.selectedItems()) or range(len(self.res["tracks"]))
        tracks = [self.res["tracks"][k] for k in rows if k < len(self.res["tracks"])]
        if not tracks:
            return
        self.win.spotify_import(tracks, self.res["title"], self.e.text().strip(), audio_only=not self.video.isChecked())
        self.accept()

    def done(self, r):
        self._closed = True
        super().done(r)


class YtCookiesDialog(QDialog):
    """Where the YouTube cookies come from: none / a browser / a cookies.txt file, or sign in now (the classic window)."""

    def __init__(self, win, prefer_file=False):
        super().__init__(win)
        self.win = win
        T = win.T
        self.setWindowTitle(T("yt_cookies_title"))
        self.resize(560, 400)
        lay = QVBoxLayout(self)
        h = QLabel(T("yt_cookies_help"))
        h.setProperty("kind", "hint")
        h.setWordWrap(True)
        lay.addWidget(h)
        cur = dict(P.YT_COOKIES)
        if prefer_file and cur["mode"] == "browser" and cur["browser"] != "firefox":
            cur["mode"] = "file"
        self.r_none = QRadioButton(T("yt_cookies_none"))
        lay.addWidget(self.r_none)
        r1 = QHBoxLayout()
        self.r_br = QRadioButton(T("yt_cookies_browser"))
        r1.addWidget(self.r_br)
        self.br = QComboBox()
        self.br.addItems(list(P.YT_BROWSERS))
        self.br.setCurrentText(cur["browser"])
        r1.addWidget(self.br)
        r1.addStretch(1)
        lay.addLayout(r1)
        r2 = QHBoxLayout()
        self.r_file = QRadioButton(T("yt_cookies_file"))
        r2.addWidget(self.r_file)
        self.path = QLineEdit(cur["file"])
        r2.addWidget(self.path, 1)
        r2.addWidget(win.ibtn(None, "small", self.browse, "…"))
        lay.addLayout(r2)
        {"none": self.r_none, "browser": self.r_br, "file": self.r_file}.get(cur["mode"], self.r_none).setChecked(True)
        n = QLabel(T("yt_cookies_note"))
        n.setProperty("kind", "hint")
        n.setWordWrap(True)
        lay.addWidget(n)
        lb = win.kbtn("yt_login_btn", self.login, "accent")
        lay.addWidget(lb, 0, Qt.AlignLeft)
        lay.addStretch(1)
        row = QHBoxLayout()
        row.addStretch(1)
        row.addWidget(win.kbtn("yt_cookies_save", self.save, "accent"))
        row.addWidget(win.kbtn("btn_close", self.reject, ""))
        lay.addLayout(row)
        self.saved = False

    def browse(self):
        p, _ = QFileDialog.getOpenFileName(self, self.win.T("yt_cookies_file"), "", "cookies.txt (*.txt);;* (*.*)")
        if p:
            self.path.setText(p)
            self.r_file.setChecked(True)

    def login(self):
        res = self.win.login_window(self)
        if res:
            self.path.setText(res[0])
            self.r_file.setChecked(True)
            self.save()
            QMessageBox.information(self, self.win.T("yt_login_title"), self.win.t("yt_login_ok", n=res[1]))

    def save(self):
        mode = "browser" if self.r_br.isChecked() else ("file" if self.r_file.isChecked() else "none")
        P.YT_COOKIES.update(P.yt_cookie_settings({"mode": mode, "browser": self.br.currentText(), "file": self.path.text().strip()}))
        save_cfg({"yt_cookies": dict(P.YT_COOKIES)})
        YT_CACHE.clear()
        self.saved = True
        self.accept()


class SpotifyDropMixin:
    def yt_queue_suggested(self, it):
        """«Next: YouTube suggestion»: while the video plays, the video YouTube suggests after it is added right after it (same
        quality options, also «Next: YouTube suggestion» - the chain goes on like YouTube's autoplay)."""
        if (it.get("_yt_next_id") and self.item_by_id(it["_yt_next_id"]) is not None) or it.get("_yt_sugg_busy"):
            return
        it["_yt_sugg_busy"] = True
        url = it["path"]
        seen = {P.yt_video_id(x.get("path") or "") for x in self.items if x.get("is_youtube")}

        def work():
            try:
                ids = P.yt_suggested_ids(url)
            except Exception:
                ids = []
            pick = next((v for v in ids if v not in seen), None) or (ids[0] if ids else None)

            def put():
                it["_yt_sugg_busy"] = False
                k = next((j for j, x in enumerate(self.items) if x is it), None)
                if k is None:
                    return
                if not pick:
                    self.status(self.T("st_yt_sugg_none"))
                    return
                nurl = f"https://www.youtube.com/watch?v={pick}"
                it2 = self._new_item(nurl, name="YouTube · " + pick, is_youtube=True)
                for key_ in ("ytdl_format", "yt_hw", "yt_audio", "output"):
                    if key_ in it:
                        it2[key_] = it[key_]
                it2["next"] = "ytnext"
                self.items.insert(k + 1, it2)
                it["_yt_next_id"] = it2["id"]
                self.mark_dirty()
                self.refresh_rows()
                self.status(self.t("st_yt_sugg", name=self.item_name(it)[:40]))
                self._yt_formats_fetch([it2])

                def title():
                    t = P.clean_text(P.yt_oembed_title(nurl) or "")
                    if t:
                        self.ui_call.emit(lambda: (it2.__setitem__("name", t), self.refresh_rows()))
                threading.Thread(target=title, daemon=True).start()
            self.ui_call.emit(put)
        threading.Thread(target=work, daemon=True).start()

    def yt_cookie_summary(self):
        c = P.YT_COOKIES
        if c["mode"] == "browser":
            return self.t("yt_cookies_st_browser", b=c["browser"])
        if c["mode"] == "file":
            return self.t("yt_cookies_st_file", f=os.path.basename(c["file"]))
        return self.T("yt_cookies_st_none")

    def add_spotify_import(self, initial=""):
        SpotifyImportDialog(self, initial).exec()

    def yt_search(self, query, n=5):
        _e, ck, ex = yt_args()
        r = yt_run(["--flat-playlist", "--no-warnings", "--print", "%(id)s\t%(duration)s\t%(channel)s\t%(title)s"] + ck + ex
                   + [f"ytsearch{n}:{query}"])
        out = []
        for ln in (r.stdout or "").splitlines():
            parts = ln.split("\t")
            if len(parts) >= 4 and parts[0]:
                try:
                    d = float(parts[1])
                except ValueError:
                    d = 0.0
                out.append({"id": parts[0], "duration": d, "channel": parts[2], "title": parts[3]})
        return out

    def spotify_import(self, tracks, title, link, audio_only=True):
        n = len(tracks)
        self.status(self.t("st_sp_searching", k=0, n=n))
        opts = {"fmt": P.yt_audio_format(0), "hw": False, "audio_only": True} if audio_only else {"fmt": None, "hw": False, "audio_only": False}
        added, missed = [], []

        def add_one(track, entry, k):
            if entry is not None:
                url = f"https://www.youtube.com/watch?v={entry['id']}"
                name = f"{track['artist']} – {track['title']}" if track.get("artist") else track["title"]
                it = self._yt_item(url, name, opts, float(entry.get("duration") or track.get("dur") or 0))
                if it is not None:
                    it["spotify"] = {"link": link, "title": track["title"], "artist": track.get("artist", "")}
                    added.append(it)
            self.status(self.t("st_sp_searching", k=k, n=n))

        def work():
            for k, track in enumerate(tracks, 1):
                q = f"{track.get('artist', '')} - {track['title']}".strip(" -")
                try:
                    best = P.spotify_pick(self.yt_search(q), track)
                except Exception as exc:
                    P.diag_log(f"qt spotify: search failed for '{q}' ({exc})")
                    best = None
                if best is None:
                    missed.append(q)
                self.ui_call.emit(lambda t=track, b=best, kk=k: add_one(t, b, kk))

            def done():
                self.refresh_rows()
                if added:
                    self._yt_formats_fetch(added)
                if missed:
                    self.status(self.t("st_sp_done_missing", n=len(added), m=len(missed)))
                else:
                    self.status(self.t("st_sp_done", n=len(added), title=title[:40]))
            self.ui_call.emit(done)
        threading.Thread(target=work, daemon=True).start()

    def handle_drop_text(self, text):
        """Text dropped on the list (a link): Spotify -> its import window, a live stream -> a stream input, any other link -> the
        YouTube window (playlist aware); nothing usable: said in the status bar (as the classic interface)."""
        m = re.search(r"https?://\S+", text or "")
        if m and P.spotify_parse_link(m.group(0)):
            self.add_spotify_import(m.group(0))
            return
        ms = re.search(r"(?i)\b(?:https?|rtsps?|rtmps?|srt|udp|rtp|rist)://\S+", text or "")
        if ms and P.is_stream_url(ms.group(0)):
            self.add_stream(initial=ms.group(0))
            return
        if m:
            self.add_youtube(initial=m.group(0))
            return
        self.status(self.T("st_drop_none"))

    def teleprompter_from_doc(self, doc, open_win=True):
        text, err = P.tp_read_document(doc)
        if err or not text.strip():
            QMessageBox.critical(self, self.T("tp_import"), self.T("tp_import_pdf") if err == "pypdf" else
                                 self.t("tp_import_fail", err=err or self.T("tp_import_empty")))
            return None
        it = self.add_teleprompter(open_win=open_win)
        it["cd"]["tp"]["text"] = text
        it["name"] = os.path.splitext(os.path.basename(doc))[0][:60] or it["name"]
        self.mark_dirty()
        self.refresh_rows()
        return it


MV_MIME = "application/x-mmp-mv"


class MvSrcList(QListWidget):
    """Outputs / inputs of the Multiview editor: dragged onto the screen (double click: a free place)."""

    def __init__(self, kind, ed):
        super().__init__()
        self.kind, self.ed = kind, ed
        self.setSelectionMode(QAbstractItemView.ExtendedSelection)
        self.setDragEnabled(True)
        self.setToolTip(ed.win.T("tip_mv_lists"))
        self.itemDoubleClicked.connect(lambda _w: ed.add_selected(self.kind))

    def mimeData(self, items):
        md = QMimeData()
        md.setData(MV_MIME, json.dumps([self.kind, [w.data(Qt.UserRole) for w in items]]).encode("utf-8"))
        return md

    def mimeTypes(self):
        return [MV_MIME]


class MvCanvas(QWidget):
    """The Multiview screen in small: the tiles (drag = move, orange corner = resize, drag on empty = select; Delete / right
    click = remove), inputs / outputs dropped from the lists."""
    GRIP = 10

    def __init__(self, ed):
        super().__init__()
        self.ed, self.win = ed, ed.win
        self.setAcceptDrops(True)
        self.setFocusPolicy(Qt.StrongFocus)
        self.setMinimumSize(420, 260)
        self.drag = None
        self.band = None

    def area(self):
        geo = self.win.mvs["geo"]
        ar = (geo[2] / geo[3]) if geo else 16 / 9
        W, H = self.width() - 8, self.height() - 8
        w, h = (W, W / ar) if W / ar <= H else (H * ar, H)
        return QRectF(4 + (W - w) / 2, 4 + (H - h) / 2, w, h)

    def trect(self, t):
        a = self.area()
        return QRectF(a.x() + t["x"] * a.width(), a.y() + t["y"] * a.height(), t["w"] * a.width(), t["h"] * a.height())

    def tile_at(self, p):
        for t in reversed(self.win.mvs["tiles"]):
            if self.trect(t).contains(p):
                return t
        return None

    def paintEvent(self, _e):
        th = P.THEMES[self.win.theme]
        p = QPainter(self)
        p.fillRect(self.rect(), QColor("#050505"))
        a = self.area()
        p.fillRect(a, QColor("#101318"))
        p.setPen(QPen(QColor(th["MUTED"]), 1))
        p.drawRect(a)
        f = QFont(P.UI_FONT)
        f.setPointSize(8)
        f.setBold(True)
        p.setFont(f)
        sels = self.win.mvs["sels"]
        for t in self.win.mvs["tiles"]:
            r = self.trect(t)
            col = QColor(self.win.mv_tile_color(t))
            bg = QColor(col)
            bg.setAlpha(70)
            p.fillRect(r, bg)
            p.setPen(QPen(QColor(th["ACCENT"]) if t["uid"] in sels else col, 2 if t["uid"] in sels else 1))
            p.drawRect(r)
            p.setPen(QColor("white"))
            p.drawText(r.adjusted(4, 2, -4, -2), Qt.AlignTop | Qt.AlignLeft | Qt.TextWordWrap,
                       self.win.mv_tile_name(t) + (f"   ⟳{t.get('rot')}°" if t.get("rot") else ""))
            g = QRectF(r.right() - self.GRIP, r.bottom() - self.GRIP, self.GRIP, self.GRIP)
            p.fillRect(g, QColor("#ff9f1c"))
        if self.band is not None:
            p.setPen(QPen(QColor(th["ACCENT"]), 1, Qt.DashLine))
            p.drawRect(QRectF(self.band[0], self.band[1]).normalized())

    def mousePressEvent(self, e):
        self.setFocus()
        pos = e.position()
        mvs = self.win.mvs
        t = self.tile_at(pos)
        if e.button() == Qt.RightButton:
            if t is not None:
                if t["uid"] not in mvs["sels"]:
                    mvs["sels"] = {t["uid"]}
                self.update()
                self.ed.context(t, e.globalPosition().toPoint())
            return
        if t is None:
            if not (e.modifiers() & (Qt.ShiftModifier | Qt.ControlModifier)):
                mvs["sels"] = set()
            self.band = [pos, pos]
            self.update()
            return
        if e.modifiers() & (Qt.ShiftModifier | Qt.ControlModifier):
            mvs["sels"] ^= {t["uid"]}
        elif t["uid"] not in mvs["sels"]:
            mvs["sels"] = {t["uid"]}
        r = self.trect(t)
        grip = pos.x() >= r.right() - self.GRIP and pos.y() >= r.bottom() - self.GRIP
        group = [x for x in mvs["tiles"] if x["uid"] in mvs["sels"]]
        self.drag = {"t": t, "grip": grip, "p0": pos, "orig": {x["uid"]: (x["x"], x["y"], x["w"], x["h"]) for x in group}}
        self.update()

    def mouseMoveEvent(self, e):
        pos = e.position()
        if self.band is not None:
            self.band[1] = pos
            rr = QRectF(self.band[0], self.band[1]).normalized()
            self.win.mvs["sels"] = {t["uid"] for t in self.win.mvs["tiles"] if rr.intersects(self.trect(t))}
            self.update()
            return
        d = self.drag
        if d is None:
            return
        a = self.area()
        dx, dy = (pos.x() - d["p0"].x()) / a.width(), (pos.y() - d["p0"].y()) / a.height()
        for t in self.win.mvs["tiles"]:
            o = d["orig"].get(t["uid"])
            if o is None:
                continue
            if d["grip"]:
                t["w"] = max(0.06, min(1.0 - o[0], o[2] + dx))
                t["h"] = max(0.06, min(1.0 - o[1], o[3] + dy))
                if e.modifiers() & Qt.ShiftModifier:
                    t["h"] = max(0.06, min(1.0 - o[1], t["w"] * o[3] / max(0.01, o[2])))
            else:
                t["x"] = max(0.0, min(1.0 - t["w"], o[0] + dx))
                t["y"] = max(0.0, min(1.0 - t["h"], o[1] + dy))
        self.update()
        self.win.mv_changed(live_only=True)

    def mouseReleaseEvent(self, _e):
        if self.drag is not None or self.band is not None:
            self.win.mark_dirty()
        self.drag = None
        self.band = None
        self.update()

    def keyPressEvent(self, e):
        if e.key() in (Qt.Key_Delete, Qt.Key_Backspace):
            for t in [x for x in self.win.mvs["tiles"] if x["uid"] in self.win.mvs["sels"]]:
                self.win.mv_remove_tile(t)
        else:
            super().keyPressEvent(e)

    def dragEnterEvent(self, e):
        if e.mimeData().hasFormat(MV_MIME):
            e.acceptProposedAction()

    dragMoveEvent = dragEnterEvent

    def dropEvent(self, e):
        kind, refs = json.loads(bytes(e.mimeData().data(MV_MIME)).decode("utf-8"))
        a = self.area()
        p = e.position()
        x, y = (p.x() - a.x()) / a.width(), (p.y() - a.y()) / a.height()
        for k, ref in enumerate(refs):
            self.win.mv_add_tile(kind, ref, x + 0.03 * k, y + 0.03 * k)
        e.acceptProposedAction()


class MultiviewEditor(QDialog):
    """«Multiview» (the classic window): the screen it goes on, On / Off, clear, tile quality, play on double click, the outputs
    and inputs to drag onto the screen."""
    _inst = None

    def __init__(self, win):
        super().__init__(win)
        self.win = win
        T = win.T
        self.setWindowTitle(T("mv_title"))
        self.resize(940, 560)
        self.setMinimumSize(760, 480)
        lay = QVBoxLayout(self)
        top = QHBoxLayout()
        top.addWidget(QLabel(T("mv_screen")))
        self.pick = QComboBox()
        self.pick.setMinimumWidth(260)
        self.pick.activated.connect(self.pick_changed)
        top.addWidget(self.pick)
        self.on_btn = QPushButton()
        self.on_btn.clicked.connect(win.mv_toggle)
        top.addWidget(self.on_btn)
        top.addWidget(win.kbtn("mv_clear", win.mv_clear, ""))
        top.addSpacing(10)
        top.addWidget(QLabel(T("mv_quality")))
        self.q = QComboBox()
        self.q.addItems([P.MV_Q_LABEL[q] for q in P.MV_QUALITIES])
        self.q.setCurrentIndex(P.MV_QUALITIES.index(win.mvs.get("q", "auto")) if win.mvs.get("q", "auto") in P.MV_QUALITIES else 0)
        self.q.activated.connect(lambda k: (win.mvs.__setitem__("q", P.MV_QUALITIES[k]), win.mv_changed(), win.mark_dirty()))
        top.addWidget(self.q)
        self.dbl = QCheckBox(T("mv_play_dbl"))
        self.dbl.setChecked(bool(win.mvs.get("dbl")))
        self.dbl.toggled.connect(lambda v: (win.mvs.__setitem__("dbl", bool(v)), win.mark_dirty()))
        top.addWidget(self.dbl)
        top.addStretch(1)
        lay.addLayout(top)
        h = QLabel(T("mv_hint"))
        h.setProperty("kind", "hint")
        h.setWordWrap(True)
        lay.addWidget(h)
        body = QHBoxLayout()
        left = QVBoxLayout()
        self.lists = {}
        for kind, key in (("out", "mv_outputs"), ("in", "mv_inputs")):
            left.addWidget(QLabel(T(key)))
            lb = MvSrcList(kind, self)
            lb.setFixedWidth(240)
            left.addWidget(lb, 1 if kind == "in" else 0)
            self.lists[kind] = lb
        body.addLayout(left)
        self.cv = MvCanvas(self)
        body.addWidget(self.cv, 1)
        lay.addLayout(body, 1)
        self.fill()

    def fill(self):
        win = self.win
        self.pick.clear()
        self.pick.addItem(win.T("screen_none"))
        for i, sc in enumerate(QGuiApplication.screens()):
            self.pick.addItem(win.screen_label(i, sc))
        k = win.mv_screen_index()
        self.pick.setCurrentIndex(0 if k is None else k + 1)
        for kind, lb in self.lists.items():
            lb.clear()
            if kind == "out":
                for o in win.outs:
                    w = QListWidgetItem(f"{o.num}  {o.name.text()}")
                    w.setData(Qt.UserRole, o.num)
                    lb.addItem(w)
            else:
                for k_, it in enumerate(win.items):
                    if it.get("is_group"):
                        continue
                    w = QListWidgetItem(f"{k_ + 1}. {win.item_name(it)}")
                    w.setData(Qt.UserRole, it["id"])
                    lb.addItem(w)
        self.style_btn()
        self.cv.update()

    def style_btn(self):
        on = self.win.mvs["on"]
        self.on_btn.setText(P._ico_split(self.win.T("out_off" if on else "out_on"))[1])
        self.on_btn.setProperty("kind", "danger" if on else "accent")
        self.on_btn.style().unpolish(self.on_btn)
        self.on_btn.style().polish(self.on_btn)

    def pick_changed(self, k):
        scs = QGuiApplication.screens()
        if k <= 0 or k - 1 >= len(scs):
            self.win.mvs["geo"] = None
        else:
            sc = scs[k - 1]
            owner = next((o for o in self.win.outs if o.screen_idx == k - 1 and o.screen_win is not None), None)
            if owner is not None:
                self.win.status(self.win.t("st_mv_taken", o=owner.name.text()))
            g, r = sc.geometry(), sc.devicePixelRatio()
            self.win.mvs["geo"] = (int(g.x() * r), int(g.y() * r), int(g.width() * r), int(g.height() * r))
        self.win.mark_dirty()
        if self.win.mvs["on"]:
            self.win.mv_start()
        self.cv.update()

    def add_selected(self, kind):
        refs = [w.data(Qt.UserRole) for w in self.lists[kind].selectedItems()]
        for k, ref in enumerate(refs):
            x, y = self.win.mv_free_spot()
            self.win.mv_add_tile(kind, ref, x, y)

    def context(self, t, gpos):
        win, T = self.win, self.win.T
        group = [x for x in win.mvs["tiles"] if x["uid"] in win.mvs["sels"]] or [t]
        m = QMenu(self)
        m.addAction(T("mv_copy_size"), lambda: win.__dict__.__setitem__("_mv_size_clip", (t["w"], t["h"])))
        m.addAction(T("mv_paste_size"), lambda: [win.mv_set(x, w=win._mv_size_clip[0], h=win._mv_size_clip[1]) for x in group]
                    ).setEnabled(bool(win.__dict__.get("_mv_size_clip")))
        m.addAction(T("mv_copy_pos"), lambda: win.__dict__.__setitem__("_mv_pos_clip", (t["x"], t["y"])))
        m.addAction(T("mv_paste_pos"), lambda: [win.mv_set(x, x=win._mv_pos_clip[0], y=win._mv_pos_clip[1]) for x in group]
                    ).setEnabled(bool(win.__dict__.get("_mv_pos_clip")))
        m.addSeparator()
        rm = m.addMenu(T("mv_rotate"))
        for deg in (0, 90, 180, 270):
            rm.addAction(("✓ " if t.get("rot", 0) == deg else "    ") + f"{deg}°", lambda d=deg: [win.mv_set(x, rot=d) for x in group])
        rm.addSeparator()
        rm.addAction(T("mv_rot_cw"), lambda: [win.mv_set(x, rot=(x.get("rot", 0) + 90) % 360) for x in group])
        rm.addAction(T("mv_rot_ccw"), lambda: [win.mv_set(x, rot=(x.get("rot", 0) - 90) % 360) for x in group])
        m.addAction(T("mv_fit_aspect"), lambda: [win.mv_fit_tile(x) for x in group])
        m.addSeparator()
        m.addAction(T("mv_front"), lambda: win.mv_order(t, True))
        m.addAction(T("mv_back"), lambda: win.mv_order(t, False))
        m.addSeparator()
        m.addAction(T("mv_remove"), lambda: [win.mv_remove_tile(x) for x in group])
        m.exec(gpos)

    def closeEvent(self, e):
        MultiviewEditor._inst = None
        e.accept()


class MvLive(QWidget):
    """The Multiview on its screen: every tile's picture (an output, or an input played muted) with its name in its colour;
    double click: plays the input under the mouse (option), otherwise closes the Multiview."""

    def __init__(self, win):
        super().__init__(None, Qt.Window | Qt.FramelessWindowHint)
        self.win = win
        self.setStyleSheet("background:black;")
        self.boxes = {}
        self.engs = {}

    def place(self):
        geo = self.win.mvs["geo"]
        scs = QGuiApplication.screens()
        k = self.win.mv_screen_index()
        if k is not None:
            self.setGeometry(scs[k].geometry())
        elif geo:
            self.setGeometry(*geo)
        W, H = self.width(), self.height()
        keep = set()
        for t in self.win.mvs["tiles"]:
            keep.add(t["uid"])
            b = self.boxes.get(t["uid"])
            key = (t["kind"], t["ref"], t.get("rot", 0), self.win.mvs.get("q", "auto"))
            if b is None or b.key != key:
                if b is not None:
                    self._drop(t["uid"])
                b = self._make(t)
                b.key = key
                self.boxes[t["uid"]] = b
            b.setGeometry(int(t["x"] * W), int(t["y"] * H), max(20, int(t["w"] * W)), max(20, int(t["h"] * H)))
            b.lbl.setText(self.win.mv_tile_name(t))
            b.lbl.setStyleSheet(f"background:{self.win.mv_tile_color(t)}; color:white; font-weight:bold; padding:1px 6px;")
            b.show()
            b.raise_()
        for uid in [u for u in self.boxes if u not in keep]:
            self._drop(uid)

    def _make(self, t):
        b = QWidget(self)
        bl = QVBoxLayout(b)
        bl.setContentsMargins(0, 0, 0, 0)
        bl.setSpacing(0)
        b.lbl = QLabel("")
        bl.addWidget(b.lbl)
        if t["kind"] == "out":
            o = self.win.out_by_num(t["ref"])
            eng = o.eng if o is not None else OutputEngine(muted=True)
            own = o is None
        else:
            eng = OutputEngine(muted=True)
            own = True
            it = self.win.item_by_id(t["ref"])
            if it is not None:
                self.win.mv_load_input(eng, it)
        v = VideoView(eng, "")
        v.mv_rot = t.get("rot", 0)
        bl.addWidget(v, 1)
        b.view, b.eng, b.own, b.uid = v, eng, own, t["uid"]
        if own:
            self.engs[t["uid"]] = eng
        q = self.win.mvs.get("q", "auto")
        if own and q != "auto":
            try:
                eng.m.vf = f"lavfi=[scale=-2:ih*{1.0 / int(q.split('/')[1]):.4f}]"
            except Exception:
                pass
        return b

    def _drop(self, uid):
        b = self.boxes.pop(uid, None)
        if b is None:
            return
        if b.view in b.eng.views:
            b.eng.views.remove(b.view)
        if b.own:
            self.engs.pop(uid, None)
            try:
                b.eng.close()
            except Exception:
                pass
        b.setParent(None)
        b.deleteLater()

    def mouseDoubleClickEvent(self, e):
        mvs = self.win.mvs
        if mvs.get("dbl"):
            p = e.position()
            W, H = self.width(), self.height()
            for t in reversed(mvs["tiles"]):
                if t["x"] * W <= p.x() <= (t["x"] + t["w"]) * W and t["y"] * H <= p.y() <= (t["y"] + t["h"]) * H:
                    if t["kind"] == "in":
                        it = self.win.item_by_id(t["ref"])
                        if it is not None:
                            self.win.play_item(it)
                    return
            return
        self.win.mv_stop()

    def close_(self):
        for uid in list(self.boxes):
            self._drop(uid)
        self.close()


class MultiviewMixin:
    """The classic Multiview: tiles of outputs / inputs placed freely on a screen of their own."""

    def mv_init(self):
        self.mvs = {"geo": None, "tiles": [], "q": "auto", "dbl": False, "on": False, "sels": set(), "uid": 0}
        self.mv_live = None

    def mv_screen_index(self):
        g = self.mvs["geo"]
        return screen_index_from_geo(list(g)) if g else None

    def mv_tile_name(self, t):
        if t["kind"] == "out":
            o = self.out_by_num(t["ref"])
            return f"{t['ref']}  {o.name.text() if o else '?'}"
        it = self.item_by_id(t["ref"])
        return self.item_name(it) if it else "?"

    def mv_tile_color(self, t):
        if t["kind"] == "out":
            o = self.out_by_num(t["ref"])
            return o.color if o else "#555"
        it = self.item_by_id(t["ref"])
        o = self.out_by_num((it or {}).get("output"))
        return o.color if o else "#555"

    def mv_free_spot(self):
        for y in (0.0, 0.25, 0.5, 0.75):
            for x in (0.0, 0.25, 0.5, 0.75):
                if not any(t["x"] <= x + 0.01 < t["x"] + t["w"] and t["y"] <= y + 0.01 < t["y"] + t["h"] for t in self.mvs["tiles"]):
                    return x, y
        return 0.05, 0.05

    def mv_add_tile(self, kind, ref, x, y):
        self.mvs["uid"] += 1
        t = {"uid": self.mvs["uid"], "kind": kind, "ref": ref, "w": 0.25, "h": 0.25, "rot": 0, "asp": None}
        t["x"], t["y"] = max(0.0, min(0.75, x)), max(0.0, min(0.75, y))
        self.mvs["tiles"].append(t)
        self.mvs["sels"] = {t["uid"]}
        self.mv_fit_tile(t)
        self.mark_dirty()

    def mv_set(self, t, **kw):
        t.update(kw)
        t["x"], t["y"] = max(0.0, min(1.0 - t["w"], t["x"])), max(0.0, min(1.0 - t["h"], t["y"]))
        self.mv_changed()
        self.mark_dirty()

    def mv_fit_tile(self, t):
        """The tile's height to its picture's aspect (turned 90°: the other way)."""
        g = self.mvs["geo"] or (0, 0, 1920, 1080)
        if t["kind"] == "out":
            o = self.out_by_num(t["ref"])
            W, H = o.out_size() if o is not None else (1920, 1080)
        else:
            W, H = 16, 9
        if t.get("rot") in (90, 270):
            W, H = H, W
        t["h"] = max(0.06, min(1.0 - t["y"], t["w"] * (g[2] / g[3]) * H / max(1, W)))
        self.mv_changed()

    def mv_order(self, t, front):
        ts = self.mvs["tiles"]
        ts.remove(t)
        (ts.append if front else lambda x: ts.insert(0, x))(t)
        self.mv_changed()
        self.mark_dirty()

    def mv_remove_tile(self, t):
        if t in self.mvs["tiles"]:
            self.mvs["tiles"].remove(t)
        self.mvs["sels"].discard(t["uid"])
        self.mv_changed()
        self.mark_dirty()

    def mv_clear(self):
        self.mvs["tiles"], self.mvs["sels"] = [], set()
        self.mv_changed()
        self.mark_dirty()

    def mv_changed(self, live_only=False):
        ed = MultiviewEditor._inst
        if ed is not None and not live_only:
            ed.cv.update()
        if self.mv_live is not None:
            self.mv_live.place()

    def mv_load_input(self, eng, it):
        if it.get("is_countdown"):
            self.load_countdown(eng, it, 2)
        elif it.get("is_slideshow"):
            self.ss_attach(eng, it)
        elif is_live_item(it):
            self._live_on(eng, it, 2)
        else:
            self.load_media(eng, it, "pv", loop=True)
        self.apply_item_xf(eng, None if it.get("is_countdown") else it)

    def multiview(self):
        """«Multiview» button: its editor (the classic window)."""
        ed = MultiviewEditor._inst
        if ed is None:
            ed = MultiviewEditor._inst = MultiviewEditor(self)
        else:
            ed.fill()
        ed.show()
        ed.raise_()
        ed.activateWindow()

    def mv_toggle(self):
        (self.mv_stop if self.mvs["on"] else self.mv_start)()

    def mv_start(self):
        if self.mv_screen_index() is None:
            self.status(self.T("st_mv_no_screen"))
            return
        if self.mv_live is None:
            self.mv_live = MvLive(self)
        self.mvs["on"] = True
        self.mv_live.place()
        self.mv_live.showFullScreen()
        self.mv = self.mv_live
        self.status(self.T("st_mv_on"))
        ed = MultiviewEditor._inst
        if ed is not None:
            ed.style_btn()

    def mv_stop(self):
        self.mvs["on"] = False
        if self.mv_live is not None:
            self.mv_live.close_()
            self.mv_live = None
        self.mv = None
        ed = MultiviewEditor._inst
        if ed is not None:
            ed.style_btn()

    def mv_load(self, raw):
        self.mv_stop()
        self.mv_init()
        if not isinstance(raw, dict):
            return
        self.mvs["dbl"] = raw.get("play_dbl") is True
        if raw.get("quality") in P.MV_QUALITIES:
            self.mvs["q"] = raw["quality"]
        g = raw.get("geo")
        self.mvs["geo"] = tuple(int(v) for v in g) if (isinstance(g, list) and len(g) == 4 and all(isinstance(v, int) for v in g)) else None
        for r in raw.get("tiles") or []:
            if not isinstance(r, dict) or r.get("kind") not in ("out", "in") or not isinstance(r.get("ref"), int):
                continue
            if r["kind"] == "in":
                if not (0 <= r["ref"] < len(self.items)):
                    continue
                ref = self.items[r["ref"]]["id"]
            else:
                ref = r["ref"]
            vals = {k: P.num(r.get(k), 0.1, 0.0, 1.0) for k in ("x", "y", "w", "h")}
            vals["w"], vals["h"] = max(0.06, vals["w"]), max(0.06, vals["h"])
            self.mvs["uid"] += 1
            vals["rot"] = r.get("rot") if r.get("rot") in (0, 90, 180, 270) else 0
            a = r.get("asp")
            vals["asp"] = float(a) if isinstance(a, (int, float)) and not isinstance(a, bool) and 0.1 < a < 10 else None
            self.mvs["tiles"].append({"uid": self.mvs["uid"], "kind": r["kind"], "ref": ref, **vals})
        ed = MultiviewEditor._inst
        if ed is not None:
            ed.fill()

    def mv_data(self):
        idx = {it["id"]: k for k, it in enumerate(self.items)}
        tiles = []
        for t in self.mvs["tiles"]:
            ref = t["ref"] if t["kind"] == "out" else idx.get(t["ref"])
            if ref is None:
                continue
            tiles.append({"kind": t["kind"], "ref": ref, **{k: round(t[k], 4) for k in ("x", "y", "w", "h")},
                          "rot": t.get("rot", 0) if t.get("rot", 0) in (0, 90, 180, 270) else 0,
                          "asp": round(t["asp"], 4) if isinstance(t.get("asp"), (int, float)) else None})
        return {"geo": list(self.mvs["geo"]) if self.mvs["geo"] else None, "tiles": tiles, "quality": self.mvs.get("q", "auto"),
                "play_dbl": bool(self.mvs.get("dbl"))}

    def mv_input_ids(self):
        return {t["ref"] for t in self.mvs["tiles"] if t["kind"] == "in"} if self.mvs["on"] else set()


class NetMixin:
    """Network (the classic interface's servers, same ports and formats): the web server (the app in a browser: outputs, list, the
    output's picture as MJPEG, the full DMX window) and Main / Backup synchronisation."""

    # ---------------------------------------------------------------- helpers (HTTP threads -> GUI thread)
    def ui_run(self, fn, timeout=3.0):
        """From another thread: run fn on the GUI thread and wait for its result."""
        if threading.current_thread() is threading.main_thread():
            return fn()
        box, ev = {}, threading.Event()

        def run():
            try:
                box["r"] = fn()
            except Exception as exc:
                box["e"] = exc
            ev.set()
        self.ui_call.emit(run)
        if not ev.wait(timeout):
            raise ValueError("the app is busy")
        if "e" in box:
            raise ValueError(str(box["e"]))
        return box.get("r")

    # ---------------------------------------------------------------- web server
    def _web_texts(self):
        keys = [k for k in P.STR.get("pt", {}) if k.startswith(("dmx_", "wsrv_"))]
        return {k: self.T(k) for k in keys}

    def _web_out(self, n):
        o = next((o for o in list(self.outs) if o.num == n and o.src is None), None)
        if o is None:
            raise ValueError(f"no output {n}")
        return o

    def _web_dmx_get(self, n):
        return self.ui_run(lambda: self._web_dmx_get_ui(n))

    def _web_dmx_get_ui(self, n):
        from html import escape as html_escape
        o = self._web_out(n)
        cfg = P.dmx_clean(o.dmx)
        mp = o._dmx
        cols = {}
        if mp is not None:
            for k, cells in list((mp.colors or {}).items()):
                if len(cells) <= 600:
                    cols[str(k)] = [[int(max(0, min(255, v))) for v in c] for c in cells]
        W, H = o.out_size()
        T = self.T
        if not cfg["on"]:
            status = T("dmx_st_off")
        elif mp is None:
            status = T("dmx_st_nonp") if np is None else "…"
        elif mp.err:
            status = '<span class="err">' + html_escape(T("dmx_st_err").format(err=mp.err)) + "</span>"
        else:
            status = '<span class="on">' + html_escape(T("dmx_st_on").format(u=mp.status or "0", d=cfg["dest"], p=cfg["port"],
                                                                             n=mp.sent)) + "</span>"
        return {"ok": True, "name": o.name.text(), "cfg": cfg, "rev": getattr(o, "_dmx_rev", 0), "colors": cols,
                "aspect": W / max(1, H), "status": status, "t": self._web_texts(), "modes": list(P.DMX_MODES),
                "orders": list(P.DMX_ORDERS), "pix": list(P.DMX_PIX_ORDERS), "bcast": self._web_bcast(cfg["iface"])}

    def _web_bcast(self, iface):
        c = self.__dict__.get("_web_ifc")
        if c is None or time.monotonic() - c[0] > 30:
            c = (time.monotonic(), P.local_ipv4())
            self._web_ifc = c
        m = next((m for ip, _l, m in c[1] if ip == iface), None)
        return P.dmx_broadcast(iface, m) if m is not None else "255.255.255.255"

    def _web_dmx_set(self, n, body):
        def run():
            o = self._web_out(n)
            o.dmx = P.dmx_clean(body)
            o._dmx_rev = getattr(o, "_dmx_rev", 0) + 1
            o.dmx_apply()
            d = DmxDialog._open.get(id(o))
            if d is not None:                                # the DMX window open in the app follows
                d.cfg.clear()
                d.cfg.update(o.dmx)
                o.dmx = d.cfg
                d.sel = None
                d.fill_list()
                d.show_props()
            self.mark_dirty()
            return {"ok": True, "rev": o._dmx_rev, "cfg": P.dmx_clean(o.dmx)}
        return self.ui_run(run)

    def _web_frame_jpeg(self, n, width, prev=None):
        """The output's picture as JPEG (from the Output Tap). With prev (the token of the last frame sent) returns (token, jpeg),
        jpeg None when nothing new arrived."""
        o = self._web_out(n)
        if np is None:
            return (prev, None) if prev is not None else None
        width = max(160, min(1280, int(width)))
        o._web_used = time.monotonic()
        if not getattr(o, "_web_tap", False):
            o._web_tap = True
            self.ui_call.emit(lambda o=o: o.tap.use("web", True))
        s = o.tap._slot
        if prev is not None and s is prev:
            return prev, None
        if s is None:
            return (prev, None) if prev is not None else None
        fr = s[0]
        from PIL import Image
        k = max(1, fr.shape[1] // width)
        im = Image.fromarray(np.ascontiguousarray(fr[::k, ::k, 2::-1]))
        if im.width > width:
            im = im.resize((width, max(2, int(im.height * width / im.width))), Image.BILINEAR)
        b = io.BytesIO()
        im.save(b, "JPEG", quality=70)
        return (s, b.getvalue()) if prev is not None else b.getvalue()

    def _web_tick(self):
        """Stops the picture read-backs nobody asked for in the last 5 s (pages closed); the indicator."""
        for o in self.outs:
            if getattr(o, "_web_tap", False) and time.monotonic() - getattr(o, "_web_used", 0) > 5.0:
                o._web_tap = False
                o.tap.use("web", False)
        self._web_indicator()

    def web_start(self):
        self.web_stop()
        c = P.web_cfg_clean(load_cfg().get("web"))
        if not c["on"]:
            self._web_indicator()
            return ""
        host, port = P.web_parse_addr(c["addr"])
        try:
            iface = c["iface"] if c["iface"] in [ip for ip, _l, _m in P.local_ipv4()] else ""
            self._web = P.WebServer(self, port, c["key"], host, iface)
            P.diag_log(f"qt web: http://{host}.local:{port}/ (port {port})")
            err = ""
        except OSError as exc:
            self._web = None
            err = self.T("wsrv_port_busy").format(port=port, err=str(exc)[:120])
            P.diag_log(f"qt web: could not start on port {port} ({exc})")
        self._web_indicator()
        return err

    def web_stop(self):
        w, self._web = self.__dict__.get("_web"), None
        if w is not None:
            threading.Thread(target=w.stop, daemon=True).start()

    def _web_indicator(self):
        th = P.THEMES[self.theme]
        w = self.__dict__.get("_web")
        on = P.web_cfg_clean(load_cfg().get("web"))["on"] if w is None else True
        if w is None:
            txt, fg, bg = "○ Web", ("white" if on else th["MUTED"]), (th["RED"] if on else th["PANEL"])
        else:
            n = len(w.clients())
            txt, fg, bg = (f"● Web ({n})" if n else "● Web"), "white", th["GREEN"]
        if self.web_lbl.text() != txt:
            self.web_lbl.setText(txt)
        self.web_lbl.setStyleSheet(f"color:{fg}; background:{bg}; font-weight:bold; padding:2px 8px;")

    # ---------------------------------------------------------------- Main / Backup synchronisation
    def _sy(self):
        if "sync" not in self.__dict__:
            self.sync = {"role": "off", "server": None, "client": None, "hash": None, "rev": 0, "files": {}, "fcache": {}, "queue": [],
                         "dl_total": 0, "dl_done": 0, "dl_busy": False, "hold_until": 0.0, "promoted": False, "applied": 0, "n": 0,
                         "last_apply": 0.0, "err_once": False, "dl_stop": False}
        return self.sync

    def _sync_cfg(self):
        c = dict(load_cfg().get("sync") or {})
        c.setdefault("role", "off")
        c.setdefault("host", "")
        c.setdefault("port", P.SYNC_PORT)
        c.setdefault("key", "")
        c.setdefault("fail", 3)
        return c

    def _sync_save(self, c):
        save_cfg({"sync": c})

    def is_backup(self):
        return self._sy()["role"] == "backup"

    def _sync_media_dir(self):
        d = os.path.join(os.path.expanduser("~"), ".leitor_sync", "media")
        os.makedirs(d, exist_ok=True)
        return d

    def _sync_label(self, pct=None):
        tag = {"main": " · Main", "backup": " · Backup"}.get(self._sy()["role"], "")
        return P._ico_split(self.T("btn_sync"))[1] + tag + (f" {pct}%" if pct is not None else "")

    def _sync_style(self):
        s = self._sy()
        th = P.THEMES[self.theme]
        bg = {"main": th["RED"], "backup": th["GREEN"]}.get(s["role"])
        self.sync_btn.setStyleSheet(f"background:{bg}; color:white;" if bg else "")
        self._sync_prog_update()

    def _sync_prog_update(self):
        s = self._sy()
        done = total = 0
        if s["role"] == "backup" and (s["dl_busy"] or s["queue"]):
            done, total = s["dl_done"], s["dl_total"]
        elif s["role"] == "main" and s["server"] is not None:
            done, total = s["server"].progress()
        pct = max(0, min(100, int(done * 100 / total))) if total > 0 else None
        txt = self._sync_label(pct)
        if self.sync_btn.text() != txt:
            self.sync_btn.setText(txt)
        self.sync_bar.setVisible(pct is not None)
        if pct is not None:
            self.sync_bar.setValue(pct)

    def _sync_prog_tick(self):
        s = self._sy()
        try:
            self._sync_prog_update()
            cl = s["client"]
            if s["role"] == "backup" and cl is not None and cl.connected:
                busy = s["dl_busy"] or s["queue"]
                cl.send({"t": "prog", "done": s["dl_done"] if busy else 0, "total": s["dl_total"] if busy else 0})
        except Exception:
            pass

    def sync_autostart(self):
        c = self._sync_cfg()
        if c["role"] in ("main", "backup") and c["key"]:
            self.sync_start(c["role"])

    def sync_start(self, role):
        self.sync_stop(quiet=True)
        c, s = self._sync_cfg(), self._sy()
        if not c["key"]:
            c["key"] = os.urandom(3).hex()
        c["role"] = role
        self._sync_save(c)
        s.update(hash=None, rev=0, files={}, fcache={}, queue=[], dl_total=0, dl_done=0, promoted=False, applied=0, n=0, dl_stop=False)
        if role == "main":
            try:
                s["server"] = P.SyncServer(c["key"], int(c["port"]), lambda: set(self._sy()["files"]))
            except OSError as exc:
                self.status(self.T("sy_err_listen").format(err=exc))
                c["role"] = "off"
                self._sync_save(c)
                self._sync_style()
                return
            s["role"] = "main"
            P.diag_log(f"qt sync: Main listening on {c['port']} (files {int(c['port']) + 1})")
            self._sy_tm.start(250)
        elif role == "backup":
            if not c["host"].strip():
                self.status(self.T("sy_err_host"))
                c["role"] = "off"
                self._sync_save(c)
                self._sync_style()
                return
            s["role"] = "backup"
            s["client"] = P.SyncClient(c["host"].strip(), int(c["port"]), c["key"],
                                       lambda m: self.ui_call.emit(lambda: self._sync_on_msg(m)))
            P.diag_log(f"qt sync: Backup connecting to {c['host']}:{c['port']}")
            self._sy_tm.start(1000)
        self._sync_style()

    def sync_stop(self, quiet=False):
        s = self._sy()
        s["dl_stop"] = True
        self._sy_tm.stop()
        for k in ("server", "client"):
            obj, s[k] = s[k], None
            if obj is not None:
                try:
                    obj.close()
                except Exception:
                    pass
        s["role"] = "off"
        if not quiet:
            c = self._sync_cfg()
            c["role"] = "off"
            self._sync_save(c)
        self._sync_style()

    def _sync_timer(self):
        s = self._sy()
        if s["role"] == "main":
            self._sync_main_tick()
        elif s["role"] == "backup":
            self._sync_watch()

    # -- Main
    def _sync_main_tick(self):
        s = self._sy()
        if s["server"] is None:
            return
        try:
            s["n"] += 1
            if s["n"] % 4 == 1:
                self._sync_main_state()
            s["server"].broadcast(self._sync_play_msg())
        except Exception as exc:
            if not s["err_once"]:
                s["err_once"] = True
                import traceback
                P.diag_log(f"qt sync Main: {exc}\n{traceback.format_exc()}")

    def _sync_main_state(self):
        s = self._sy()
        data = json.loads(json.dumps(self._show_data(), default=str))
        for it in data["items"]:
            it["rel"] = None
        h = P.sync_struct_hash(data)
        if h == s["hash"]:
            return
        s["hash"] = h
        s["rev"] += 1
        s["fcache"] = {}
        s["files"] = P.sync_scan_files(data, s["fcache"])
        s["server"].broadcast({"t": "state", "rev": s["rev"], "hash": h, "data": data,
                               "files": [{"p": p, "s": z} for p, z in s["files"].items()]}, remember=True)
        P.diag_log(f"qt sync Main: show sent (rev {s['rev']}, {len(data['items'])} items, {len(s['files'])} files)")

    def _sync_play_msg(self):
        outs = []
        for o in self.outs:
            if o.src is not None:
                continue
            it = o.eng.cur
            i = next((k for k, x in enumerate(self.items) if x is it), -1) if it is not None else -1
            pos, paused = 0.0, False
            if i >= 0:
                pos = float(o.eng._pos[0] or 0.0)
                try:
                    paused = bool(o.eng.m.pause) and o.eng.synth is None
                except Exception:
                    paused = False
            outs.append({"n": o.num, "i": i, "on": True, "win": o.screen_win is not None, "pos": round(pos, 3), "p": paused,
                         "v": int(o.vol.value()), "mu": bool(o.mute.isChecked())})
        sh = set(self.shuffle_cfg.values())
        g = {"mute": self.acts["mute_all"].isChecked(), "black": self.acts["blackout"].isChecked(),
             "mv": bool(self.mvs["on"]), "co": bool(self.co.on),
             "shuf": "off" if not sh else ("selected" if sh == {"selected"} else "all"), "lock": bool(self.kb_locked)}
        return {"t": "play", "outs": outs, "g": g}

    # -- Backup
    def _sync_on_msg(self, msg):
        if not self.is_backup():
            return
        try:
            if msg.get("t") == "state":
                self._sync_apply_state(msg)
            elif msg.get("t") == "play":
                self._sync_apply_play(msg)
        except Exception as exc:
            s = self._sy()
            if not s["err_once"]:
                s["err_once"] = True
                import traceback
                P.diag_log(f"qt sync Backup: {exc}\n{traceback.format_exc()}")

    def _sync_localize(self, data):
        """The Backup keeps its own screens and audio devices (they differ between computers)."""
        mine = {o.num: o.spec_out() for o in self.outs}
        for od in data.get("outputs", []):
            if not isinstance(od, dict):
                continue
            lo = mine.get(od.get("num"))
            if lo is not None:
                od["screen"] = lo.get("screen")
                od["audio"] = lo.get("audio")
            else:
                od.pop("screen", None)
                od.pop("audio", None)
        raw = getattr(self, "_raw", None) or {}
        for k in ("multiview", "composite"):
            if k in raw:
                data[k] = raw[k]
            else:
                data.pop(k, None)
        return data

    def _sync_apply_state(self, msg):
        s = self._sy()
        data = msg.get("data")
        if not isinstance(data, dict) or not isinstance(data.get("items"), list):
            return
        h = msg.get("hash") or P.sync_struct_hash(data)
        if h == s["hash"]:
            return
        s["hash"] = h
        folder = self._sync_media_dir()
        mapping, need = {}, []
        for f in msg.get("files", []):
            p, sz = f.get("p"), f.get("s")
            if not isinstance(p, str) or not isinstance(sz, int):
                continue
            try:
                if os.path.isfile(p) and os.path.getsize(p) == sz:
                    continue
            except OSError:
                pass
            loc = P.sync_local_path(folder, p)
            mapping[p] = loc
            if not (os.path.isfile(loc) and os.path.getsize(loc) == sz):
                need.append((p, loc, sz))
        data = self._sync_localize(P.sync_rewrite(data, mapping))
        s["files"] = mapping
        self._sync_enqueue(need)
        self.load_data(data, None)
        s["hold_until"] = time.time() + 1.5
        s["applied"] += 1
        s["last_apply"] = time.time()
        P.diag_log(f"qt sync Backup: show applied ({len(data['items'])} items, {len(need)} files to copy)")

    def _sync_enqueue(self, need):
        s = self._sy()
        queued = {q[0] for q in s["queue"]}
        for p, loc, sz in need:
            if p not in queued:
                s["queue"].append((p, loc, sz))
                s["dl_total"] += sz
        if s["queue"] and not s["dl_busy"]:
            s["dl_busy"], s["dl_stop"] = True, False
            threading.Thread(target=self._sync_dl_worker, daemon=True, name="sync-dl").start()

    def _sync_dl_worker(self):
        s, c = self._sy(), self._sync_cfg()
        host, port, key = c["host"].strip(), int(c["port"]), c["key"]
        fails = 0
        while s["queue"] and not s["dl_stop"]:
            p, loc, sz = s["queue"][0]

            def prog(n):
                s["dl_done"] += n
            ok = P.sync_download(host, port, key, p, loc, prog, lambda: s["dl_stop"])
            if ok:
                if s["queue"] and s["queue"][0][0] == p:
                    s["queue"].pop(0)
                fails = 0
                self.ui_call.emit(self._sync_files_ready)
            else:
                fails += 1
                time.sleep(min(10, 1 + fails))
        s["dl_busy"] = False
        if not s["queue"]:
            s["dl_total"] = s["dl_done"] = 0
            self.ui_call.emit(self._sync_files_ready)

    def _sync_files_ready(self):
        ch = False
        for it in self.items:
            if it.get("is_group") or is_live_item(it) or it.get("is_countdown") or str(it.get("path", "")).startswith(("http://", "https://")):
                continue
            miss = not os.path.exists(it.get("path") or "")
            if it.get("missing") != miss:
                it["missing"] = miss
                ch = True
        if ch:
            self.refresh_rows()

    def _sync_apply_play(self, msg):
        s, now = self._sy(), time.time()
        if now < s["hold_until"]:
            return
        for m in msg.get("outs", []):
            lo = next((o for o in self.outs if o.num == m.get("n") and o.src is None), None)
            if lo is None:
                continue
            st = lo.__dict__.setdefault("_sy", {"t": 0.0, "sk": 0.0})
            i = m.get("i", -1)
            cur = lo.eng.cur
            if not isinstance(i, int) or i < 0 or i >= len(self.items):
                if cur is not None and now - st["t"] > 1.0:
                    st["t"] = now
                    self.stop_output(lo)
            else:
                item = self.items[i]
                if cur is not item:
                    if now - st["t"] > 2.0 and not item.get("missing"):
                        st["t"] = now
                        self.play_item(item, out=lo)
                else:
                    if not is_live_item(item) and lo.eng.synth is None:
                        lp = lo.eng._pos[0]
                        target = float(m.get("pos", 0.0))
                        if lp is not None and abs(float(lp) - target) > 0.6 and now - st["sk"] > 1.5:
                            st["sk"] = now
                            lo.eng.seek(target)
                        try:
                            if bool(lo.eng.m.pause) != bool(m.get("p")):
                                lo.eng.m.pause = bool(m.get("p"))
                        except Exception:
                            pass
            want = bool(m.get("win"))
            if (lo.screen_win is not None) != want and now - st.get("w", 0.0) > 1.5 and (not want or lo.screen_idx is not None):
                st["w"] = now
                lo.on_btn.setChecked(want)
            v = int(m.get("v", lo.vol.value()))
            if lo.vol.value() != v:
                lo.vol.setValue(v)
            mu = bool(m.get("mu"))
            if lo.mute.isChecked() != mu:
                lo.mute.setChecked(mu)
        g = msg.get("g") or {}
        if self.acts["mute_all"].isChecked() != bool(g.get("mute")):
            self.mute_all(bool(g.get("mute")))
        if self.acts["blackout"].isChecked() != bool(g.get("black")):
            self.blackout(bool(g.get("black")))
        if bool(self.kb_locked) != bool(g.get("lock")):
            self.toggle_lock()
        if self.co.active() and bool(self.co.on) != bool(g.get("co")):
            (self.co_start if g.get("co") else self.co_stop)()
        if g.get("shuf") in ("off", "all", "selected", "output"):
            want = {} if g["shuf"] == "off" else {o.num: ("selected" if g["shuf"] == "selected" else "own") for o in self.outs
                                                  if o.src is None}
            if want != self.shuffle_cfg:
                self.shuffle_cfg = want
                th = P.THEMES[self.theme]
                self.shuffle_btn.setStyleSheet(f"background:{th['RED']}; color:white;" if want else "")

    def _sync_watch(self):
        s, c = self._sy(), self._sync_cfg()
        cl = s["client"]
        try:
            if cl is not None and cl.ever and time.time() - cl.last_rx > float(c["fail"]):
                self.sync_promote(auto=True)
                return
            self._sync_style()
        except Exception as exc:
            P.diag_log(f"qt sync watch: {exc}")

    def sync_promote(self, auto=False):
        """The Backup becomes the Main (the Main stopped answering, or the user said so). It keeps playing from where it is."""
        s = self._sy()
        if s["role"] != "backup":
            return
        P.diag_log(f"qt sync: Backup promoted to Main ({'Main stopped answering' if auto else 'by the user'})")
        self.sync_stop(quiet=True)
        self.sync_start("main")
        s["promoted"] = True
        self.status(self.T("sy_promoted"))
        if auto:
            QTimer.singleShot(200, lambda: QMessageBox.warning(self, self.T("sy_title"), self.T("sy_promoted_msg")))

    def open_sync(self):
        d = SyncDialog._inst
        if d is not None:
            d.raise_()
            d.activateWindow()
            return
        d = SyncDialog._inst = SyncDialog(self)
        d.show()

    def open_web_settings(self):
        d = WebDialog._inst
        if d is not None:
            d.raise_()
            d.activateWindow()
            return
        d = WebDialog._inst = WebDialog(self)
        d.show()


class SyncDialog(QDialog):
    """«Main / Backup synchronisation» (the classic window)."""
    _inst = None

    def __init__(self, win):
        super().__init__(win)
        self.win = win
        T = win.T
        c, s = win._sync_cfg(), win._sy()
        self.setWindowTitle(T("sy_title"))
        self.setFixedWidth(560)
        v = QVBoxLayout(self)
        v.setContentsMargins(14, 14, 14, 14)
        g = QGridLayout()
        g.addWidget(QLabel(T("sy_role")), 0, 0)
        from PySide6.QtWidgets import QRadioButton, QButtonGroup
        rf = QHBoxLayout()
        self.r_main, self.r_bk = QRadioButton(T("sync_role_main")), QRadioButton(T("sync_role_backup"))
        grp = QButtonGroup(self)
        for r_ in (self.r_main, self.r_bk):
            grp.addButton(r_)
            rf.addWidget(r_)
        rf.addStretch(1)
        role = s["role"] if s["role"] != "off" else (c["role"] if c["role"] != "off" else "main")
        (self.r_bk if role == "backup" else self.r_main).setChecked(True)
        g.addLayout(rf, 0, 1)
        self.e = {}
        for n, (lab, key, wd) in enumerate((("sy_host", "host", 200), ("sy_port", "port", 80), ("sy_key", "key", 150),
                                            ("sy_fail", "fail", 60)), start=1):
            g.addWidget(QLabel(T(lab)), n, 0)
            e = QLineEdit(str(c[key]))
            e.setFixedWidth(wd)
            g.addWidget(e, n, 1)
            self.e[key] = e
        v.addLayout(g)
        self.st = QLabel("")
        self.st.setWordWrap(True)
        v.addSpacing(8)
        v.addWidget(self.st)
        bar = QHBoxLayout()
        for ic, key, fn, kind in (("play_arrow", "sy_start", self.start, "accent"), ("stop", "sy_stop", self.stop, ""),
                                  ("swap_vert", "sy_promote", self.promote, "")):
            bar.addWidget(win.ibtn(ic, kind, fn, T(key)))
        bar.addStretch(1)
        v.addLayout(bar)
        hl = QLabel(T("sy_hint"))
        hl.setWordWrap(True)
        hl.setProperty("kind", "hint")
        v.addWidget(hl)
        self.tm = QTimer(self)
        self.tm.timeout.connect(self.refresh)
        self.tm.start(700)
        self.refresh()

    def apply_cfg(self):
        c = self.win._sync_cfg()
        try:
            c["port"] = max(1024, min(65000, int(self.e["port"].text())))
            c["fail"] = max(2, min(60, int(self.e["fail"].text())))
        except ValueError:
            pass
        c["host"], c["key"] = self.e["host"].text().strip(), self.e["key"].text().strip()
        if not c["key"]:
            c["key"] = os.urandom(3).hex()
            self.e["key"].setText(c["key"])
        self.win._sync_save(c)

    def start(self):
        self.apply_cfg()
        self.win.sync_start("backup" if self.r_bk.isChecked() else "main")
        self.refresh()

    def stop(self):
        self.win.sync_stop()
        self.refresh()

    def promote(self):
        self.win.sync_promote()
        self.refresh()

    def refresh(self):
        T, st, c = self.win.T, self.win._sy(), self.win._sync_cfg()
        lines = []
        if st["role"] == "main":
            srv = st["server"]
            lines.append(T("sy_st_main").format(n=srv.count() if srv else 0, port=c["port"]))
            d, tt = srv.progress() if srv else (0, 0)
            if tt:
                lines.append(T("sy_st_bk_files").format(done=d // 1048576, total=tt // 1048576))
            if st["rev"]:
                lines.append(T("sy_st_sent").format(n=st["rev"], f=len(st["files"])))
        elif st["role"] == "backup":
            cl = st["client"]
            if cl is not None and cl.denied:
                lines.append(T("sy_st_denied"))
            elif cl is not None and cl.connected:
                lines.append(T("sy_st_conn").format(host=c["host"]))
            else:
                lines.append(T("sy_st_wait").format(host=c["host"], err=(cl.err if cl else "")))
            if st["last_apply"]:
                lines.append(T("sy_st_applied").format(t=time.strftime("%H:%M:%S", time.localtime(st["last_apply"])), n=st["applied"]))
            if st["dl_total"]:
                lines.append(T("sy_st_files").format(done=st["dl_done"] // 1048576, total=st["dl_total"] // 1048576, left=len(st["queue"])))
        else:
            lines.append(T("sy_st_off"))
        if st["promoted"]:
            lines.append(T("sy_st_promoted"))
        txt = "\n".join(lines)
        if self.st.text() != txt:
            self.st.setText(txt)

    def closeEvent(self, e):
        self.tm.stop()
        SyncDialog._inst = None
        super().closeEvent(e)


class WebDialog(QDialog):
    """«Web server» (the classic window): on/off, address (mDNS), key, network card, the addresses to open."""
    _inst = None

    def __init__(self, win):
        super().__init__(win)
        self.win = win
        T = win.T
        c = P.web_cfg_clean(load_cfg().get("web"))
        self.setWindowTitle(T("wsrv_title"))
        self.setFixedWidth(540)
        v = QVBoxLayout(self)
        v.setContentsMargins(14, 14, 14, 14)
        hl = QLabel(T("wsrv_hint"))
        hl.setWordWrap(True)
        hl.setProperty("kind", "hint")
        v.addWidget(hl)
        self.on = QCheckBox(T("wsrv_enable"))
        self.on.setChecked(c["on"])
        v.addWidget(self.on)
        g = QGridLayout()
        g.addWidget(QLabel(T("wsrv_addr")), 0, 0)
        self.addr = QLineEdit(c["addr"])
        self.addr.setFixedWidth(240)
        g.addWidget(self.addr, 0, 1)
        ex = QLabel(T("wsrv_addr_ex"))
        ex.setProperty("kind", "hint")
        g.addWidget(ex, 1, 1)
        g.addWidget(QLabel(T("wsrv_key")), 2, 0)
        self.key = QLineEdit(c["key"])
        self.key.setFixedWidth(160)
        g.addWidget(self.key, 2, 1)
        g.addWidget(QLabel(T("dmx_iface")), 3, 0)
        self.ifs = [r for r in P.local_ipv4() if not r[0].startswith("169.254.")]
        self.ifc = QComboBox()
        self.ifc.addItems([T("dmx_if_all")] + [lab for _ip, lab, _m in self.ifs])
        self.ifc.setCurrentIndex(next((k + 1 for k, (ip, _l, _m) in enumerate(self.ifs) if ip == c["iface"]), 0))
        self.ifc.setMinimumWidth(280)
        g.addWidget(self.ifc, 3, 1)
        g.setColumnStretch(2, 1)
        v.addLayout(g)
        self.urls = QLabel("")
        self.urls.setProperty("kind", "hint")
        self.urls.setTextInteractionFlags(Qt.TextSelectableByMouse)
        v.addSpacing(8)
        v.addWidget(self.urls)
        self.msg = QLabel("")
        self.msg.setWordWrap(True)
        self.msg.setProperty("kind", "hint")
        v.addWidget(self.msg)
        row = QHBoxLayout()
        row.addWidget(win.ibtn("check", "accent", self.apply, T("wsrv_apply")))
        row.addWidget(win.ibtn("open_in_browser", "", self.open_browser, T("wsrv_open")))
        row.addStretch(1)
        row.addWidget(win.ibtn("close", "", self.close, P._ico_split(T("btn_close"))[1]))
        v.addSpacing(8)
        v.addLayout(row)
        self.warn = ""
        self.tm = QTimer(self)
        self.tm.timeout.connect(self.show_state)
        self.tm.start(1500)
        self.show_state()

    def if_ip(self):
        k = self.ifc.currentIndex() - 1
        return self.ifs[k][0] if 0 <= k < len(self.ifs) else ""

    def show_state(self):
        T = self.win.T
        host, port = P.web_parse_addr(self.addr.text())
        ws = self.win.__dict__.get("_web")
        k = self.key.text().strip()
        sfx = f"/?key={k}" if k else "/"
        lines = [f"http://{host}.local:{port}{sfx}"]
        lines += [f"http://{ip}:{port}{sfx}" for ip, _l, _m in P.local_ipv4() if not ip.startswith(("127.", "169.254."))
                  and (not self.if_ip() or ip == self.if_ip())]
        st = T("wsrv_running").format(n=len(ws.clients())) if ws is not None else T("wsrv_stopped")
        if ws is not None and ws.zc_err:
            st += "\n" + (T("wsrv_no_mdns") if ws.zc_err == "zeroconf" else T("wsrv_mdns_err").format(err=ws.zc_err))
        self.urls.setText(T("wsrv_urls") + "\n" + "\n".join(lines))
        self.msg.setText(("⚠ " + self.warn + "\n" if self.warn else "") + st)

    def apply(self):
        save_cfg({"web": P.web_cfg_clean({"on": self.on.isChecked(), "addr": self.addr.text(), "key": self.key.text(),
                                          "iface": self.if_ip()})})
        self.warn = self.win.web_start()
        QTimer.singleShot(600, self.show_state)

    def open_browser(self):
        import webbrowser
        _host, port = P.web_parse_addr(self.addr.text())
        k = self.key.text().strip()
        ws = self.win.__dict__.get("_web")
        ip = (ws.iface if ws is not None else "") or "127.0.0.1"
        webbrowser.open(f"http://{ip}:{port}/" + (f"?key={k}" if k else ""))

    def closeEvent(self, e):
        self.tm.stop()
        WebDialog._inst = None
        super().closeEvent(e)


class MainWindow(QMainWindow, TriggerEngine, NetMixin, SpecialItems, Teleprompter, Composite, MoreImports, VideoCall, InputTransform, ItemMenu, CaptureMixin, IsfMixin, NdiInMixin, UndoMixin, StartupMixin, ListOutMixin, WaveMixin, ApiFfMixin, SpotifyDropMixin, MultiviewMixin):
    api_kick = Signal()
    ui_call = Signal(object)

    def __init__(self, show=None):
        super().__init__()
        self.co_init()
        OutputEngine.tp_res_fn = self.tp_res
        _c0 = load_cfg()
        P.YT_COOKIES.update(P.yt_cookie_settings(_c0.get("yt_cookies")))      # (the YouTube / Drive sign-in, as the classic interface)
        P.YT_ANON["on"] = bool(_c0.get("yt_anon"))
        self._api_q = queue.Queue()
        self._api_state = {}
        self.api_kick.connect(self._api_run, Qt.QueuedConnection)
        self.ui_call.connect(lambda fn: fn(), Qt.QueuedConnection)
        cfg = load_cfg()
        self.lang = cfg.get("lang") if cfg.get("lang") in QS else "pt"
        self.theme = cfg.get("theme") if cfg.get("theme") in P.THEMES else "dark"
        self.items, self.outs = [], []
        self.show_path, self.dirty = None, False
        self._id = 0
        self._thumbs = {}
        self.tw = ThumbWorker()
        self.tw.ready.connect(self._thumb_ready)
        self.feeds = Feeds(self)
        self.cd_wins, self._cd_prev = {}, {}
        self._cd_audio = self._cd_run = self._cd_run_path = None
        self._cd_tm = QTimer(self)
        self._cd_tm.timeout.connect(self._cd_watch)
        self._cd_tm.start(200)
        self.eq_master, self.agc_master = None, False         # general EQ / AGC (Audio Options › Effects), saved in the show
        self._vu_tm = QTimer(self)
        self._vu_tm.timeout.connect(self._vu_tick)
        self._vu_tm.start(90)
        self._aud_tm = QTimer(self)
        self._aud_tm.timeout.connect(self._aud_tick)
        self._aud_tm.start(500)
        self.triggers = []
        self._trg_tm = QTimer(self)
        self._trg_tm.timeout.connect(self._trg_safe)
        self._trg_tm.start(200)
        self._web = None
        self._sy_tm = QTimer(self)
        self._sy_tm.timeout.connect(self._sync_timer)
        self._net_tm = QTimer(self)
        self._net_tm.timeout.connect(lambda: (self._web_tick(), self._sync_prog_tick()))
        self._net_tm.start(400)
        QTimer.singleShot(500, self.web_start)
        QTimer.singleShot(0, self.refresh_account_bar)
        self._pg_tm = QTimer(self)
        self._pg_tm.timeout.connect(self._pg_tick)
        self._pg_tm.start(200)
        self._tp_tm = QTimer(self)
        self._tp_tm.timeout.connect(self.tp_tick)
        self._tp_tm.start(33)
        self._ss_tm = QTimer(self)
        self._ss_tm.timeout.connect(self._ss_safe)
        self._ss_tm.start(40)
        QTimer.singleShot(1500, self.sync_autostart)
        self.feeds.changed.connect(self._feed_changed)
        self.pv_item = None
        self.ly_data, self.presets, self.ps_pv, self.ps_checked = {}, [], {}, {}
        self.shuffle, self.kb_locked, self.mv = False, False, None
        self.mv_init()
        self.shuffle_cfg, self.history, self.played = {}, [], set()
        self.resize(1320, 780)
        self.setMinimumSize(1200, 720)
        self._build()
        self.apply_theme()
        self.retranslate()
        start = show or ""                            # (a show given on the command line; otherwise the welcome window asks)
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
        self.ur_init()
        self.table.verticalScrollBar().valueChanged.connect(lambda _v: self.wave_layout())
        self.table.viewport().installEventFilter(self)
        self.table.horizontalHeader().sectionResized.connect(lambda *_a: self.wave_layout())
        self._wf_tm = QTimer(self)
        self._wf_tm.timeout.connect(self.wave_tick)
        self._wf_tm.start(100)
        if not show and not os.environ.get("MMP_NO_WELCOME"):
            self.startup_windows()

    # ---- text
    def t(self, key, **kw):
        s = QS.get(self.lang, QS["pt"]).get(key) or QS["pt"].get(key) or P.STR.get(self.lang, P.STR["pt"]).get(key) \
            or P.STR["pt"].get(key, key)              # (the Qt interface's own texts, then the classic interface's)
        try:
            return s.format(**kw) if kw else s
        except (KeyError, IndexError, ValueError):
            return s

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
        sbox = QWidget()
        sbl = QVBoxLayout(sbox)
        sbl.setContentsMargins(0, 0, 0, 0)
        sbl.setSpacing(2)
        self.sync_btn = self.kbtn("btn_sync", lambda: self.open_sync(), "smalltext")
        sbl.addWidget(self.sync_btn)
        from PySide6.QtWidgets import QProgressBar
        self.sync_bar = QProgressBar()
        self.sync_bar.setRange(0, 100)
        self.sync_bar.setTextVisible(False)
        self.sync_bar.setFixedHeight(4)
        self.sync_bar.hide()
        sbl.addWidget(self.sync_bar)
        tl.addWidget(sbox)
        tl.addWidget(self.kbtn("btn_logins", self.open_logins, "smalltext"))
        self.acc_bar = QWidget()
        QHBoxLayout(self.acc_bar).setContentsMargins(6, 0, 0, 0)
        tl.addWidget(self.acc_bar)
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
        self.lang_btn.setToolTip(self.T("tip_lang"))
        tl.addWidget(self.lang_btn)
        self.web_lbl = QLabel("○ Web")
        self.web_lbl.setCursor(Qt.PointingHandCursor)
        self.web_lbl.setToolTip(self.T("wsrv_tip"))
        self.web_lbl.mousePressEvent = lambda _e: self.open_web_settings()
        tl.addWidget(self.web_lbl)
        tl.addWidget(vsep())
        self.api_lbl = QLabel("○ Companion")
        self.api_lbl.setCursor(Qt.PointingHandCursor)
        self.api_lbl.mousePressEvent = lambda _e: self.api_info()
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
        self.up_btn.setToolTip(self.T("btn_up"))
        self.down_btn.setToolTip(self.T("btn_down"))
        for w in [self.import_btn, self.group_btn, self.view_btn,
                  self.kbtn("btn_audio_routing", lambda: AudioDialog.open_for(self)), self.kbtn("btn_pip", self.pip_settings), self.kbtn("btn_triggers", self.open_triggers),
                  self.kbtn("btn_vcall_opts", self.open_vcall_room), self.up_btn, self.down_btn, self.kbtn("btn_about", self._about)] \
                + self.pp_extra:
            bar.addWidget(w)
        ml.addWidget(barw)
        self.pp_bar2 = QWidget()
        b2 = FlowLayout(self.pp_bar2, 4, 4)
        for w in (self.kbtn("identify", self.identify, "accent"), self.kbtn("btn_multiview", self.multiview, "accent"),
                  self.co_btn_(self.kbtn("btn_composite", self.open_composite, "accent"))):
            b2.addWidget(w)
        self.pp_decks = QCheckBox(self.T("opt_engine"))
        self.pp_decks.setToolTip(self.T("tip_engine"))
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
        self.table.horizontalHeader().setContextMenuPolicy(Qt.CustomContextMenu)
        self.table.horizontalHeader().customContextMenuRequested.connect(self.header_menu)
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
        QTimer.singleShot(500, self.ip_audio_apply)      # (the pre-listen device chosen before)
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
        tips = ("tip_to_in", "tip_frame_back", "tip_play", "tip_stop", "tip_frame_fwd", "tip_to_out", None, None, None, "ipa_tip")
        for w, tip in zip((self.ibtn("keyboard_tab_rtl", "small", lambda: self.ip_eng.seek(float(self._ip_it().get("in") or 0))),
                           self.ibtn("chevron_left", "small", lambda: self._ip_cmd("frame-back-step")), self.ip_play_btn,
                           self.ibtn("stop", "small", self._ip_stop), self.ibtn("chevron_right", "small", lambda: self._ip_cmd("frame-step")),
                           self.ibtn("keyboard_tab", "small", lambda: self.ip_eng.seek(float(self._ip_it().get("out") or self.ip_eng._pos[1]))),
                           self.kbtn("btn_mark_in", self.mark_in, "small"), self.kbtn("btn_mark_out", self.mark_out, "small"),
                           self.kbtn("btn_marks_clear", self.clear_marks, "small"), self.kbtn("ipa_btn", self._ip_audio, "small")), tips):
            if tip:
                w.setToolTip(self.T(tip))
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
                  self.kbtn("btn_multiview", self.multiview, "accent"), self.co_btn_(self.kbtn("btn_composite", self.open_composite, "accent"))):
            hb.addWidget(w)
        self.decks = QCheckBox(self.T("opt_engine"))
        self.decks.setToolTip(self.T("tip_engine"))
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
        for ic, fn, tip in (("chevron_left", lambda: self._pv_step(-1), "tip_frame_back"),
                            ("play_arrow", lambda: self.pv_eng.toggle_pause(), "tip_play"),
                            ("stop", lambda: self.pv_eng.stop(), "tip_stop"), ("chevron_right", lambda: self._pv_step(1), "tip_frame_fwd")):
            b_ = self.ibtn(ic, "small", fn)
            b_.setToolTip(self.T(tip))
            pb.addWidget(b_)
        pb.addStretch(1)
        self.take_btn = QPushButton("CUT ▶")
        self.take_btn.setToolTip(self.T("pp_cut_tip"))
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
        self.pg_pick.setToolTip(self.T("pp_pick_tip"))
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
        b_tr = self.ibtn("transform", "icon", lambda: self._pg_card() and TransformDialog.open_for(self._pg_card()), "Transform")
        b_tr.setToolTip(self.T("tip_transform"))
        r2.addWidget(b_tr)
        r2.addWidget(self.ibtn("palette", "icon", lambda: self._pg_card() and DmxDialog.open_for(self._pg_card()), "DMX"))
        self.pg_tp = self.ibtn("view_quilt", "icon", lambda: self._pg_card() and self._pg_tp_menu(), "Test")
        r2.addWidget(self.pg_tp)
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
        for ic, fn, tip in (("skip_previous", lambda: self._pg_card() and self.step(self._pg_card(), -1), "tip_prev"),
                            ("play_arrow", lambda: self._pg_card() and self._pg_card()._play_pause(), "tip_play"),
                            ("stop", lambda: self._pg_card() and self._pg_card()._stop(), "tip_stop"),
                            ("skip_next", lambda: self._pg_card() and self.step(self._pg_card(), 1), "pp_next_tip"),
                            ("fullscreen", lambda: self._pg_card() and self._pg_card()._big_monitor(), "tip_big_mon")):
            b_ = self.ibtn(ic, "small", fn)
            b_.setToolTip(self.T(tip))
            gb.addWidget(b_)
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
        tabs.addWidget(self.kbtn("btn_group", self.add_group))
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
        self.pg_chks = []
        for k, text in enumerate((self.T("btn_ndi_out"), "◙ MMP - Virtual Camera", "🎤 MMP - Output 1 Audio", self.T("btn_tc"),
                                  "📊 " + self.T("stats_btn"))):
            c = QCheckBox()
            ic_, rest = P._ico_split(text)
            c.setText(rest if ic_ else text)
            if ic_:
                c.setIcon(mat_icon(ic_, P.ICON_COLOR.get(ic_, th["FG"])))
            c.toggled.connect(lambda v, k=k: self._pg_chk(k, v))     # (the PROGRAM output's own boxes, as on its card)
            self.pg_chks.append(c)
            bl.addWidget(c)
            bl.addSpacing(14)
        self.pg_rtmp = self.kbtn("btn_rtmp_out", lambda: self._pg_card() and self._pg_card().rtmp_menu(), "smalltext")
        bl.addWidget(self.pg_rtmp)
        self.pg_rec = self.kbtn("btn_rec", lambda: self._pg_card() and self._pg_card().rec_toggle(), "smalltext")
        bl.addWidget(self.pg_rec)
        bl.addStretch(1)
        pl.addWidget(bot)
        return page

    def _pg_chk(self, k, on):
        o = self._pg_card()
        if o is not None and o.chks[k].isChecked() != on:
            o.chks[k].setChecked(on)

    def _pg_tp_menu(self):
        o = self._pg_card()
        tb = o.tp_btn
        o.tp_btn = self.pg_tp                         # (the menu opens under this button)
        try:
            o.toggle_testpat()
        finally:
            o.tp_btn = tb

    def _pg_tick(self):
        """The PROGRAM output's time, timeline, boxes and buttons follow it (Preview/Program view)."""
        if self.stack.currentIndex() != 2:
            return
        o = self._pg_card()
        if o is None:
            return
        pos, dur = o.eng._pos if o.eng.synth is None and o.eng.cd_item is None else (0.0, 0.0)
        self.pg_tl.set(pos, dur)
        self.pg_time.setText(f"{fmt_t(pos)} / {fmt_t(dur)}")
        self.pg_rem.setText("−" + fmt_t(max(0.0, dur - pos)))
        for k, c in enumerate(self.pg_chks):
            on = o.chks[k].isChecked()
            if c.isChecked() != on:
                c.blockSignals(True)
                c.setChecked(on)
                c.blockSignals(False)
        for b, src in ((self.pg_rec, o.row_btns.get("rec")), (self.pg_rtmp, o.row_btns.get("rtmp"))):
            if src is not None and (b.text() != src.text() or b.styleSheet() != src.styleSheet()):
                b.setText(src.text())
                b.setIcon(src.icon())
                b.setStyleSheet(src.styleSheet())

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
            hr = QHBoxLayout()
            hr.setSpacing(0)
            h = QLabel(f"{o.name.text()}")
            h.setStyleSheet(f"background:{o.color}; color:white; font-weight:bold; padding:1px 6px;")
            h.setToolTip(self.T("pp_small_name_tip"))
            h.setCursor(Qt.PointingHandCursor)
            h.mousePressEvent = lambda _e, o_=o: self._pp_rename_small(o_)
            hr.addWidget(h, 1)
            xb = QPushButton("✕")
            xb.setFixedSize(20, 20)
            xb.setStyleSheet(f"background:{o.color}; color:white; border:none; font-weight:bold;")
            xb.setToolTip(self.T("tip_remove_out"))
            xb.clicked.connect(lambda _c=False, o_=o: self.remove_output(o_))
            hr.addWidget(xb)
            bl.addLayout(hr)
            v = VideoView(o.eng, "")
            v.setFixedSize(160, 90)
            v.setToolTip(self.T("pp_small_tip"))
            bl.addWidget(v)
            box.mouseDoubleClickEvent = lambda _e, n=o.num: self.pg_pick.setCurrentIndex(self.pg_pick.findData(n))
            self.pg_others.addWidget(box)

    def _pp_rename_small(self, o):
        name, ok = QInputDialog.getText(self, self.T("ps_out_name_q"), self.T("ps_out_name_q"), text=o.name.text())
        if ok and name.strip():
            o.name.setText(name.strip()[:40])
            o._renamed()
            self._pp_others()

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
                  self.kbtn("btn_multiview", self.multiview, "accent"), self.co_btn_(self.kbtn("btn_composite", self.open_composite, "accent"))):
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
        """«Pre-listen»: the preview's sound on a device of its own (or off) - the classic menu of the system's audio devices."""
        cur = load_cfg().get("ip_audio_dev") or None
        m = QMenu(self)
        m.addAction(("✓  " if cur is None else "     ") + self.T("ipa_off"), lambda: self.ip_audio_set(None))
        m.addSeparator()
        devs = []
        try:
            devs = [(d.get("name", ""), d.get("description", "") or d.get("name", ""))
                    for d in (self.ip_eng.m.audio_device_list or []) if isinstance(d, dict) and d.get("name")]
        except Exception:
            devs = []
        if not devs:
            m.addAction(self.T("ipa_none")).setEnabled(False)
        for name, desc in devs[:40]:
            m.addAction(("✓  " if cur == name else "     ") + (desc if len(desc) <= 60 else desc[:59] + "…"),
                        lambda n=name: self.ip_audio_set(n))
        b = self.sender() if isinstance(self.sender(), QPushButton) else None
        m.exec(b.mapToGlobal(b.rect().bottomLeft()) if b is not None else QCursor.pos())

    def ip_audio_set(self, dev):
        save_cfg({"ip_audio_dev": dev or ""})
        self.ip_audio_apply()
        self.status(self.T("st_ipa_on" if dev else "st_ipa_off"))

    def ip_audio_apply(self):
        dev = load_cfg().get("ip_audio_dev") or None
        m = self.ip_eng.m
        try:
            if dev:
                m["ao"] = ""
                m.audio_device = dev
                m.aid = "auto"
                m.mute = False
                m.volume = 100
            else:
                m.mute = True
        except Exception as exc:
            P.diag_log(f"qt pre-listen: {exc}")

    def _ip_time_upd(self, pos, dur):
        self.ip_tl.set(pos, dur)
        it = self.__dict__.get("ip_item")
        if it is not None and dur > 0 and getattr(self, "_ip_info_dur", None) != (id(it), round(dur, 1)):
            self._ip_info_dur = (id(it), round(dur, 1))
            QTimer.singleShot(200, lambda: self._ip_info(it) if self.__dict__.get("ip_item") is it else None)

        def f3(s):
            m, s = divmod(max(0.0, s), 60)
            return f"{int(m)}:{s:06.3f}"
        self.ip_time.setText(f"{f3(pos)} / {f3(dur)}")

    def _ip_load(self, r, play=False):
        if not (0 <= r < len(self.items)):
            return
        it = self.items[r]
        self.ip_item = None
        if it.get("is_countdown"):
            self.load_countdown(self.ip_eng, it, 3)
        elif it.get("is_slideshow"):
            self.ip_item = it
            self.ss_attach(self.ip_eng, it)
        elif is_live_item(it):
            self.ip_eng.stop()
        else:
            self.load_media(self.ip_eng, it, "pv", loop=False)
            try:
                self.ip_eng.m.pause = not play
            except Exception:
                pass
        self._ip_info(it)

    def _ip_info(self, it):
        """The selected item's details under its preview (the classic panel): picture / sound / container / duration, or the
        YouTube video's; and its [ In → Out ] part."""
        self.trecho_update(it)
        eng = self.ip_eng
        dur = float(eng._pos[1] or 0)

        def g(name, default=None):
            try:
                v = getattr(eng.m, name)
            except Exception:
                return default
            return default if v is None else v
        lines = [self.item_name(it)]
        if it.get("is_countdown"):
            cd = it.get("cd") or {}
            lines.append("Countdown · " + P.cd_fmt(float(cd.get("total") or 0), float(cd.get("total") or 0)))
            self.info_lbl.setText("\n".join(lines))
            return
        if is_live_item(it):
            self.info_lbl.setText("\n".join(lines))
            return
        if it.get("is_youtube"):
            info = it.get("ytdl_info") or {}
            d_ = info.get("duration") or it.get("dur")
            if d_:
                lines.append(f"{self.T('inf_duration')}: {P.fmt_ms(float(d_))}")
            w, h = info.get("width"), info.get("height")
            if w and h:
                lines.append(f"{self.T('inf_video')}: {w}×{h} (original)")
            up = info.get("uploader") or info.get("channel")
            if up:
                lines.append(f"Canal: {up}")
            mh = re.search(r"height<=(\d+)", it.get("ytdl_format", "best") or "")
            lines.append(f"Qualidade: {mh.group(1) + 'p' if mh else 'best'}")
            lines.append("YouTube stream")
            self.info_lbl.setText("\n".join(lines))
            return
        vp, ap = g("video_params", {}), g("audio_params", {})
        vp = vp if isinstance(vp, dict) else {}
        ap = ap if isinstance(ap, dict) else {}
        w, h = vp.get("w"), vp.get("h")
        fps, vcodec, acodec = g("container_fps"), g("video_format"), g("audio_codec_name")
        sr, ch = ap.get("samplerate"), ap.get("channel-count") or ap.get("channels")
        path = it.get("path") or ""
        try:
            size = P.fmt_size(os.path.getsize(path)) if not path.startswith("http") else "stream"
        except OSError:
            size = "?"
        if w:
            kind = self.T("inf_video") if dur > 0 else self.T("inf_image")
            parts = [vcodec, f"{w}×{h}", f"{fps:g} fps" if fps and dur > 0 else None]
            lines.append(f"{kind}: " + " · ".join(str(x) for x in parts if x))
        else:
            lines.append(self.T("inf_no_video"))
        if acodec:
            parts = [acodec, f"{sr / 1000:g} kHz" if sr else None, self.t("inf_channels", n=ch) if ch else None]
            lines.append(f"{self.T('inf_audio')}: " + " · ".join(str(x) for x in parts if x))
        else:
            lines.append(self.T("inf_no_audio"))
        lines.append(f"{self.T('inf_container')}: {g('file_format', '?')} · {size}")
        if dur > 0:
            lines.append(f"{self.T('inf_duration')}: {P.fmt_ms(dur)}")
        self.info_lbl.setText("\n".join(lines))

    def trecho_update(self, it):
        if not it:
            self.trecho_lbl.setText("")
            return
        tin, tout = float(it.get("in") or 0.0), it.get("out")
        dur = float(self.ip_eng._pos[1] or 0)
        if tin <= 0 and not tout:
            self.trecho_lbl.setText(self.T("tr_whole"))
            return
        end = tout if tout else dur
        extra = self.t("tr_len", d=P.fmt_ms(end - tin)) if end else ""
        self.trecho_lbl.setText(self.t("tr_range", a=P.fmt_ms(tin), b=P.fmt_ms(tout) if tout else self.T("tr_end"), extra=extra))

    def mark_in(self):
        it = self._ip_it()
        if not it:
            return
        t = float(self.ip_eng._pos[0] or 0)
        dur = float(self.ip_eng._pos[1] or 0)
        if t >= (it.get("out") or dur) - P.MIN_GAP:
            self.status(self.T("st_in_before_out"))
            return
        it["in"] = t if t > 0.02 else 0.0
        self.status(self.t("st_in_set", t=P.fmt_ms(it["in"])))
        self.mark_dirty()
        self.refresh_rows()
        self._ip_info(it)

    def mark_out(self):
        it = self._ip_it()
        if not it:
            return
        t = float(self.ip_eng._pos[0] or 0)
        dur = float(self.ip_eng._pos[1] or 0)
        if t <= float(it.get("in") or 0) + P.MIN_GAP:
            self.status(self.T("st_out_after_in"))
            return
        it["out"] = None if t >= dur - 0.02 else round(t, 3)
        self.status(self.t("st_out_set", t=P.fmt_ms(it["out"]) if it["out"] else self.T("st_end_of_file")))
        self.mark_dirty()
        self.refresh_rows()
        self._ip_info(it)

    def clear_marks(self):
        it = self._ip_it()
        if it:
            it["in"], it["out"] = 0.0, None
            self.mark_dirty()
            self.refresh_rows()
            self._ip_info(it)
            self.status(self.T("st_marks_cleared"))

    def toggle_shuffle(self):
        """Shuffle, per output (the classic window): each output on / off, with all its items or only its selected items."""
        d = QDialog(self)
        d.setWindowTitle(self.T("shuf_win_title"))
        g = QGridLayout(d)
        g.setContentsMargins(16, 16, 16, 16)
        hd = QLabel(self.T("shuf_head"))
        hd.setStyleSheet("font-weight:bold; font-size:10pt;")
        g.addWidget(hd, 0, 0, 1, 2)
        g.setRowMinimumHeight(0, 30)
        rows = []
        modes = [("own", self.T("shuf_m_own")), ("selected", self.T("shuf_m_sel"))]
        for r, o in enumerate([o for o in self.outs if o.src is None], start=1):
            c = QCheckBox(o.name.text())
            c.setChecked(o.num in self.shuffle_cfg)
            cb = QComboBox()
            cb.addItems([t for _k, t in modes])
            cb.setCurrentIndex(1 if self.shuffle_cfg.get(o.num) == "selected" else 0)
            cb.setMinimumWidth(250)
            cb.setEnabled(c.isChecked())
            c.toggled.connect(cb.setEnabled)
            g.addWidget(c, r, 0)
            g.addWidget(cb, r, 1)
            rows.append((o.num, c, cb))
        bar = QHBoxLayout()
        bar.addStretch(1)
        bar.addWidget(self.kbtn("btn_apply", d.accept, "accent"))
        bar.addWidget(self.kbtn("btn_close", d.reject))
        g.setRowMinimumHeight(len(rows) + 1, 12)
        g.addLayout(bar, len(rows) + 2, 0, 1, 2)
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
        self.lock_btn.setStyleSheet(f"background:{th['RED']}; color:white;" if self.kb_locked else "")
        self._decorate(self.lock_btn, self.T("btn_lock_kb_on" if self.kb_locked else "btn_lock_kb"), "")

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

    def _sc_dyn(self, act):
        """The function of an item / output shortcut, or None (that item / output does not exist now)."""
        kind, ref, op = act.split(":", 2)
        if kind == "in":
            it = next((x for x in self.items if x.get("uid") == ref and not x.get("is_group")), None)
            if it is None:
                return None
            if op == "play":
                return lambda: self.play_item(it)
            if op == "stop":
                return lambda: [self.stop_output(o) for o in self.outs if o.eng.cur is it]
            if op in ("mute", "loop"):
                col = 1 + next((k for k, c in enumerate(TCOLS) if c[0] == ("mute" if op == "mute" else "rep")), 0)
                return lambda: it in self.items and self._cell_clicked(self.items.index(it), col)
            if op.startswith("pip") and op[3:].isdigit():
                n = int(op[3:])

                def pip():
                    o = self.out_by_num(it.get("output"))
                    if o is None:
                        return
                    if o.eng.pip_items().get(n) is it:
                        self.pip_stop(o, n)
                    else:
                        self.pip_play(o, it, n)
                return pip
            return None
        o = self.out_by_num(int(ref)) if ref.isdigit() else None
        if o is None:
            return None
        return {"onoff": o.on_btn.toggle, "stop": lambda: self.stop_output(o), "mute": o.mute.toggle,
                "ndi": lambda: o.ndi_toggle(), "rec": lambda: o.rec_toggle(), "vcam": lambda: o.vcam_toggle()}.get(op)

    def _sc_fn(self, act):
        if ":" in act:
            return self._sc_dyn(act)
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
        d = ShortcutsDialog._inst
        if d is not None:
            d.raise_()
            d.activateWindow()
            return
        d = ShortcutsDialog._inst = ShortcutsDialog(self)
        d.show()

    def sc_set(self, sc):
        """New shortcuts: kept (the same settings key as the classic interface) and bound."""
        save_cfg({"shortcuts": dict(P.sc_clean(sc))})
        self.bind_shortcuts()

    def pip_settings(self):
        """«PiP Settings»: one window for every output (the output is chosen in it, as the classic interface)."""
        if not [o for o in self.outs if o.src is None]:
            self.status(self.T("ar_no_outputs"))
            return
        d = PipDialog._inst
        if d is not None:
            d.raise_()
            d.activateWindow()
            return
        d = PipDialog._inst = PipDialog(self)
        d.show()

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
        self._menu_act(m, self.T("pl_save"), self.save_show)
        self._menu_act(m, self.T("pl_save_as"), self.ask_save_as)
        m.addSeparator()
        self._menu_act(m, self.T("pl_export"), self.export_show)
        m.exec(self.save_btn.mapToGlobal(self.save_btn.rect().bottomLeft()))

    def _menu_act(self, m, text, fn):
        """A menu entry as the classic interface: its label and the icon its text maps to."""
        th = P.THEMES[self.theme]
        ic, rest = P._ico_split(text)
        label = (rest if ic else text).lstrip("＋ ").strip()
        if not ic:
            ic = P._ico_split(label)[0]
        if ic:
            return m.addAction(mat_icon(ic, P.ICON_COLOR.get(ic, th["FG"]), 16), label, fn)
        return m.addAction(label, fn)

    def _import_menu(self):
        """«Import»: every way of adding an input, in one menu (the classic interface's order)."""
        m = QMenu(self)
        A = lambda key, fn, menu=m: self._menu_act(menu, self.T(key), fn)
        A("mi_video", lambda: self.ask_import("video"))
        A("mi_audio", lambda: self.ask_import("audio"))
        A("mi_image", lambda: self.ask_import("image"))
        th = P.THEMES[self.theme]
        m.addAction(mat_icon("folder_open", P.ICON_COLOR.get("folder_open", th["FG"]), 16),
                    P._ico_split(self.T("btn_add_folder"))[1].lstrip("＋ ").strip(), self.ask_import_folder)
        m.addSeparator()
        A("btn_youtube", lambda: self.add_youtube())
        A("btn_spotify", self.add_spotify)
        A("btn_web", lambda: self.add_web())
        A("btn_stream", self.add_stream)
        A("btn_isf", self.add_isf)
        A("btn_stems", self.add_stems)
        A("btn_gdrive", self.open_gdrive)
        th = P.THEMES[self.theme]
        ic = P._ico_split(self.T("btn_capture"))[0] or "videocam"
        cap = m.addMenu(mat_icon(ic, P.ICON_COLOR.get(ic, th["FG"]), 16), P._ico_split(self.T("btn_capture"))[1])
        A("cap_mi_video", self.add_camera, cap)
        A("cap_mi_audio", self.add_audio_capture, cap)
        A("cap_mi_screen", self.add_screen, cap)
        if not P.IS_MAC:                              # (macOS: no window capture)
            A("cap_mi_window", self.add_window, cap)
        cap.addSeparator()
        A("btn_rtmp", lambda: self.add_rtmp(), cap)
        A("btn_ndi", lambda: self.add_ndi(), cap)
        m.addSeparator()
        A("btn_slideshow", self.add_slideshow)
        A("btn_countdown", self.add_countdown)
        A("btn_teleprompter", self.add_teleprompter)
        m.addSeparator()
        A("btn_vcall_bar", self.open_vcall_room)
        m.exec(self.import_btn.mapToGlobal(self.import_btn.rect().bottomLeft()))

    def _isf_menu(self):
        """«ISF (visual effects)…»: the library of ready-made effects, or a file."""
        from PySide6.QtGui import QCursor
        m = QMenu(self)
        for name in P.ISF_LIBRARY:
            m.addAction(name, lambda n=name: self._add_cap({"kind": "isf", "lib": n, "src": P.ISF_LIBRARY[n],
                                                            "size": "1280x720", "fps": "30"}, n))
        m.addSeparator()
        m.addAction(self.t("add_isf_file"), self.add_isf_file)
        m.exec(QCursor.pos())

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
        AboutDialog(self).exec()

    def _cell_clicked(self, r, c):
        if 0 <= r < len(self.items) and c == 0 and self.wave_eligible(self.items[r]):
            self.wave_toggle(self.items[r])            # (the arrow: the item's waveform under its row)
            return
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
            self.out_cell_menu(it, pos)
        elif cid == "next":                             # the classic menu: none / prev / next / first / last / a list item
            m = QMenu(self)
            self._ctx_next(m, [it])
            m.actions()[0].menu().exec(pos)
        elif cid == "rep":                              # Loop: off / ∞ / N times / between markers
            m = QMenu(self)
            self._ctx_loop(m, it)
            m.actions()[0].menu().exec(pos)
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
            chosen = self._view_items()
            its = chosen if it in chosen else [it]
            m = QMenu(self)
            cur = int(it.get("opacity", 100))
            for v in (100, 90, 80, 75, 70, 60, 50, 40, 30, 25, 20, 10, 0):
                m.addAction(("● " if cur == v else "     ") + f"{v} %", lambda v=v: [self._set_opacity(x, v) for x in its])
            m.addSeparator()
            m.addAction("     " + self.T("loop_other"), lambda: self.opacity_other(its))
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
        self.theme_btn.setToolTip(self.T("opt_theme_light" if dark else "opt_theme_dark"))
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

    def remove_output(self, card, ask=True):
        busy = card.screen_win is not None or card.eng.cur is not None or card.ndi_sender is not None or card.rec is not None
        if ask and busy and QMessageBox.question(self, self.T("dlg_remove_out"), self.t("ask_remove_out", name=card.name.text())) \
                != QMessageBox.StandardButton.Yes:
            return
        if card.rec is not None and QMessageBox.question(self, P._ico_split(self.T("btn_rec"))[1],
                                                         self.T("rec_ask_stop").format(name=card.name.text())) \
                != QMessageBox.StandardButton.Yes:
            return
        for o in [o for o in self.outs if o.src is card]:   # (its splits go with it)
            self.remove_output(o, ask=False)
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
        QTimer.singleShot(120, self._fit_out_area)

    def showEvent(self, e):
        super().showEvent(e)
        QTimer.singleShot(400, self._fit_out_area)

    def resizeEvent(self, e):
        super().resizeEvent(e)
        QTimer.singleShot(150, self._fit_out_area)

    def _fit_out_area(self):
        """The outputs area grows (once laid out) when an output does not fit in it, leaving the list at least 420 px - as the
        classic interface (an output is never cut on the right)."""
        if not self.out_panel.isVisible():
            return
        sz = self.hsplit.sizes()
        W = sum(sz)
        if W < 50 or len(sz) < 2:
            return
        need = max(P.OUT_PANEL_W, self.out_box.sizeHint().width()) + self.out_scroll.verticalScrollBar().sizeHint().width() + 20
        if sz[1] < need - 4:
            left = max(420, W - need)
            self.hsplit.setSizes([left, W - left] + ([0] * (len(sz) - 2)))

    def eventFilter(self, obj, ev):
        if ev.type() == ev.Type.Resize and getattr(self, "ly_scroll", None) is not None and obj is self.ly_scroll.viewport():
            for g in getattr(self, "ly_grids", []):
                g.sync()
        if ev.type() == ev.Type.Resize and getattr(self, "table", None) is not None and obj is self.table.viewport():
            QTimer.singleShot(0, self.wave_layout)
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
        texts = [p_[6:] for p_ in paths if p_.startswith("\0text:")]
        if texts:
            self.handle_drop_text(" ".join(texts))
            return
        docs = [p_ for p_ in paths if os.path.isfile(p_) and os.path.splitext(p_)[1].lower() in P.TP_DOC_EXT]
        for d_ in docs:                                 # text documents: one teleprompter each
            self.teleprompter_from_doc(d_, open_win=len(docs) == 1)
        paths = [p_ for p_ in paths if p_ not in docs]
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

    def ask_import(self, kind=None):
        """kind: None = any media, "video", "audio" or "image" (the Import menu splits them)."""
        exts = {"video": P.VIDEO_EXT, "audio": P.AUDIO_EXT, "image": P.IMAGE_EXT | {".gif"}}.get(kind, P.MEDIA_EXT)
        first = {"video": "ft_video", "audio": "ft_audio", "image": "ft_imgs"}.get(kind, "ft_media")
        title = {"video": "dlg_add_video", "audio": "dlg_add_audio", "image": "dlg_add_image"}.get(kind, "dlg_add_files")
        flt = f"{self.T(first)} ({' '.join('*' + e for e in sorted(exts))});;{self.T('ft_all')} (*.*)"
        files, _ = QFileDialog.getOpenFileNames(self, self.T(title), "", flt)
        if files:
            self.add_files(files)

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
            c0 = QTableWidgetItem(("⌄" if it["id"] in self.__dict__.get("_wf_open", ()) else "›") if self.wave_eligible(it) else "")
            c0.setIcon(icon if thumbs else mat_icon(kind_ic[0], P.ICON_COLOR.get(kind_ic[0], th["FG"]), 22))
            self.table.setItem(r, 0, c0)
            nx = it.get("next", "none")
            nx_txt = self.T("nx_" + nx) if nx in ("none", "next", "prev", "first", "last", "ytnext") else \
                next((f"→ {k + 1}" for k, x in enumerate(self.items) if x.get("id") == nx), self.T("nx_none"))
            vals = {
                "pos": str(r + 1),
                "nome": ("⚠ " if missing else "") + (("▤ " if (it.get("cd") or {}).get("tp") is not None else "⏱ ") if it.get("is_countdown") else "") + name,
                "out": f"{names.get(int(it.get('output') or 0), 'Output ' + str(it.get('output')))} ▾",
                "pips": "   ".join(("●" if any(o_.eng.pip_items().get(n) is it for o_ in self.outs) else "") + str(n)
                                   for n in range(1, 5)),
                "next": nx_txt + " ▾",
                "rep": ((box(True) + (f" {int(it.get('rep_n') or 0)}×" if P.loop_finite(it) else " ∞")) if it.get("repeat")
                        else box(False)) + (" ◆" if P.mkloop_times(it) else "") + " ▾",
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
        base_h = self.table.verticalHeader().defaultSectionSize()
        for r, it in enumerate(self.items):              # (rows with their waveform open are taller: the strip goes under the text)
            if it["id"] not in self.__dict__.get("_wf_open", ()):
                if self.table.rowHeight(r) != base_h:
                    self.table.setRowHeight(r, base_h)
            else:
                for c in range(self.table.columnCount()):
                    cell = self.table.item(r, c)
                    if cell is not None:
                        cell.setTextAlignment((cell.textAlignment() & ~Qt.AlignVertical_Mask) | Qt.AlignTop)
        QTimer.singleShot(0, self.wave_layout)
        if MultiviewEditor._inst is not None:
            MultiviewEditor._inst.fill()
        if self.mv_live is not None:
            self.mv_live.place()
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
        if self.vc_cue(it, out, lambda: self.play_item(it, out)):
            return                                       # (a participant not on air yet: «on air in 3 - 2 - 1» first)
        if it.get("is_group"):                          # (a header plays its first item)
            it = next((x for x in self.items if x.get("group") == it["id"]), None)
            if it is None:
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
            self.load_countdown(eng, it, 0)
            if cd.get("tp") is not None:
                QTimer.singleShot(0, lambda: self.tp_start(it))
        elif it.get("is_capture") and P.cap_is_direct(it):
            url, opts = P.cap_direct_load(it["cap"])
            eng.cur = it
            eng.play(url, opts=opts)
        elif it.get("is_slideshow"):
            eng.cur = it
            self.ss_attach(eng, it)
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
            self.load_media(eng, it, "out", loop=loop, keep=bool(it.get("fl")), paused=bool(it.get("f1")))
        eng.aspect = it.get("aspect") or "fit"
        self.apply_item_xf(eng, None if it.get("is_countdown") else it)
        try:
            eng.m.mute = bool(it.get("mute") or o.mute.isChecked())
        except Exception:
            pass
        eng.opacity = 0.0 if fi > 0 else 1.0
        eng.fade(fi, 1.0)
        name = self.item_name(it)
        o.title.setText(name)
        self.status(self.t("st_playing", out=o.name.text(), name=name))
        QTimer.singleShot(3000, lambda: self.gpu_check_hw(o) if o.eng.cur is it else None)
        if it.get("is_youtube"):
            self.deno_check()
            if it.get("next") == "ytnext":
                self.yt_queue_suggested(it)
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

    def load_countdown(self, eng, it, slot=0):
        cd = it.setdefault("cd", P.cd_default())
        if cd.get("tp") is None and P.cda_scene(cd) is not None:                 # a scene of the Countdown Arena plugin: rendered by CdaSource
            eng._end_cd()
            self._live_on(eng, it, slot)
        else:
            eng.start_countdown(it, self.T)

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
            if it.get("is_slideshow"):
                if ls.state == "live":
                    eng._ss_shown = None
                    if P.ss_clean_cfg(it.get("ss")).get("autostart", True) and eng is not self.pv_eng:
                        ls.go()
                    self._ss_show_first(eng, it, ls)
                elif ls.state == "error":
                    eng.start_synth(lambda m=self.t("feed_error") + (f" — {ls.error}" if ls.error else ""), n=self.item_name(it):
                                    waiting_picture(m, n), fps=1)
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
        pp["xf"] = P.pip_xf(c)
        pe = pp["eng"]
        pp["item"] = it
        pe.cur = it
        if it.get("is_countdown"):
            self.load_countdown(pe, it, 1)
        elif it.get("is_capture") and P.cap_is_direct(it):
            url, opts = P.cap_direct_load(it["cap"])
            pe.play(url, opts=opts)
        elif it.get("is_slideshow"):
            self.ss_attach(pe, it)
        elif is_live_item(it):
            self._live_on(pe, it, 1)
        else:
            self.load_media(pe, it, "pv", loop=True)
        pe.set_volume(o.vol.value())
        self.apply_item_xf(pe, None if it.get("is_countdown") else it)
        try:
            pe.m.mute = bool(o.mute.isChecked() or it.get("mute") or c.get("mute"))
            pe.m.audio_device = o.audio_dev
        except Exception:
            pass
        fi = float(c.get("fade_in", 0.0) or 0.0)       # (the PiP's own fade in / out, as the classic interface)
        if fi > 0:
            pe.opacity = 0.0
            pe.fade(fi, 1.0)
        else:
            pe.opacity = 1.0
        o.eng._refresh()
        self.refresh_rows()
        QTimer.singleShot(1500, self._feeds_gc)

    def pip_stop(self, o, n, fade=True):
        pp = o.eng.pips.get(n)
        fo = float(o.pip_cfg[n - 1].get("fade_out", 0.0) or 0.0) if fade else 0.0
        if pp is not None and pp["item"] is not None and fo > 0:
            def done():
                o.eng.pip_stop(n)
                self.refresh_rows()
            pp["eng"].fade(fo, 0.0, then=done)
        else:
            o.eng.pip_stop(n)
        self.refresh_rows()
        QTimer.singleShot(800 + int(fo * 1000), self._feeds_gc)

    def _pip_close_main(self, card):
        """«Close the PiP when the output's file stops»."""
        for n, it in list(card.eng.pip_items().items()):
            if card.pip_cfg[n - 1].get("close_main"):
                self.pip_stop(card, n)

    def _feeds_gc(self):
        keep = {o.eng.cur.get("id") for o in self.outs if o.eng.cur is not None}
        for o in self.outs:
            keep |= {it.get("id") for it in o.eng.pip_items().values()}
        if self.stack.currentIndex() == 2 and self.pv_item is not None:
            keep.add(self.pv_item.get("id"))
        if getattr(self, "ip_item", None) is not None:
            keep.add(self.ip_item.get("id"))
        keep |= {it.get("id") for it in self.items if (it.get("cap") or {}).get("kind") in ("web", "spotify")}   # (a web page / call keeps running)
        keep |= self.mv_input_ids() | set(IsfPanel._open)
        keep |= {i for i in self.feeds.ls if str(i).startswith("_")}       # (the windows' own previews: capture, NDI)
        self.feeds.gc(keep)

    def stop_output(self, card):
        self._pip_close_main(card)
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
        cd = P.cd_default()
        n = 1 + sum(1 for x in self.items if x.get("is_countdown") and (x.get("cd") or {}).get("tp") is None)
        it = self._new_item("", name=f"Countdown {n}", is_countdown=True, cd=cd, repeat=False)
        it["path"] = "countdown://" + it["id"]
        self.items.append(it)
        self.sel = len(self.items) - 1
        self.mark_dirty()
        self.refresh_rows()
        self.open_cd_panel(it)

    def cd_control(self, it, action, secs=None):
        """The countdown window's buttons (the same rules as the classic interface)."""
        cd, now = it["cd"], time.monotonic()
        was_done = P.cd_value(cd, now)[1]
        if action == "start":
            if was_done and cd["mode"] == "down" and not cd.get("negative") and not cd["running"]:
                cd["acc"] = 0.0
            if not cd["running"]:
                cd["running"], cd["t0"] = True, now
        elif action == "pause":
            cd["acc"], cd["running"] = P.cd_elapsed(cd, now), False
        elif action == "reset":
            cd["acc"], cd["running"] = 0.0, False
        elif action == "total":
            cd["total"] = max(1.0, min(359999.0, float(secs)))
        elif action == "shift":
            cd["total"] = max(1.0, min(359999.0, cd["total"] + secs))
        cd["_done"] = P.cd_value(cd, time.monotonic())[1]          # (the sound fires only when zero is crossed from now on)
        self._cd_prev[it["id"]] = cd["_done"]
        if was_done != cd["_done"] and P.cd_end_media(cd):
            self.cd_reopen(it)
        self.mark_dirty()
        self.refresh_rows()

    def open_cd_panel(self, it):
        w = self.cd_wins.get(it.get("id"))
        if w is not None:
            w.raise_()
            w.activateWindow()
            return
        w = CountdownWindow(self, it)
        self.cd_wins[it["id"]] = w
        w.show()

    def cd_reopen(self, it):
        """Background / end media changed: load again whatever shows this countdown."""
        for c in self.outs:
            if c.eng.cur is it:
                self.load_countdown(c.eng, it, 0)
        if self.pv_item is it:
            self.load_countdown(self.pv_eng, it, 2)
        if self.ip_eng.cd_item is it:
            self.load_countdown(self.ip_eng, it, 3)

    def io_tick_start(self):
        if getattr(self, "_io_tm", None) is None:
            self._io_tm = QTimer(self)
            self._io_tm.timeout.connect(self._io_tick)
        if not self._io_tm.isActive():
            self._io_tm.start(200)

    def _io_tick(self):
        """Every 0.2 s while an output streams, sends ST 2110 or runs its LTC (or waits for auto play): the stream buttons, dead
        streams / senders said, the sound followers fed, the timecode's clock (Σ) updated."""
        busy = False
        T = self.T
        for o in list(self.outs):
            for k in range(P.RTMP_TABS):
                st = o.rtmps[k]
                if st is None:
                    continue
                if st.state == "error":
                    nm = o.rtmp_cfgs[k].get("name") or f"RTMP {k + 1}"
                    self.status(T("rt_err").format(name=f"{o.name.text()} · {nm}", err=(T("rt_err_size") if st.error == "size" else st.error)))
                    o.rtmps[k] = None
                    o.tap.use(f"rtmp{k}", False)
                elif st.state in ("starting", "live"):
                    busy = True
            o.rtmp_ui()
            snd = o._st
            if snd is not None:
                busy = True
                try:
                    snd.audio.update(o.rec_audio_spec())
                    if snd._stop.is_set() or (snd.enc is not None and snd.enc.poll() is not None):
                        err = snd.err or " | ".join(getattr(snd, "_errs", [])) or "ffmpeg"
                        o.st_stop()
                        P.diag_log(f"st2110 {o.name.text()}: failed: {err}")
                        self.status(T("st_err").format(name=o.name.text(), err=err[:160]))
                except Exception:
                    pass
            if o._tc is not None or (o.tc_cfg or {}).get("auto"):
                busy = True
                o.tc_clock_update()
        if not busy:
            self._io_tm.stop()

    def _vu_tick(self):
        for o in self.outs:
            if o.src is None:
                o.vu_tick()

    def _aud_tick(self):
        """Every 0.5 s: the filters follow the item each output plays; VST chains built / the PortAudio engine taken or left."""
        for o in self.outs:
            if o.src is not None:
                continue
            try:
                o.fx_sync()
                o.vst_tick()
            except Exception as exc:
                P.diag_log(f"qt audio tick {o.name.text()}: {exc}")

    def _ss_safe(self):
        try:
            self.ss_tick()
        except Exception:
            import traceback
            msg = traceback.format_exc()
            seen = self.__dict__.setdefault("_tick_errs", set())
            if msg not in seen and len(seen) < 20:
                seen.add(msg)
                P.diag_log("ERROR in the slideshow driver (qt):\n" + msg)

    def _trg_safe(self):
        try:
            self.trg_tick()
        except Exception:
            import traceback
            msg = traceback.format_exc()
            seen = self.__dict__.setdefault("_tick_errs", set())
            if msg not in seen and len(seen) < 20:
                seen.add(msg)
                P.diag_log("ERROR in the triggers (qt):\n" + msg)

    def fx_changed(self):
        """Audio Options › Effects: a volume / EQ / AGC moved -> every output follows (throttled)."""
        if getattr(self, "_fx_job", None) is None:
            self._fx_job = QTimer(self)
            self._fx_job.setSingleShot(True)
            self._fx_job.timeout.connect(lambda: [o.fx_sync() for o in self.outs if o.src is None])
        self._fx_job.start(120)
        self.mark_dirty()

    def rec_tick_start(self):
        if getattr(self, "_rec_tm", None) is None:
            self._rec_tm = QTimer(self)
            self._rec_tm.timeout.connect(self._rec_tick)
        if not self._rec_tm.isActive():
            self._rec_tm.start(300)

    def _rec_tick(self):
        """Every 0.3 s while something records: what each output plays goes to its recorder; the REC buttons count the time."""
        busy = False
        for o in list(self.outs):
            r = o.rec
            if r is None:
                continue
            busy = True
            try:
                r.audio.update(o.rec_audio_spec())
                if r.err and r._stop.is_set():
                    err = r.err
                    o.rec_stop(ask=False)
                    QMessageBox.critical(self, P._ico_split(self.T("btn_rec"))[1], self.T("rec_failed").format(err=err))
                    continue
                o._rec_label()
            except Exception as exc:
                P.diag_log(f"qt rec tick: {exc}")
        if not busy:
            self._rec_tm.stop()

    def _cd_audio_player(self):
        if self._cd_audio is None:
            try:
                self._cd_audio = P.new_mpv(vo="null", vid="no")
            except Exception as exc:
                P.diag_log(f"qt countdown audio: {exc}")
        return self._cd_audio

    def cd_test_audio(self, path):
        if path and os.path.isfile(path) and self._cd_audio_player() is not None:
            try:
                self._cd_audio.loop_file = "no"
                self._cd_audio.play(path)
            except Exception as exc:
                P.diag_log(f"qt countdown audio: {exc}")

    def cd_stop_audio(self):
        for m in (self._cd_audio, self._cd_run):
            if m is not None:
                try:
                    m.command("stop")
                except Exception:
                    pass
        self._cd_run_path = None

    def _cd_watch(self):
        """Countdowns on air: the sound at zero, the end video / logo, the sound while it runs (as the classic interface)."""
        now = time.monotonic()
        shown = {id(c.eng.cur): c.eng.cur for c in self.outs if c.eng.cur is not None and c.eng.cur.get("is_countdown")}
        run_path = None
        for it in shown.values():
            cd = it.get("cd") or {}
            left, done = P.cd_value(cd, now)
            prev = self._cd_prev.get(it["id"])
            self._cd_prev[it["id"]] = done
            if prev is False and done:
                if cd.get("audio") and os.path.isfile(cd["audio"]) and self._cd_audio_player() is not None:
                    try:
                        self._cd_audio.mute = bool(it.get("mute") or self.acts["mute_all"].isChecked())
                        self._cd_audio.loop_file = "no"
                        self._cd_audio.play(cd["audio"])
                    except Exception as exc:
                        P.diag_log(f"qt countdown audio: {exc}")
                if P.cd_end_media(cd):
                    self.cd_reopen(it)
            if cd.get("running") and not done and cd.get("audio_run") and os.path.isfile(cd["audio_run"]):
                run_path = cd["audio_run"]
        if run_path != self._cd_run_path:
            self._cd_run_path = run_path
            try:
                if run_path:
                    if self._cd_run is None:
                        self._cd_run = P.new_mpv(vo="null", vid="no")
                    self._cd_run.loop_file = "inf"
                    self._cd_run.play(run_path)
                elif self._cd_run is not None:
                    self._cd_run.command("stop")
            except Exception as exc:
                P.diag_log(f"qt countdown run audio: {exc}")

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
        from PySide6.QtWidgets import QSizePolicy
        for i in range(self.stack.count()):               # (a hidden page never sets the list's minimum width)
            pol = QSizePolicy.Preferred if i == page else QSizePolicy.Ignored
            self.stack.widget(i).setSizePolicy(pol, pol)
        self.stack.updateGeometry()
        QTimer.singleShot(150, self._fit_out_area)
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
            self.load_countdown(self.pv_eng, it, 2)
        elif it.get("is_capture") and P.cap_is_direct(it):
            self.pv_eng.start_synth(lambda n=self.item_name(it): waiting_picture(self.t("pv_device"), n), fps=1)
        elif it.get("is_slideshow"):
            self.ss_attach(self.pv_eng, it)
        elif is_live_item(it):
            self._live_on(self.pv_eng, it, 2)
        else:
            self.load_media(self.pv_eng, it, "pv", loop=True)
        self.apply_item_xf(self.pv_eng, None if it.get("is_countdown") else it)
        QTimer.singleShot(1500, self._feeds_gc)

    def take(self):
        if 0 <= self.sel < len(self.items):
            self.play_item(self.items[self.sel])

    def rename(self, r):
        if not (0 <= r < len(self.items)):
            return
        it = self.items[r]
        name, ok = QInputDialog.getText(self, self.T("ctx_rename"), self.T("ask_new_name"), text=self.item_name(it))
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
            self._pip_close_main(card)
            card.stopped()
            self.refresh_rows()
            return
        ms = int(cur.get("ms") or 0)

        def go(target=nxt):
            elsewhere = self.out_by_num(target.get("output")) is not card
            self.play_item(target)
            if elsewhere:
                card.eng.stop()
                self._pip_close_main(card)
                card.stopped()
                self.refresh_rows()
        if ms > 0:                                      # the item's pause before the next one (black meanwhile)
            card.eng.stop()
            self._pip_close_main(card)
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
        if mode == "ytnext":                            # (the suggested video, added to the list while this one played)
            return self.item_by_id(item.get("_yt_next_id")) if item.get("_yt_next_id") else None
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

    def add_stream(self, *_a, initial=""):
        url, ok = QInputDialog.getText(self, P._ico_split(self.T("btn_stream"))[1], self.T("stream_ask"), text=initial)
        if ok and url.strip():
            u = url.strip()
            if not P.is_stream_url(u):
                P.STREAM_EXTRA.add(u)
            self._add_cap({"kind": "stream", "url": u})
            self.status(self.T("stream_added"))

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
                 "select_next", "select_prev", "seek", "loop", "countdown", "action", "pip", "ndi", "rec", "vcam",
                 "vc_talk", "vc_mute", "vc_list", "vc_back", "vc_group", "vc_group_item", "vc_op_mic", "vc_op_cam", "vc_video",
                 "vc_rename", "vc_room"}
        if cmd not in known:
            return False, f"unknown command (use: {', '.join(sorted(known))})"
        if cmd == "action" and q.get("name") not in P.SC_ACTIONS:
            return False, f"unknown action (use: {', '.join(P.SC_ACTIONS)})"
        if cmd == "pip" and str(q.get("pip") or "") not in ("1", "2", "3", "4"):
            return False, "pip must be 1, 2, 3 or 4"
        if cmd in ("play", "select", "countdown", "loop") and (q.get("item") not in (None, "") or q.get("name")) \
                and self._api_item(q) is None:
            return False, "no such item (item = number in the list, name = its name or the start of it)"
        if q.get("output") not in (None, "", "0", "all") and cmd not in ("blackout", "select", "select_next", "select_prev",
                                                                           "countdown", "go", "action") \
                and not cmd.startswith("vc_"):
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
        if cmd == "action":
            fn = self._sc_fn(q.get("name"))
            if fn is not None:
                fn()
            return
        if cmd.startswith("vc_"):
            self.api_vc_do(cmd, q, state)
            return
        if cmd == "pip" and o is not None:
            pn = int(num("pip"))
            on = pn in o.eng.pip_items()
            if state(on) == on:
                return
            if on:
                self.pip_stop(o, pn)
                return
            k = self._api_item(q) if (q.get("item") not in (None, "") or q.get("name")) else self.sel
            if k is not None and 0 <= k < len(self.items) and not self.items[k].get("is_group"):
                self.pip_play(o, self.items[k], pn)
            return
        if cmd in ("ndi", "vcam", "rec") and o is not None:
            if cmd == "ndi":
                on = o.ndi_sender is not None
                if state(on) != on:
                    o.ndi_toggle(not on)
            elif cmd == "vcam":
                on = o.vcam is not None
                if state(on) != on:
                    o.vcam_toggle(not on)
            else:
                on = o.rec is not None
                if state(on) != on:
                    if on:
                        o.rec_stop(ask=False)
                    else:
                        err = o.rec_start(P.rec_settings_clean(load_cfg().get("rec")))
                        if err:
                            P.diag_log(f"qt api: record {o.name.text()} failed ({err})")
            return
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
                             "volume": o.vol.value(), "mute": o.mute.isChecked(), "rec": o.rec is not None,
                             "rec_time": int(o.rec.elapsed()) if o.rec is not None else 0, "ndi": o.ndi_sender is not None,
                             "engine": "dual", "vu": [round(float(x), 3) for x in o.vol.lv[:2]], "vcam": o.vcam is not None,
                             "pips": {str(k): next((j + 1 for j, x in enumerate(self.items) if x is pit), 0)
                                      for k, pit in o.eng.pip_items().items()},
                             "pct": round(100.0 * pos / dur, 1) if dur > 0 else 0.0,
                             "repeat": bool(it.get("repeat")) if it else False, "kind": self._api_kind(it) if it else "",
                             "sigma": ""})
            self._api_state = {
                "app": "Multi-Monitor Player", "version": P.APP_BUILD, "release": P.APP_VERSION, "outputs": outs,
                "items": [{"index": k + 1, "name": self.item_name(it), "group": False, "output": it.get("output"),
                           "kind": self._api_kind(it), "repeat": bool(it.get("repeat")), "pip": 0,
                           "on_air": any(o.eng.cur is it for o in self.outs),
                           "cd": self._api_cd(it) if it.get("is_countdown") else None} for k, it in enumerate(self.items)],
                "vc": self.api_vc(),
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

    def _ask_keep(self, closing=False):
        if not self.dirty:
            return True
        name = os.path.splitext(os.path.basename(self.show_path))[0] if self.show_path else self.T("show_untitled")
        r = QMessageBox.question(self, self.T("close_save_title") if closing else self.t("title"),
                                 self.t("close_save_q", name=name) if closing else self.t("ask_save"),
                                 QMessageBox.Save | QMessageBox.Discard | QMessageBox.Cancel)
        if r == QMessageBox.Cancel:
            return False
        if r == QMessageBox.Save:
            return self.save_show()
        return True

    def ask_open(self):
        if not self._ask_keep():
            return
        f, _ = QFileDialog.getOpenFileName(self, self.t("open"), os.path.dirname(self.show_path or ""), f"{self.t('shows')} (*.mmp *.mmpz *.json)")
        if f:
            self.open_show(f)

    def export_show(self):
        """«Export show and media»: the show and every local file it uses in one .mmpz (a zip), as the classic interface."""
        import zipfile
        from PySide6.QtWidgets import QProgressDialog
        stem = os.path.splitext(os.path.basename(self.show_path))[0] if self.show_path else "show"
        d0 = os.path.dirname(self.show_path) if self.show_path else ""
        dest, _ = QFileDialog.getSaveFileName(self, self.T("ex_title"), os.path.join(d0, stem + P.PKG_EXT),
                                              f"{self.T('ex_title')} (*{P.PKG_EXT});;{self.T('ft_all')} (*.*)")
        if not dest:
            return
        if not dest.lower().endswith(P.PKG_EXT):
            dest += P.PKG_EXT
        data = self._show_data()
        files, names, missing = {}, set(), []

        def media_name(src):
            b = re.sub(r"[^\w.\- ()\[\]]", "_", os.path.basename(src)) or "file"
            stem_, ext = os.path.splitext(b)
            n, cand = 1, b
            while cand.lower() in names:
                n += 1
                cand = f"{stem_} ({n}){ext}"
            names.add(cand.lower())
            return cand

        def walk(v, key=""):
            if isinstance(v, dict):
                return {k: walk(x, k) for k, x in v.items()}
            if isinstance(v, list):
                return [walk(x, key) for x in v]
            if isinstance(v, str) and len(v) > 3 and key != "rel" and not re.match(r"^[a-z][a-z0-9+.-]*://", v, re.I):
                if (os.path.isabs(v) or re.match(r"^[A-Za-z]:[\\/]", v)) and os.path.splitext(v)[1]:
                    if os.path.isfile(v):
                        k_ = os.path.normcase(os.path.abspath(v))
                        if k_ not in files:
                            files[k_] = (v, media_name(v))
                        return "@media/" + files[k_][1]
                    if key == "path" and v not in missing:
                        missing.append(v)
            return v
        pkg = walk(data)
        for it in pkg.get("items", []):
            if isinstance(it.get("path"), str) and it["path"].startswith("@media/"):
                it["rel"] = None
        total = sum(os.path.getsize(src) for src, _n in files.values() if os.path.exists(src))
        prog = QProgressDialog("", None, 0, 1000, self)
        prog.setWindowTitle(self.T("ex_title"))
        prog.setMinimumWidth(460)
        prog.setMinimumDuration(0)
        prog.show()
        st = {"done": 0, "err": None, "end": False, "lbl": ""}

        def work():
            tmp = dest + ".part"
            try:
                with zipfile.ZipFile(tmp, "w", allowZip64=True) as z:
                    z.writestr("show" + P.PL_EXT, json.dumps(pkg, indent=2, ensure_ascii=False), compress_type=zipfile.ZIP_DEFLATED)
                    for k, (src, name) in enumerate(files.values(), 1):
                        st["lbl"] = self.T("ex_prog").format(name=name, k=k, n=len(files))
                        zi = zipfile.ZipInfo.from_file(src, "media/" + name)
                        zi.compress_type = zipfile.ZIP_STORED
                        with open(src, "rb") as fi, z.open(zi, "w", force_zip64=True) as fo:
                            while True:
                                b = fi.read(1 << 20)
                                if not b:
                                    break
                                fo.write(b)
                                st["done"] += len(b)
                os.replace(tmp, dest)
            except Exception as exc:
                st["err"] = exc
                try:
                    os.remove(tmp)
                except OSError:
                    pass
            st["end"] = True
        threading.Thread(target=work, daemon=True, name="export-show").start()
        tm = QTimer(self)

        def poll():
            prog.setLabelText(st["lbl"])
            prog.setValue(int(1000 * st["done"] / max(1, total)))
            if not st["end"]:
                return
            tm.stop()
            prog.close()
            if st["err"] is not None:
                QMessageBox.critical(self, self.T("ex_title"), self.T("ex_err").format(err=st["err"]))
                return
            P.diag_log(f"show exported with its media: {dest} ({len(files)} files, {total / 1e6:.1f} MB)")
            msg = self.T("ex_done").format(path=dest, n=len(files), mb=f"{total / 1e6:.1f}",
                                           folder=os.path.splitext(os.path.basename(dest))[0])
            if any(it.get("is_youtube") or it.get("is_rtmp") for it in self.items):
                msg += "\n\n" + self.T("ex_web")
            if missing:
                msg += "\n\n" + self.T("ex_missing").format(list="\n".join(missing[:10]))
            QMessageBox.information(self, self.T("ex_title"), msg)
        tm.timeout.connect(poll)
        tm.start(150)

    def _open_package(self, path):
        """A .mmpz (show + media): extracted to the folder «<name>» next to it, the paths pointed there, then opened."""
        import zipfile
        import shutil
        folder = os.path.join(os.path.dirname(os.path.abspath(path)), os.path.splitext(os.path.basename(path))[0])
        try:
            os.makedirs(folder, exist_ok=True)
            probe = os.path.join(folder, ".write_test")
            open(probe, "w").close()
            os.remove(probe)
        except OSError:
            d = QFileDialog.getExistingDirectory(self, self.T("ex_unpack"))
            if not d:
                return None
            folder = os.path.join(d, os.path.splitext(os.path.basename(path))[0])
        self.status(self.T("ex_unpack"))
        QApplication.processEvents()
        try:
            with zipfile.ZipFile(path) as z:
                show = None
                for zi in z.infolist():
                    name = zi.filename.replace("\\", "/")
                    if name.startswith("/") or ".." in name.split("/"):
                        continue
                    if name.lower().endswith(P.PL_EXT) and "/" not in name:
                        show = json.loads(z.read(zi).decode("utf-8"))
                        continue
                    if not name.startswith("media/") or name.endswith("/"):
                        continue
                    out = os.path.join(folder, *name.split("/"))
                    if os.path.exists(out) and os.path.getsize(out) == zi.file_size:
                        continue
                    os.makedirs(os.path.dirname(out), exist_ok=True)
                    with z.open(zi) as fi, open(out + ".part", "wb") as fo:
                        shutil.copyfileobj(fi, fo, 1 << 20)
                    os.replace(out + ".part", out)
            if not isinstance(show, dict):
                raise ValueError(self.T("pl_invalid"))
        except Exception as exc:
            QMessageBox.critical(self, self.T("ex_title"), self.T("ex_unpack_err").format(err=exc))
            return None
        media = os.path.join(folder, "media")

        def walk(v):
            if isinstance(v, dict):
                return {k: walk(x) for k, x in v.items()}
            if isinstance(v, list):
                return [walk(x) for x in v]
            if isinstance(v, str) and v.startswith("@media/"):
                return os.path.join(media, v[len("@media/"):])
            return v
        dest = os.path.join(folder, os.path.splitext(os.path.basename(path))[0] + P.PL_EXT)
        with open(dest, "w", encoding="utf-8") as fh:
            json.dump(walk(show), fh, indent=2, ensure_ascii=False)
        return dest

    def open_show(self, path):
        import zipfile
        if os.path.splitext(path)[1].lower() == P.PKG_EXT or (os.path.isfile(path) and zipfile.is_zipfile(path)):
            path = self._open_package(path)
            if not path:
                return
        try:
            with open(path, encoding="utf-8") as fh:
                d = json.load(fh)
        except Exception as exc:
            QMessageBox.warning(self, self.t("title"), str(exc))
            return
        self.load_data(d, path)
        save_cfg({"qt_last_show": path})
        self.status(self.t("st_opened", f=os.path.basename(path)))

    def load_data(self, d, path):
        """A show (its data) into the app: outputs, items, groups, layers, presets, triggers. path None: received (sync)."""
        for o in list(self.outs):
            o.close_()
            o.setParent(None)
        self.outs = []
        self._raw = d
        st_ = d.get("settings") if isinstance(d.get("settings"), dict) else {}
        self.eq_master = P.eq_clean(st_.get("eq_master")) or None
        self.agc_master = P.agc_level(st_.get("agc_master")) or False
        self.trg_list()[:] = P.trg_list_clean(d.get("triggers"))        # (in place: an open Automations window keeps it)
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
        self.co_close()
        self.co.load(d.get("composite"), self.items)
        self.mv_load(d.get("multiview"))
        if CompositeDialog._inst is not None:
            CompositeDialog._inst.close()
        self.bind_shortcuts()                         # (the shortcuts of the items / outputs of this show)
        if path is not None:
            self.show_path = path
        self.dirty = False
        self._src_n = -1
        self.refresh_rows()
        self._title()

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

    def _show_data(self):
        base = dict(getattr(self, "_raw", None) or {})
        base.update({"app": P.APP_ID, "version": 4})        # (the classic interface's show format)
        st_ = dict(base.get("settings") or {})
        st_.update({"eq_master": P.eq_clean(self.eq_master), "agc_master": P.agc_level(self.agc_master) or False})
        base["settings"] = st_
        base["triggers"] = [{k: v for k, v in t.items() if not k.startswith("_")} for t in self.trg_list()]
        if self.co.tiles or any(s_["on"] for s_ in self.co.scr) or "composite" in base:
            base["composite"] = self.co.to_data(self.items)
        outs = []
        for o in self.outs:
            outs.append(o.spec_out())
        base["outputs"] = outs
        pos = {it["id"]: k + 1 for k, it in enumerate(self.items)}
        base["items"] = [item_to_raw(it, pos) for it in self.items]
        base["multiview"] = self.mv_data()
        base["layers"] = ly_to_file(self.ly_data, pos)
        base["presets"] = ps_to_file(self.presets, pos)
        return base

    def _write(self, path):
        base = self._show_data()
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
        self.api_indicator()
        self._web_indicator()

    def closeEvent(self, e):
        if not self._ask_keep(closing=True):
            e.ignore()
            return
        self.mv_stop()
        self.web_stop()
        self.sync_stop(quiet=True)
        self.co_close()
        self.vc_close()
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
    try:
        P._dup_start_guard()
    except Exception:
        pass
    P.setup_diagnostics()
    P.diag_log("qt: interface start")
    w = MainWindow(sys.argv[1] if len(sys.argv) > 1 and os.path.isfile(sys.argv[1]) else None)
    w.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
