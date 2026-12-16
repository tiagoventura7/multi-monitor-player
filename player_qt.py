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

from PySide6.QtCore import Qt, Signal, QObject, QTimer, QRectF, QRect, QSize
from PySide6.QtGui import (QAction, QColor, QGuiApplication, QIcon, QKeySequence, QOffscreenSurface, QOpenGLContext, QPainter,
                           QPixmap, QShortcut)
from PySide6.QtWidgets import (QAbstractItemView, QApplication, QCheckBox, QComboBox, QFileDialog, QFrame, QGridLayout,
                               QHBoxLayout, QHeaderView, QLabel, QLineEdit, QMainWindow, QMessageBox, QPushButton,
                               QScrollArea, QSizePolicy, QSlider, QSplitter, QTableWidget, QTableWidgetItem, QToolBar,
                               QToolButton, QVBoxLayout, QWidget)
from PySide6.QtOpenGLWidgets import QOpenGLWidget
from PySide6.QtOpenGL import QOpenGLFramebufferObject, QOpenGLTextureBlitter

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
        "prev": "Anterior", "next": "Seguinte", "pause": "Pausa", "phase": "Interface Qt6 — fase 1: lista, outputs e reprodução.",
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
        "prev": "Previous", "next": "Next", "pause": "Pause", "phase": "Qt6 interface — phase 1: list, outputs and playback.",
        "missing": "Missing file", "split_of": "Split Output {n}", "drop": "Drop files here to import them",
    },
}
NEXT_KEYS = ["none", "next", "first"]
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


# ---------------------------------------------------------------------------------------------------------------- engine
class OutputEngine(QObject):
    """One output's mpv player, rendered once into an OpenGL texture (shared by every view of the output)."""
    frame = Signal()
    timepos = Signal(float, float)                    # position, duration
    state = Signal(bool, bool)                        # paused, idle
    ended = Signal()                                  # a file reached its end (not a Stop)

    def __init__(self):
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
        self.fbo = None
        self.views = []
        self.user_stop = False
        self.cur = None                               # the item on air (dict) or None
        self._was_playing = False
        self.frame.connect(self._render)
        self.rc.update_cb = self.frame.emit           # (mpv's thread -> queued to the GUI thread)
        self._pos = [0.0, 0.0]
        for name in ("time-pos", "duration"):
            self.m.observe_property(name, self._on_time)
        for name in ("pause", "idle-active"):
            self.m.observe_property(name, self._on_state)

    def _on_time(self, name, value):
        if name == "time-pos":
            self._pos[0] = float(value or 0)
        else:
            self._pos[1] = float(value or 0)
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
        self.state.emit(paused, idle)

    def _render(self):
        try:
            if not self.rc.update():
                return
            self.ctx.makeCurrent(self.surf)
            w, h = int(self.m.dwidth or 0), int(self.m.dheight or 0)
            if w < 2 or h < 2:
                return
            if self.fbo is None or (self.fbo.width(), self.fbo.height()) != (w, h):
                self.fbo = QOpenGLFramebufferObject(w, h)
            self.rc.render(opengl_fbo={"fbo": self.fbo.handle(), "w": w, "h": h}, flip_y=False)
            self.ctx.functions().glFlush()
            self.ctx.doneCurrent()                    # (left current, the next output's picture came out black)
        except Exception as exc:
            P.diag_log(f"qt render: {exc}")
            return
        for v in self.views:
            v.update()

    def play(self, path, loop=False):
        self.user_stop = False
        self.m.loop_file = "inf" if loop else "no"
        self.m.pause = False
        self.m.play(path)

    def toggle_pause(self):
        self.m.pause = not bool(self.m.pause)

    def stop(self):
        self.user_stop = True
        self.cur = None
        self.m.command("stop")
        self.fbo = None
        for v in self.views:
            v.update()

    def seek(self, sec):
        try:
            self.m.command("seek", float(sec), "absolute+exact")
        except Exception:
            pass

    def close(self):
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


class VideoView(QOpenGLWidget):
    """Draws its output's texture, fitted (black bars); a note when nothing plays."""

    def __init__(self, eng, note=""):
        super().__init__()
        self.eng, self.note = eng, note
        eng.views.append(self)
        self.bl = QOpenGLTextureBlitter()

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
        fbo = self.eng.fbo
        if fbo is None:
            return
        dpr = self.devicePixelRatio()
        W, H = self.width() * dpr, self.height() * dpr
        sc = min(W / fbo.width(), H / fbo.height())
        w, h = fbo.width() * sc, fbo.height() * sc
        self.bl.bind()
        t = QOpenGLTextureBlitter.targetTransform(QRectF((W - w) / 2, (H - h) / 2, w, h), QRect(0, 0, int(W), int(H)))
        self.bl.blit(fbo.texture(), t, QOpenGLTextureBlitter.OriginTopLeft)
        self.bl.release()

    def paintEvent(self, e):
        super().paintEvent(e)
        if self.eng.fbo is None and self.note:
            p = QPainter(self)
            p.setPen(QColor("#8b919c"))
            p.drawText(self.rect(), Qt.AlignCenter, self.note)
            p.end()


class ScreenWindow(QWidget):
    """An output's full-screen window on its screen."""

    def __init__(self, eng, screen):
        super().__init__(None, Qt.FramelessWindowHint | Qt.Tool | Qt.WindowStaysOnTopHint)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.setStyleSheet("background:black")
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
    def __init__(self, win, num, name, color, screen_idx=None, src=None):
        super().__init__()
        self.win, self.num, self.color = win, num, color
        self.src = src                                  # split: this output shows another output's picture
        self.eng = src.eng if src is not None else OutputEngine()
        self.screen_win = None
        self.screen_idx = screen_idx
        self.setObjectName("card")
        self.setStyleSheet(f"#card {{ border: 2px solid {color}; border-radius: 4px; }}")
        lay = QVBoxLayout(self)
        lay.setContentsMargins(8, 6, 8, 8)
        lay.setSpacing(5)
        top = QHBoxLayout()
        sw = QLabel()
        sw.setFixedSize(14, 14)
        sw.setStyleSheet(f"background:{color}; border-radius:2px")
        top.addWidget(sw)
        self.name = QLineEdit(name)
        self.name.setMinimumWidth(110)
        self.name.setMaximumWidth(170)
        self.name.editingFinished.connect(win.mark_dirty)
        top.addWidget(self.name)
        self.screen = QComboBox()
        top.addWidget(self.screen, 1)
        self.on_btn = QPushButton()
        self.on_btn.setCheckable(True)
        self.on_btn.toggled.connect(self._toggle_screen)
        top.addWidget(self.on_btn)
        rm = QToolButton()
        rm.setText("✕")
        rm.clicked.connect(lambda: win.remove_output(self))
        top.addWidget(rm)
        lay.addLayout(top)
        self.view = VideoView(self.eng, win.t("monitor"))
        self.view.setMinimumHeight(120)
        sp = QSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        sp.setHeightForWidth(True)
        self.view.setSizePolicy(sp)
        lay.addWidget(self.view)
        self.title = QLabel("")
        self.title.setAlignment(Qt.AlignCenter)
        self.title.setStyleSheet("font-weight:600")
        lay.addWidget(self.title)
        pos = QHBoxLayout()
        self.seek = QSlider(Qt.Horizontal)
        self.seek.setRange(0, 1000)
        self.seek.sliderReleased.connect(self._seek)
        pos.addWidget(self.seek, 1)
        self.time = QLabel("00:00 / 00:00")
        self.time.setMinimumWidth(110)
        pos.addWidget(self.time)
        lay.addLayout(pos)
        ctl = QHBoxLayout()
        self.btns = {}
        for key, txt, fn in (("prev", "⏮", lambda: win.step(self, -1)), ("play", "▶", self._play_pause),
                             ("stop", "■", self._stop), ("next", "⏭", lambda: win.step(self, 1))):
            b = QToolButton()
            b.setText(txt)
            b.setMinimumWidth(34)
            b.clicked.connect(fn)
            ctl.addWidget(b)
            self.btns[key] = b
        ctl.addStretch(1)
        ctl.addWidget(QLabel(win.t("vol")))
        self.vol = QSlider(Qt.Horizontal)
        self.vol.setRange(0, 100)
        self.vol.setValue(80)
        self.vol.setMaximumWidth(110)
        self.vol.valueChanged.connect(lambda v: setattr(self.eng.m, "volume", v))
        ctl.addWidget(self.vol)
        self.mute = QCheckBox()
        self.mute.toggled.connect(lambda v: setattr(self.eng.m, "mute", bool(v)))
        ctl.addWidget(self.mute)
        lay.addLayout(ctl)
        self.ctl_widgets = [self.seek, self.time] + [ctl.itemAt(i).widget() for i in range(ctl.count()) if ctl.itemAt(i).widget()]
        if src is not None:
            for w in self.ctl_widgets:
                w.hide()
        else:
            self.eng.m.volume = 80
            self.eng.timepos.connect(self._on_time)
            self.eng.state.connect(self._on_state)
            self.eng.ended.connect(lambda: win.on_ended(self))
        self.retranslate()

    def retranslate(self):
        t = self.win.t
        self.view.note = t("monitor")
        if self.src is not None:
            self.title.setText(t("split_of", n=self.src.num))
        self.on_btn.setText(t("off") if self.on_btn.isChecked() else t("on"))
        self.mute.setText(t("mute"))
        for k in ("prev", "stop", "next"):
            self.btns[k].setToolTip(t(k))
        self.btns["play"].setToolTip(t("play") + " / " + t("pause"))
        self.fill_screens()

    def fill_screens(self):
        cur = self.screen_idx
        self.screen.blockSignals(True)
        self.screen.clear()
        self.screen.addItem(self.win.t("screen_none"), None)
        for i, sc in enumerate(QGuiApplication.screens()):
            g = sc.geometry()
            self.screen.addItem(self.win.t("screen_n", n=i + 1, w=g.width(), h=g.height()), i)
        k = self.screen.findData(cur)
        self.screen.setCurrentIndex(k if k >= 0 else 0)
        self.screen.blockSignals(False)
        if not getattr(self, "_scr_conn", False):
            self.screen.currentIndexChanged.connect(self._screen_changed)
            self._scr_conn = True

    def _screen_changed(self, _i):
        self.screen_idx = self.screen.currentData()
        self.win.mark_dirty()
        if self.on_btn.isChecked():
            self._toggle_screen(True)

    def _toggle_screen(self, on):
        self.on_btn.setText(self.win.t("off") if on else self.win.t("on"))
        if self.screen_win is not None:
            self.screen_win.close_()
            self.screen_win = None
        scs = QGuiApplication.screens()
        if on and self.screen_idx is not None and 0 <= self.screen_idx < len(scs):
            self.screen_win = ScreenWindow(self.eng, scs[self.screen_idx])
        self.on_btn.setStyleSheet(f"background:{P.THEMES[self.win.theme]['GREEN']}; color:white" if on else "")

    def _play_pause(self):
        if self.eng.cur is None:
            self.win.play_selected_on(self)
        else:
            self.eng.toggle_pause()

    def _stop(self):
        self.eng.stop()
        self.title.setText("")
        self.seek.setValue(0)
        self.time.setText("00:00 / 00:00")
        self.win.refresh_rows()

    def _seek(self):
        dur = self.eng._pos[1]
        if dur > 0:
            self.eng.seek(dur * self.seek.value() / 1000.0)

    def _on_time(self, pos, dur):
        if not self.seek.isSliderDown() and dur > 0:
            self.seek.setValue(int(1000 * pos / dur))
        self.time.setText(f"{fmt_t(pos)} / {fmt_t(dur)}")

    def _on_state(self, paused, idle):
        self.btns["play"].setText("▶" if (paused or idle) else "⏸")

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
        super().__init__(0, 5)
        self.setAcceptDrops(True)
        self.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.setSelectionMode(QAbstractItemView.ExtendedSelection)
        self.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.verticalHeader().setVisible(False)
        self.verticalHeader().setDefaultSectionSize(THUMB_H + 8)
        self.setIconSize(QSize(THUMB_W, THUMB_H))
        h = self.horizontalHeader()
        h.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        h.setSectionResizeMode(1, QHeaderView.Fixed)
        h.setSectionResizeMode(2, QHeaderView.Stretch)
        self.setColumnWidth(1, THUMB_W + 12)
        self.setShowGrid(False)
        self.setAlternatingRowColors(True)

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


# ---------------------------------------------------------------------------------------------------------------- window
class MainWindow(QMainWindow):
    def __init__(self, show=None):
        super().__init__()
        cfg = load_cfg()
        self.lang = cfg.get("lang") if cfg.get("lang") in QS else "pt"
        self.theme = cfg.get("theme") if cfg.get("theme") in P.THEMES else "dark"
        self.items, self.outs = [], []
        self.show_path, self.dirty = None, False
        self._id = 0
        self._thumbs = {}
        self.tw = ThumbWorker()
        self.tw.ready.connect(self._thumb_ready)
        self.resize(1500, 900)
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

    # ---- text
    def t(self, key, **kw):
        s = QS.get(self.lang, QS["pt"]).get(key) or QS["pt"].get(key, key)
        return s.format(**kw) if kw else s

    def status(self, msg):
        self.statusBar().showMessage(msg, 8000)

    # ---- build
    def _build(self):
        tb = QToolBar()
        tb.setMovable(False)
        self.addToolBar(tb)
        self.acts = {}
        for key, fn, sc in (("new", self.new_show, "Ctrl+N"), ("open", self.ask_open, "Ctrl+O"), ("save", self.save_show, "Ctrl+S"),
                            ("save_as", self.ask_save_as, "Ctrl+Shift+S"), (None, None, None),
                            ("import", self.ask_import, "Ctrl+I"), ("add_out", self.add_output, None),
                            ("identify", self.identify, None), (None, None, None), ("theme", self.toggle_theme, None),
                            ("lang", self.toggle_lang, None)):
            if key is None:
                tb.addSeparator()
                continue
            a = QAction(self)
            a.triggered.connect(fn)
            if sc:
                a.setShortcut(QKeySequence(sc))
            tb.addAction(a)
            self.acts[key] = a
        split = QSplitter(Qt.Horizontal)
        self.setCentralWidget(split)
        left = QWidget()
        ll = QVBoxLayout(left)
        ll.setContentsMargins(6, 6, 6, 6)
        self.table = ItemTable()
        self.table.files_dropped.connect(self.add_files)
        self.table.cellDoubleClicked.connect(lambda r, _c: self.play_row(r))
        ll.addWidget(self.table, 1)
        self.hint = QLabel()
        self.hint.setStyleSheet("color:#8b919c")
        ll.addWidget(self.hint)
        split.addWidget(left)
        right = QScrollArea()
        right.setWidgetResizable(True)
        right.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        right.viewport().installEventFilter(self)
        self.out_scroll = right
        self._cols = 0
        self.out_box = QWidget()
        self.out_grid = QGridLayout(self.out_box)
        self.out_grid.setContentsMargins(6, 6, 6, 6)
        self.out_grid.setSpacing(8)
        right.setWidget(self.out_box)
        split.addWidget(right)
        split.setSizes([700, 800])
        self.res_lbl = QLabel()
        self.statusBar().addPermanentWidget(self.res_lbl)
        QShortcut(QKeySequence(Qt.Key_Delete), self.table, activated=self.delete_selected)
        QShortcut(QKeySequence(Qt.Key_Return), self.table, activated=lambda: self.play_row(self.table.currentRow()))
        QShortcut(QKeySequence(Qt.Key_Space), self, activated=self.toggle_pause_selected)

    def retranslate(self):
        for k, a in self.acts.items():
            a.setText(self.t("theme_dark") if (k == "theme" and self.theme == "light") else self.t(k))
        self.table.setHorizontalHeaderLabels([self.t("col_n"), self.t("col_thumb"), self.t("col_file"), self.t("col_out"),
                                              self.t("col_next")])
        self.hint.setText(self.t("drop"))
        for o in self.outs:
            o.retranslate()
        self.refresh_rows()
        self._title()

    def apply_theme(self):
        th = P.THEMES[self.theme]
        self.setStyleSheet(f"""
            QMainWindow, QWidget {{ background:{th['BG']}; color:{th['FG']}; font-family:'{P.UI_FONT}'; font-size:10pt; }}
            QToolBar {{ background:{th['PANEL']}; border:0; spacing:4px; padding:4px; }}
            QToolBar QToolButton {{ padding:5px 10px; border-radius:3px; }}
            QToolBar QToolButton:hover, QToolButton:hover, QPushButton:hover {{ background:{th['PICKER_ACTIVE']}; }}
            QTableWidget {{ background:{th['TREE_BG']}; alternate-background-color:{th['PANEL']}; gridline-color:{th['LINE']};
                           selection-background-color:{th['ROW_SELECTED']}; border:1px solid {th['LINE']}; }}
            QHeaderView::section {{ background:{th['TREE_HEAD']}; color:{th['FG']}; border:0; padding:4px; }}
            QPushButton, QToolButton {{ background:{th['PICKER_BG']}; border:1px solid {th['LINE']}; border-radius:3px; padding:3px 8px; }}
            QLineEdit, QComboBox {{ background:{th['ENTRY_BG']}; border:1px solid {th['LINE']}; border-radius:3px; padding:2px 4px; }}
            QScrollArea {{ border:0; }}
            QStatusBar {{ background:{th['PANEL']}; }}
            QSlider::groove:horizontal {{ height:4px; background:{th['LINE']}; }}
            QSlider::handle:horizontal {{ background:{th['ACCENT']}; width:12px; margin:-5px 0; border-radius:6px; }}
        """)

    def toggle_theme(self):
        self.theme = "light" if self.theme == "dark" else "dark"
        save_cfg({"theme": self.theme})
        self.apply_theme()
        self.retranslate()

    def toggle_lang(self):
        self.lang = "en" if self.lang == "pt" else "pt"
        save_cfg({"lang": self.lang})
        self.retranslate()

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
        card = OutputCard(self, num, spec.get("name") or f"Output {num}", color, spec.get("screen"), src)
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
            self.out_grid.itemAt(i).widget().setParent(None)
        cols = 2 if len(self.outs) > 1 and self.out_scroll.viewport().width() >= 820 else 1
        self._cols = cols
        for k, o in enumerate(self.outs):
            self.out_grid.addWidget(o, k // cols, k % cols)
            o.setParent(self.out_box)
            o.show()
        for r in range(self.out_grid.rowCount()):
            self.out_grid.setRowStretch(r, 0)
        self.out_grid.setRowStretch((len(self.outs) + cols - 1) // cols, 1)   # (cards keep their height; the space stays below)

    def eventFilter(self, obj, ev):
        if ev.type() == ev.Type.Resize and obj is self.out_scroll.viewport():
            want = 2 if len(self.outs) > 1 and obj.width() >= 820 else 1
            if want != self._cols:
                QTimer.singleShot(0, self._layout_outs)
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
              "next": "none", "repeat": False}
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
        rows = sorted({i.row() for i in self.table.selectedIndexes()}, reverse=True)
        for r in rows:
            if 0 <= r < len(self.items):
                del self.items[r]
        if rows:
            self.mark_dirty()
            self.refresh_rows()

    def _thumb_ready(self, path, png):
        self._thumbs[path] = QIcon(QPixmap(png).scaled(THUMB_W, THUMB_H, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        for r, it in enumerate(self.items):
            if it.get("path") == path:
                cell = self.table.item(r, 1)
                if cell is not None:
                    cell.setIcon(self._thumbs[path])

    def refresh_rows(self):
        on_air = {id(o.eng.cur): o for o in self.outs if o.eng.cur is not None and o.src is None}
        self.table.setRowCount(len(self.items))
        for r, it in enumerate(self.items):
            path = it.get("path") or ""
            name = it.get("name") or os.path.basename(path)
            missing = path and "://" not in path and not os.path.isfile(path)
            c0 = QTableWidgetItem(str(r + 1))
            c0.setTextAlignment(Qt.AlignCenter)
            self.table.setItem(r, 0, c0)
            c1 = QTableWidgetItem()
            if path in self._thumbs:
                c1.setIcon(self._thumbs[path])
            elif not missing and path:
                self._thumbs[path] = QIcon()
                self.tw.want(path)
            self.table.setItem(r, 1, c1)
            c2 = QTableWidgetItem(name + (f"   ⚠ {self.t('missing')}" if missing else ""))
            o = on_air.get(id(it))
            if o is not None:
                c2.setForeground(QColor("white"))
                for c in (c0, c1, c2):
                    c.setBackground(QColor(o.color))
            self.table.setItem(r, 2, c2)
            cb = QComboBox()
            for out in self.outs:
                if out.src is None:
                    cb.addItem(out.name.text(), out.num)
            k = cb.findData(int(it.get("output") or 0))
            cb.setCurrentIndex(k)
            cb.currentIndexChanged.connect(lambda _i, it=it, cb=cb: (it.__setitem__("output", cb.currentData()), self.mark_dirty()))
            self.table.setCellWidget(r, 3, cb)
            nx = QWidget()
            hl = QHBoxLayout(nx)
            hl.setContentsMargins(4, 0, 4, 0)
            ncb = QComboBox()
            for key in NEXT_KEYS:
                ncb.addItem(self.t("next_" + key), key)
            k = ncb.findData(it.get("next") if it.get("next") in NEXT_KEYS else "none")
            ncb.setCurrentIndex(max(0, k))
            ncb.currentIndexChanged.connect(lambda _i, it=it, w=ncb: (it.__setitem__("next", w.currentData()), self.mark_dirty()))
            hl.addWidget(ncb)
            lp = QCheckBox(self.t("col_loop"))
            lp.setChecked(bool(it.get("repeat")))
            lp.toggled.connect(lambda v, it=it: (it.__setitem__("repeat", bool(v)), self.mark_dirty()))
            hl.addWidget(lp)
            self.table.setCellWidget(r, 4, nx)
        self.table.resizeColumnToContents(3)
        self.table.resizeColumnToContents(4)

    # ---- playback
    def play_row(self, r):
        if 0 <= r < len(self.items):
            self.play_item(self.items[r])

    def play_item(self, it):
        o = self.out_by_num(it.get("output"))
        if o is None:
            self.status(self.t("st_no_out"))
            return
        path = it.get("path") or ""
        o.eng.cur = it
        o.eng.play(path, loop=bool(it.get("repeat")))
        name = it.get("name") or os.path.basename(path)
        o.title.setText(name)
        self.status(self.t("st_playing", out=o.name.text(), name=name))
        self.refresh_rows()

    def play_selected_on(self, card):
        r = self.table.currentRow()
        if 0 <= r < len(self.items) and int(self.items[r].get("output") or 0) == card.num:
            self.play_item(self.items[r])
            return
        own = [it for it in self.items if int(it.get("output") or 0) == card.num]
        if own:
            self.play_item(own[0])

    def toggle_pause_selected(self):
        r = self.table.currentRow()
        if 0 <= r < len(self.items):
            o = self.out_by_num(self.items[r].get("output"))
            if o is not None and o.eng.cur is not None:
                o.eng.toggle_pause()

    def step(self, card, d):
        own = [it for it in self.items if int(it.get("output") or 0) == card.num]
        if not own:
            return
        cur = card.eng.cur
        k = next((i for i, it in enumerate(own) if it is cur), -1)
        k = (k + d) % len(own) if k >= 0 else (0 if d > 0 else len(own) - 1)
        self.play_item(own[k])

    def on_ended(self, card):
        cur = card.eng.cur
        if cur is None:
            return
        own = [it for it in self.items if int(it.get("output") or 0) == card.num]
        nxt = cur.get("next")
        if nxt == "next" and own:
            k = next((i for i, it in enumerate(own) if it is cur), -1)
            if 0 <= k < len(own) - 1:
                self.play_item(own[k + 1])
                return
        elif nxt == "first" and own:
            self.play_item(own[0])
            return
        card.eng.cur = None
        card.title.setText("")
        self.refresh_rows()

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
            it = self._new_item(raw.get("path") or "")
            it.update(raw)
            it["id"] = f"q{self._id}"
            self.items.append(it)
        self.show_path, self.dirty = path, False
        save_cfg({"qt_last_show": path})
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
        base.update({"app": "Multi-Monitor Player", "version": P.APP_BUILD})
        outs = []
        for o in self.outs:
            spec = dict(getattr(o, "spec", {}) or {})          # (options the Qt interface does not handle yet stay as they were)
            spec.update({"num": o.num, "name": o.name.text().strip() or f"Output {o.num}"})
            if o.src is not None:
                spec["split"] = o.src.num
            else:
                spec.pop("split", None)
            if o.screen_idx is not None:
                spec["screen"] = o.screen_idx
            else:
                spec.pop("screen", None)
            outs.append(spec)
        base["outputs"] = outs
        base["items"] = [{k: v for k, v in it.items() if k != "id"} for it in self.items]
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
    def _res_tick(self):
        try:
            import psutil
            self.res_lbl.setText(self.t("res", cpu=f"{psutil.cpu_percent():.0f}", ram=f"{psutil.virtual_memory().percent:.0f}"))
        except Exception:
            pass

    def closeEvent(self, e):
        if not self._ask_keep():
            e.ignore()
            return
        for o in self.outs:
            o.close_()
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
