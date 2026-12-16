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

from PySide6.QtCore import Qt, Signal, QObject, QTimer, QRectF, QRect, QSize
from PySide6.QtGui import (QAction, QColor, QGuiApplication, QIcon, QKeySequence, QOffscreenSurface, QOpenGLContext, QPainter,
                           QPixmap, QShortcut, QImage, QPen, QFont)
from PySide6.QtWidgets import (QAbstractItemView, QApplication, QCheckBox, QComboBox, QFileDialog, QFrame, QGridLayout,
                               QHBoxLayout, QHeaderView, QInputDialog, QLabel, QLineEdit, QListView, QListWidget,
                               QListWidgetItem, QMainWindow, QMenu, QMessageBox, QPushButton, QStackedWidget,
                               QScrollArea, QSizePolicy, QSlider, QSplitter, QTableWidget, QTableWidgetItem, QToolBar,
                               QToolButton, QVBoxLayout, QWidget)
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
        "blackout": "Blackout", "mute_all": "Mudo geral",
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
        "blackout": "Blackout", "mute_all": "Mute all",
        "classic_only": "This kind of item (slideshow / YouTube) still plays only in the classic interface",
        "missing": "Missing file", "split_of": "Split Output {n}", "drop": "Drop files here to import them",
    },
}
NEXT_KEYS = ["none", "next", "first"]
VIEWS = ["details", "icons", "pvpg"]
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

    def play(self, path, loop=False, opts=""):
        self._end_synth()
        self.user_stop = False
        self.m.loop_file = "inf" if loop else "no"
        self.m.pause = False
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
        tex = self.eng.texture()
        if tex is None or self.eng.opacity <= 0.001 or (self.eng.blackout and self.note == ""):
            return                                      # (blackout: the screens go black, the monitors still show)
        tid, tw, th = tex
        dpr = self.devicePixelRatio()
        W, H = self.width() * dpr, self.height() * dpr
        sc = min(W / tw, H / th)
        w, h = tw * sc, th * sc
        f.glEnable(0x0BE2)                              # GL_BLEND: the fade goes over the black
        f.glBlendFunc(0x0302, 0x0303)                   # SRC_ALPHA, ONE_MINUS_SRC_ALPHA
        self.bl.bind()
        self.bl.setOpacity(max(0.0, min(1.0, self.eng.opacity)))
        t = QOpenGLTextureBlitter.targetTransform(QRectF((W - w) / 2, (H - h) / 2, w, h), QRect(0, 0, int(W), int(H)))
        self.bl.blit(tid, t, QOpenGLTextureBlitter.OriginTopLeft)
        self.bl.release()
        f.glDisable(0x0BE2)

    def paintEvent(self, e):
        super().paintEvent(e)
        if self.eng.texture() is None and self.note:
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
        if src is None:
            self.vol.valueChanged.connect(self.eng.set_volume)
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
            self.eng.set_volume(80)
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
        self.seek.setValue(0)
        self.time.setText("00:00 / 00:00")

    def _seek(self):
        dur = self.eng._pos[1]
        if dur > 0:
            self.eng.seek(dur * self.seek.value() / 1000.0)

    def _on_time(self, pos, dur):
        if not self.seek.isSliderDown() and dur > 0:
            self.seek.setValue(int(1000 * pos / dur))
        self.time.setText(f"{fmt_t(pos)} / {fmt_t(dur)}")
        cur = self.eng.cur                              # the fade out before the end of the file
        if (cur and cur.get("fade_out_on") and not cur.get("repeat") and dur > 0 and not self.eng.fading_out()
                and self.eng.opacity > 0.01):
            fo = float(cur.get("fade_out") or 0) / 1000.0
            if 0 < dur - pos <= fo:
                self.eng.fade(dur - pos, 0.0)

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
        if compact:
            self.setIconSize(QSize(112, 63))
            self.setGridSize(QSize(150, 92))
            self.setWordWrap(False)
            self.setTextElideMode(Qt.ElideRight)
        else:
            self.setIconSize(QSize(192, 108))
            self.setGridSize(QSize(212, 150))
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
_INTERNAL = {"id", "is_capture", "cap", "is_countdown", "cd", "is_ndi", "is_rtmp", "is_group", "is_slideshow", "ss"}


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
    nx = raw.get("next", "none")
    it["next"] = nx if (nx in NEXT_WORDS or (isinstance(nx, int) and not isinstance(nx, bool))) else "none"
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
    return raw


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
        self.statusBar().showMessage(msg, 8000)

    # ---- build
    def _build(self):
        tb = QToolBar()
        tb.setMovable(False)
        self.addToolBar(tb)
        self.acts = {}
        for key, fn, sc in (("new", self.new_show, "Ctrl+N"), ("open", self.ask_open, "Ctrl+O"), ("save", self.save_show, "Ctrl+S"),
                            ("save_as", self.ask_save_as, "Ctrl+Shift+S"), (None, None, None),
                            ("import", self.ask_import, "Ctrl+I"), ("add", self.add_menu, None),
                            ("add_out", self.add_output, None),
                            ("identify", self.identify, None), (None, None, None),
                            ("blackout", self.blackout, "Ctrl+B"), ("mute_all", self.mute_all, "Ctrl+M"), (None, None, None),
                            ("theme", self.toggle_theme, None),
                            ("lang", self.toggle_lang, None)):
            if key is None:
                tb.addSeparator()
                continue
            a = QAction(self)
            if key in ("blackout", "mute_all"):
                a.setCheckable(True)
                a.toggled.connect(fn)
            else:
                a.triggered.connect(fn)
            if sc:
                a.setShortcut(QKeySequence(sc))
            tb.addAction(a)
            self.acts[key] = a
            if key == "add":
                tb.widgetForAction(a).setObjectName("add_btn")
        split = QSplitter(Qt.Horizontal)
        self.setCentralWidget(split)
        left = QWidget()
        ll = QVBoxLayout(left)
        ll.setContentsMargins(6, 6, 6, 6)
        vrow = QHBoxLayout()
        self.view_lbl = QLabel()
        vrow.addWidget(self.view_lbl)
        self.view_cb = QComboBox()
        vrow.addWidget(self.view_cb)
        vrow.addStretch(1)
        ll.addLayout(vrow)
        self.stack = QStackedWidget()
        self.table = ItemTable()
        self.table.files_dropped.connect(self.add_files)
        self.table.cellDoubleClicked.connect(lambda r, _c: self.play_row(r))
        self.table.currentCellChanged.connect(lambda r, *_a: self._select(r))
        self.stack.addWidget(self.table)
        self.icons = IconList()
        self.icons.files_dropped.connect(self.add_files)
        self.icons.itemDoubleClicked.connect(lambda w: self.play_row(self.icons.row(w)))
        self.icons.currentRowChanged.connect(self._select)
        self.stack.addWidget(self.icons)
        pv = QWidget()                                  # Preview / Program: the item is seen (muted) before it goes on air
        pl = QVBoxLayout(pv)
        pl.setContentsMargins(0, 0, 0, 0)
        self.pv_eng = OutputEngine(muted=True)
        self.pv_view = VideoView(self.pv_eng, "Preview")
        sp = QSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        sp.setHeightForWidth(True)
        self.pv_view.setSizePolicy(sp)
        pl.addWidget(self.pv_view)
        prow = QHBoxLayout()
        self.pv_name = QLabel("")
        self.pv_name.setStyleSheet("font-weight:600")
        prow.addWidget(self.pv_name, 1)
        self.take_btn = QPushButton()
        self.take_btn.setMinimumWidth(140)
        self.take_btn.clicked.connect(self.take)
        prow.addWidget(self.take_btn)
        pl.addLayout(prow)
        self.pv_list = IconList(compact=True)
        self.pv_list.files_dropped.connect(self.add_files)
        self.pv_list.currentRowChanged.connect(self._select)
        self.pv_list.itemDoubleClicked.connect(lambda _w: self.take())
        pl.addWidget(self.pv_list, 1)
        self.stack.addWidget(pv)
        ll.addWidget(self.stack, 1)
        self.view_cb.currentIndexChanged.connect(self._set_view)
        for w in (self.table, self.icons, self.pv_list):
            w.setContextMenuPolicy(Qt.CustomContextMenu)
            w.customContextMenuRequested.connect(lambda pos, w=w: self._menu(w, pos))
        self.sel = -1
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
        for w in (self.table, self.icons, self.pv_list):
            QShortcut(QKeySequence(Qt.Key_Delete), w, activated=self.delete_selected)
            QShortcut(QKeySequence(Qt.Key_F2), w, activated=lambda: self.rename(self.sel))
        QShortcut(QKeySequence(Qt.Key_Return), self.table, activated=lambda: self.play_row(self.sel))
        QShortcut(QKeySequence(Qt.Key_Return), self.icons, activated=lambda: self.play_row(self.sel))
        QShortcut(QKeySequence(Qt.Key_Return), self.pv_list, activated=self.take)
        QShortcut(QKeySequence(Qt.Key_Space), self, activated=self.toggle_pause_selected)

    def retranslate(self):
        for k, a in self.acts.items():
            a.setText(self.t("theme_dark") if (k == "theme" and self.theme == "light") else self.t(k))
        self.table.setHorizontalHeaderLabels([self.t("col_n"), self.t("col_thumb"), self.t("col_file"), self.t("col_out"),
                                              self.t("col_next")])
        self.hint.setText(self.t("drop"))
        self.view_lbl.setText(self.t("view"))
        k = self.view_cb.currentIndex()
        self.view_cb.blockSignals(True)
        self.view_cb.clear()
        for key in VIEWS:
            self.view_cb.addItem(self.t("view_" + key), key)
        self.view_cb.setCurrentIndex(k if k >= 0 else max(0, VIEWS.index(load_cfg().get("qt_view", "details"))
                                                             if load_cfg().get("qt_view") in VIEWS else 0))
        self.view_cb.blockSignals(False)
        self.stack.setCurrentIndex(self.view_cb.currentIndex())
        self.take_btn.setText("⏵  " + self.t("take"))
        self.pv_view.note = self.t("preview")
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
        cell = self.table.item(r, 1)
        if cell is not None:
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
        on_air = {id(o.eng.cur): o for o in self.outs if o.eng.cur is not None and o.src is None}
        sel = self.sel
        self.table.blockSignals(True)
        self.table.setRowCount(len(self.items))
        for lst in (self.icons, self.pv_list):
            lst.blockSignals(True)
            lst.clear()
        for r, it in enumerate(self.items):
            path = it.get("path") or ""
            name = self.item_name(it)
            special = it.get("is_countdown") or is_live_item(it)
            missing = (not special) and path and "://" not in path and not os.path.isfile(path)
            fades = ("  ◢" if it.get("fade_in_on") else "") + ("  ◣" if it.get("fade_out_on") else "")
            icon = self._icon_for(it)
            c0 = QTableWidgetItem(str(r + 1))
            c0.setTextAlignment(Qt.AlignCenter)
            self.table.setItem(r, 0, c0)
            c1 = QTableWidgetItem()
            c1.setIcon(icon)
            self.table.setItem(r, 1, c1)
            c2 = QTableWidgetItem(name + fades + (f"   ⚠ {self.t('missing')}" if missing else ""))
            o = on_air.get(id(it))
            if o is not None:
                c2.setForeground(QColor("white"))
                for c in (c0, c1, c2):
                    c.setBackground(QColor(o.color))
            self.table.setItem(r, 2, c2)
            for lst in (self.icons, self.pv_list):
                w = QListWidgetItem(icon, f"{r + 1}. {name}")
                w.setToolTip(name)
                if o is not None:
                    w.setBackground(QColor(o.color))
                    w.setForeground(QColor("white"))
                lst.addItem(w)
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
        if 0 <= sel < len(self.items):
            self.table.setCurrentCell(sel, 2)
            self.icons.setCurrentRow(sel)
            self.pv_list.setCurrentRow(sel)
        self.table.blockSignals(False)
        for lst in (self.icons, self.pv_list):
            lst.blockSignals(False)

    # ---- playback
    def play_row(self, r):
        if 0 <= r < len(self.items):
            self.play_item(self.items[r])

    def own_items(self, num):
        return [it for it in self.items if int(it.get("output") or 0) == num and not it.get("is_group")]

    def play_item(self, it):
        if it.get("is_group"):
            return
        if it.get("is_slideshow") or it.get("is_youtube"):
            self.status(self.t("classic_only"))
            return
        o = self.out_by_num(it.get("output"))
        if o is None:
            self.status(self.t("st_no_out"))
            return
        cur = o.eng.cur
        fo = float(cur.get("fade_out") or 0) / 1000.0 if (cur is not None and cur.get("fade_out_on")) else 0.0
        if fo > 0 and o.eng.opacity > 0.01 and not o.eng.fading_out():
            o.eng.fade(fo, 0.0, then=lambda: self._start(o, it))       # the item on air fades out first
        else:
            self._start(o, it)

    def _start(self, o, it):
        eng = o.eng
        fi = float(it.get("fade_in") or 0) / 1000.0 if it.get("fade_in_on") else 0.0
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
            eng.play(it.get("path") or "", loop=bool(it.get("repeat")))
        eng.opacity = 0.0 if fi > 0 else 1.0
        eng.fade(fi, 1.0)
        name = self.item_name(it)
        o.title.setText(name)
        self.status(self.t("st_playing", out=o.name.text(), name=name))
        self.refresh_rows()
        QTimer.singleShot(1500, self._feeds_gc)

    # ---- live inputs
    def _live_on(self, eng, it, slot):
        name = self.item_name(it)
        if self.feeds.start(it) is None:
            eng.start_synth(lambda: waiting_picture(self.t("feed_none"), name), fps=1)
        elif not self.feeds.load(eng, it, slot):
            eng.start_synth(lambda: waiting_picture(self.t("feed_wait"), name), fps=1)

    def _feed_changed(self, iid):
        pairs = [(o.eng, o.eng.cur, 0) for o in self.outs if o.src is None]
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

    def _feeds_gc(self):
        keep = {o.eng.cur.get("id") for o in self.outs if o.eng.cur is not None}
        if self.stack.currentIndex() == 2 and self.pv_item is not None:
            keep.add(self.pv_item.get("id"))
        self.feeds.gc(keep)

    def stop_output(self, card):
        cur = card.eng.cur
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
        if changed and self.stack.currentIndex() == 2:
            self._preview(r)

    def _set_view(self, k):
        self.stack.setCurrentIndex(k)
        save_cfg({"qt_view": VIEWS[k]})
        if k == 2:
            self._preview(self.sel)
        else:
            self.pv_eng.stop()
            self.pv_item = None
            QTimer.singleShot(500, self._feeds_gc)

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
        r = self.sel
        if 0 <= r < len(self.items) and int(self.items[r].get("output") or 0) == card.num:
            self.play_item(self.items[r])
            return
        own = self.own_items(card.num)
        if own:
            self.play_item(own[0])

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
        k = next((i for i, it in enumerate(own) if it is cur), -1)
        k = (k + d) % len(own) if k >= 0 else (0 if d > 0 else len(own) - 1)
        self.play_item(own[k])

    def on_ended(self, card):
        cur = card.eng.cur
        if cur is None:
            return
        own = self.own_items(card.num)
        nxt = cur.get("next")
        k = next((i for i, it in enumerate(own) if it is cur), -1)
        target = None
        if nxt == "next" and 0 <= k < len(own) - 1:
            target = own[k + 1]
        elif nxt == "prev" and k > 0:
            target = own[k - 1]
        elif nxt == "first" and own:
            target = own[0]
        elif nxt == "last" and own:
            target = own[-1]
        elif isinstance(nxt, str) and nxt not in NEXT_WORDS:
            target = next((it for it in self.items if it.get("id") == nxt), None)
        if target is not None:
            self.play_item(target)
            return
        card.eng.cur = None
        card.eng.opacity = 1.0
        card.stopped()
        self.refresh_rows()

    # ---- «Add» menu: the inputs that are not files
    def add_menu(self):
        m = QMenu(self)
        m.addAction("⏱  " + self.t("add_cd"), self.add_countdown)
        m.addSeparator()
        if P.IS_WIN or P.IS_MAC:
            m.addAction("🎥  " + self.t("add_cam"), self.add_camera)
        m.addAction("🖥  " + self.t("add_screen"), self.add_screen)
        if P.IS_WIN:
            m.addAction("🗔  " + self.t("add_window"), self.add_window)
        isf = m.addMenu("✦  ISF")
        for name in P.ISF_LIBRARY:
            isf.addAction(name, lambda n=name: self._add_cap({"kind": "isf", "lib": n, "src": P.ISF_LIBRARY[n],
                                                                "size": "1280x720", "fps": "30"}, n))
        isf.addSeparator()
        isf.addAction(self.t("add_isf_file"), self.add_isf_file)
        m.addAction("📡  NDI…", self.add_ndi)
        m.addAction("🔗  " + self.t("add_stream"), self.add_stream)
        btn = self.findChild(QToolButton, "add_btn")
        pos = btn.mapToGlobal(btn.rect().bottomLeft()) if btn is not None else self.cursor().pos()
        m.exec(pos)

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
                             "engine": "qt", "pips": {}, "vu": [0.0, 0.0], "vcam": False,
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
        for it in self.items:                           # «next» = another item (its number in the file) -> its id
            nx = it.get("next")
            if isinstance(nx, int) and not isinstance(nx, bool):
                it["next"] = ids[nx - 1] if 1 <= nx <= len(ids) else "none"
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
        pos = {it["id"]: k + 1 for k, it in enumerate(self.items)}
        base["items"] = [item_to_raw(it, pos) for it in self.items]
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
        for r, it in enumerate(self.items):
            if it.get("is_countdown") and (it.get("cd") or {}).get("running"):
                self._set_icon(r, self._icon_for(it))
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
