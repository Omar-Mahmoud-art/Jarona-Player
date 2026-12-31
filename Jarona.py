import sys
import os
import random
import json
import re
import yt_dlp
import urllib.request
import html as htmllib
from superqt import QRangeSlider
from pathlib import Path
from PyQt6 import uic
from PyQt6.QtGui import QPixmap, QStandardItem, QStandardItemModel, QPainter, QColor, QIcon
from PyQt6.QtCore import QUrl, QEvent, Qt, QThread, pyqtSignal, QTimer
from PyQt6.QtMultimedia import QAudioOutput, QMediaPlayer, QMediaMetaData, QAudioBufferOutput
from PyQt6.QtWidgets import QApplication, QMainWindow, QPushButton, QVBoxLayout, QWidget, QFileDialog, QStyle, QGraphicsScene, QListView, QInputDialog, QMessageBox, QDialog


# what i did:
# alr so here is everything i made so far as of 12/20/2026 (took 2 days break):
# 1. I made the UI with qt designer
# 2. I used qt multi media to import audio (with embedded meta data such as images)
# 3. all the buttons work now
# 4. I added playlist functionality
# 5. I added loop functionality
# 6. Make sorta "scan pc for music" option that shows all the music on your pc
# 7. add a volume option (shoulda done that since the beginning)
# 8. add a shuffle button
# 9. actually made it work with other files than srt
# 10. made it be able to play songs online
# 11. added a brand new MENU!!!!!!!!
# 12. gave it drag and drop-ability
# 13. made it be able to like open files and such (like as a default app)
# 14. TRANSPARENT LYRICS WORK!!!!!!!!!!
# idk what else to add honestly
# what i need to do:
# 1. give it better UI
# scrapped
# maybe even add a music visualizer? (idk if possible in qt but I AM LEARNING!!!!!)
# scrapped cuz i honestly don't see a good use for it

# WM_HOTKEY = 0x0312 # i wanted to make it work with my headphones
# VK_MEDIA_NEXT_TRACK = 0xB0 # tho, i hated every single part of this
# VK_MEDIA_PREV_TRACK = 0xB1 # i am def NOT doing something like that again
# VK_MEDIA_PLAY_PAUSE = 0xB3

def resource_path(relative_path: str) -> str:
    base_path = getattr(sys, "_MEIPASS", os.path.abspath("."))
    return os.path.join(base_path, relative_path)

appdata_dir = Path(os.getenv("APPDATA")) / "JaronaPlayer"

def time_to_ms(time_str: str) -> int:
    # Normalize comma to dot just in case
    time_str = time_str.strip().replace(",", ".")
    hours, minutes, seconds = time_str.split(":")
    sec, ms = seconds.split(".")
    
    return (
        int(hours) * 3_600_000
        + int(minutes) * 60_000
        + int(sec) * 1_000
        + int(ms.ljust(3, "0")[:3])
    )

def ms_to_time(ms: int) -> str:
    total_seconds = ms // 1000
    minutes = total_seconds // 60
    seconds = total_seconds % 60
    return f"{minutes}:{seconds:02d}"

def parse_word_timing(raw_line, cue_start_ms):
    if not re.search(r"<\d{2}:\d{2}:\d{2}\.\d{3}>", raw_line):
        return None
    words = []
    t = cue_start_ms
    for tok in re.split(r"(<\d{2}:\d{2}:\d{2}\.\d{3}>)", raw_line):
        m = re.fullmatch(r"<(\d{2}:\d{2}:\d{2}\.\d{3})>", tok)
        if m:
            t = time_to_ms(m.group(1))
        else:
            text = htmllib.unescape(re.sub(r"<[^>]+>", "", tok))
            for w in text.split():
                if w.lower() != "[music]":
                    words.append((t, w))
    return words or None

# first time trying out Qthreads (will probably not work the first time)

class scan(QThread):
    song = pyqtSignal(str) # why th does it have gdscript signals
    done = pyqtSignal()
    def __init__(self, directory):
        super().__init__()
        self.dir = directory
    def run(self):
        for root, _, files in os.walk(self.dir):
            for f in files:
                if Path(f).suffix.lower() in [".mp3", ".wav", ".ogg",".webm",".m4a"]:
                    self.song.emit(os.path.join(root,f))
        self.done.emit()

class download_media(QThread): # qthreads are actually hella fun to use
    ydl = pyqtSignal(dict)
    songs = pyqtSignal(list) # for playlists (tart wanted that)
    prog = pyqtSignal(str) # i felt like it takes WAY TOO LONG to download (so there is absolutely zero difference between "silently failing" and actually working) so i added this
    prcnt = pyqtSignal(int)
    ERRO = pyqtSignal(str) # this is actually useless bro :sob:
    song_path = pyqtSignal(str)
    def __init__(self, url, Download=False):
        super().__init__()
        self.dir = str(Path.home() / "Music" / "JARONA DOWNLOADA")
        self.url = url
        self.DOWN = Download
    def PROGR(self, d):
        if d["status"] == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate")
            downloaded = d.get("downloaded_bytes", 0)
            if total:
                self.prcnt.emit(int((downloaded/total) * 100))
    def run(self):
        try:
            with yt_dlp.YoutubeDL({"format": "bestaudio",
                                   "writethumbnail": True,
                                   "writesubtitles": True,
                                   "writeautomaticsub": True,
                                   "noplaylist": True,
                                   "ignoreerrors": True,
                                   "paths": {"home": self.dir},
                                   "outtmpl": "%(title)s.%(ext)s",
                                   "subtitleslangs": ["en"],
                                   "js_runtimes": {"deno": {"path": resource_path("deno.exe")}},
                                   "quiet": True,
                                   "ffmpeg_location": resource_path("."),
                                   "postprocessors":[
                                       {"key": "FFmpegExtractAudio", "preferredcodec": "mp3"},
                                       {"key": "EmbedThumbnail"},
                                       {"key": "FFmpegMetadata"}
                                       ],
                                       "progress_hooks": [self.PROGR]
                                       }) as YT:
                self.prog.emit("Trying to get data")
                info = YT.extract_info(self.url, self.DOWN)

                if not info:
                    self.ERRO.emit("Couldn't get anything from that link")
                elif self.DOWN:
                    entries = info["entries"] if "entries" in info else [info]
                    paths = [e["requested_downloads"][0]["filepath"]
                             for e in entries
                             if e and e.get("requested_downloads")]
                    if paths:
                        self.songs.emit(paths)
                    else:
                        self.ERRO.emit("Nothing got downloaded")
                elif "entries" in info:
                    self.ERRO.emit("Use the download button for playlists")
                else:
                    self.ydl.emit(info)
        except (yt_dlp.utils.DownloadError, TypeError) as e:
            self.prog.emit("Failed to get video (incorrect url props)")
            self.ERRO.emit(str(e))

class LYRICSwindow(QWidget):
    def __init__(self, parent):
        super().__init__(parent)
        uic.loadUi(resource_path("LYRICS.ui"), self)
        self.setWindowFlags(Qt.WindowType.Window | Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Tool)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)

        self.MOVE.pressed.connect(lambda: self.windowHandle().startSystemMove())
        self.CLOSE.clicked.connect(self.close)

        self.setStyleSheet("""
            QFrame#frame {
                background-color: rgba(15, 15, 15, 180);
                border-radius: 12px;
            }
            QTextEdit {
                background: transparent;
                border: none;
            }
        """)
        self.lyric.setReadOnly(True)
        self.lyric.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.lyric.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.lyric.viewport().setAutoFillBackground(False)

        self.LYRICS = self.parent().lyrics
        self._last_html = ""
        self.parent().player.positionChanged.connect(self.pos)

    def closeEvent(self, event):
        try:
            self.parent().player.positionChanged.disconnect(self.pos)
        except TypeError:
            pass
        super().closeEvent(event)

    def pos(self, p):
        current = None
        for l in self.LYRICS:
            start, end = l[0].split(" --> ")
            s, e = time_to_ms(start), time_to_ms(end)
            if s <= p <= e:
                current = (s, e, l[1].strip().split("\n")[-1], l[2] if len(l) > 2 else None) # this is a mouthful lol
        if current is None:
            return

        s, e, line, word_times = current
        if word_times:
            done = [htmllib.escape(w) for t, w in word_times if t <= p]
            todo = [htmllib.escape(w) for t, w in word_times if t > p]
        else:
            words = line.split()
            if not words:
                return
            total = sum(len(w) for w in words)
            dur = e - s
            done, todo, acc = [], [], 0
            for w in words:
                word_start = s + dur * acc / total
                (done if word_start <= p else todo).append(htmllib.escape(w))
                acc += len(w)

        new_html = (
            '<p align="center">'
            f'<span style="font-size:18pt; font-weight:700; color:#ffffff;">{" ".join(done)} </span>'
            f'<span style="font-size:18pt; font-weight:700; color:#838383;">{" ".join(todo)}</span>'
            '</p>'
        )
        if new_html != self._last_html: # should lower the lag
            self._last_html = new_html
            self.lyric.setHtml(new_html)
            

        


class OPENwindow(QMainWindow):
    def __init__(self, /, parent):
        super().__init__(parent)
        uic.loadUi(resource_path("OPEN.ui"), self)
        self.BUT.clicked.connect(lambda: self.download(False))
        self.down.clicked.connect(lambda: self.download(True))
        self.BAR.hide()
    def download(self,down):
        self.SONGFOUND.setText("working on it")
        self.INF = download_media(self.TEXT.toPlainText(), down)
        self.INF.ydl.connect(self.dict_found)
        self.INF.songs.connect(self.files_downloaded)
        self.INF.prog.connect(self.PROGRESS)
        self.INF.prcnt.connect(self.PRCNT)
        self.INF.ERRO.connect(self.ERRORFOUND)
        self.INF.start()
    def dict_found(self,info):
        print(info)
        downloadlink = info["url"]
        if downloadlink:
            self.SONGFOUND.setText("SONG FOUND ---> OPENING")
            self.BAR.hide()
            self.parent().player.setSource(QUrl(downloadlink))
            self.parent().player.play()
            self.parent().title = info["title"]
            if "IMAGE" in info.keys():
                img = info["IMAGE"]
                pixmap = QPixmap()
                pixmap.loadFromData(img)
                if not pixmap.isNull():
                    self.parent().scene.clear()
                    item = self.parent().scene.addPixmap(pixmap)
                    self.parent().IMAGE.fitInView(item, Qt.AspectRatioMode.KeepAspectRatio)
            lyr = info["LYRICS"]
            if lyr:
                self.parent().lyrics.clear()
                self.parent().text.clear()
                self.parent().load_lyrics_text(lyr)
    def files_downloaded(self, paths):
        self.BAR.hide()
        main = self.parent()
        start = main.model.rowCount()
        for path in paths:
            main.song_found(path)
        index = main.model.index(start, 0)
        main.MUSIC.setCurrentIndex(index)
        main.playlist_clicked(index)

        self.SONGFOUND.setText("done")
        QMessageBox.information(self, "download finished", f"{len(paths)} song/playlist saved to {self.INF.dir}")
        
    def ERRORFOUND(self, err):
        QMessageBox.information(
            self,
            "AN ERROR OCCURED",
            err
        )
    def PROGRESS(self, prog):
        self.SONGFOUND.setText(prog)
    def PRCNT(self, pr):
        self.BAR.show()
        self.BAR.setValue(pr)

class LYRIC(QWidget):
    def __init__(self, parent):
        super().__init__(parent)
        

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        appdata_dir.mkdir(parents=True, exist_ok=True)
        self.PLAYLIST = appdata_dir / "config.json"
        self.playlists = {} # alr so the idea here that i got is that I am gonna make it save a dictionary with arrays inside of it and the arrays will have the paths to the songs
        self.current_playlist = []
        self.loaded_playlist = ""
        self.title = ""
        uic.loadUi(resource_path("lyrical.ui"), self)
        self.setWindowTitle("JARONA PLAYER")
        self.setFixedSize(self.size())
        self.lyrics = []
        self.atEND = True
        self.loop_ = False
        self.loop_part = False
        self.last_moved = 0
        self.setAcceptDrops(True)
        self.O.clicked.connect(self.OPEN)
        self.ADD.clicked.connect(self.add)
        self.E.clicked.connect(self.CLOSE)
        self.BB.clicked.connect(self.repeat)
        self.OC.clicked.connect(self.STARTSTOP)
        self.L.clicked.connect(self.LYRICS)
        self.SAVE_2.clicked.connect(self.SAVELIST)
        self.RALY.clicked.connect(self.NEWPLAYLIST)
        self.CLEAR.clicked.connect(self.CLEARLIST)
        self.rescan.clicked.connect(self.scan)
        self.LYRICALMODE.clicked.connect(self.LYRICAL)
        self.model = QStandardItemModel()
        self.lmodel = QStandardItemModel()
        self.Lyricslist.setModel(self.lmodel)
        self.Lyricslist.clicked.connect(self.LYRICSSELECTED)
        self.MUSIC.setModel(self.model)
        self.MUSIC.clicked.connect(self.playlist_clicked)
        if self.PLAYLIST.exists():
            with self.PLAYLIST.open("r", encoding="utf-8") as f:
                self.playlists = json.load(f)
        self.LOAD_2.clicked.connect(self.LOADPLAYLISTS)
        self.IMAGE.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.IMAGE.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.scene = QGraphicsScene(self)
        self.IMAGE.setScene(self.scene)
        self.L_2.clicked.connect(self.BACK)
        self.R.clicked.connect(self.FRONT)
        self.LOOP.toggled.connect(self.LOOPTOGGLE)
        self.player = QMediaPlayer()
        self.AB = QRangeSlider(Qt.Orientation.Horizontal, self.Progress.parentWidget())
        g = self.Progress.geometry()
        self.AB.setGeometry(g.x(), g.y() + g.height(), g.width(), 20)
        self.AB.valuesChanged.connect(self.VALUECHANGED)
        self.AB.hide()
        self.LoopPart.hide()
        self.LoopPart.toggled.connect(self.LOOPPART)
        self.end_2.hide()
        self.current_2.hide()
        self.audio_output = QAudioOutput()
        self.player.setAudioOutput(self.audio_output)
        self.audio_output.setVolume(0.8)
        self.player.durationChanged.connect(self.dur)
        self.player.sourceChanged.connect(self.AUDIOOPENNED)
        self.player.positionChanged.connect(self.pos)
        self.player.metaDataChanged.connect(self.check_cover_art)
        self.player.mediaStatusChanged.connect(self.DONE)
        if len(sys.argv) > 1:
            file = [path for path in sys.argv[1:] if path.lower().endswith((".mp3", ".flac", ".wav", ".opus", ".m4a",".webm")) and os.path.isfile(path)]
            self.player.setSource(QUrl.fromLocalFile(file[0]))
            self.player.play()
            lyrical_file = next((Path(file[0]).with_suffix(ext) for ext in [".en.vtt",".en.srt",".vtt",".srt",".webvtt"] if Path(file[0]).with_suffix(ext).exists()), None)
            if lyrical_file:
                with open(lyrical_file, "r", encoding="utf-8") as f:
                    raw = f.read().strip()
                    self.load_lyrics_text(raw)
        self.Progress.sliderMoved.connect(self.seek)
        self.Progress.installEventFilter(self)
        self.AUDIOS.installEventFilter(self)
        self.player.playingChanged.connect(self.PLAYING)
        self.SHUFFLE.clicked.connect(self.shuff)
        self.AUDIOS.sliderMoved.connect(self.seekAUD)
        self.Oset.clicked.connect(self.SETTINGS)
        self.scan()
 #       hwnd = int(self.winId())
 #       user32 = ctypes.windll.user32
 #       user32.RegisterHotKey(hwnd, 1, 0, VK_MEDIA_PLAY_PAUSE)
#        user32.RegisterHotKey(hwnd, 2, 0, VK_MEDIA_NEXT_TRACK)
#        user32.RegisterHotKey(hwnd, 3, 0, VK_MEDIA_PREV_TRACK)

    def load_lyrics_text(self, raw_text: str):
        content = []
        self.lyrics.clear()
        self.lmodel.clear()
    
        if raw_text.startswith("WEBVTT"):
            parts = raw_text.split("\n\n", 1)
            raw_text = parts[1] if len(parts) > 1 else ""
        
        for block in raw_text.strip().split("\n\n"):
            lines = [line.strip() for line in block.splitlines() if line.strip()]
            if not lines:
                continue
            if "-->" not in lines[0]:
                lines.pop(0)
            if len(lines) >= 2 and "-->" in lines[0]:
                timestamp = lines[0].split(" align:")[0].split(" position:")[0]
                start_str, end_str = timestamp.split(" --> ")
                if time_to_ms(end_str) - time_to_ms(start_str) <= 50:
                    continue
                
                pairs = [(raw, re.sub(r"<[^>]+>", "", raw).strip()) for raw in lines[1:]]
                pairs = [(raw, clean) for raw, clean in pairs if clean]
                if not pairs:
                    continue

                raw_last, caption = pairs[-1]
                if not content or content[-1][1] != caption:
                    words = parse_word_timing(raw_last, time_to_ms(start_str))
                    content.append([timestamp, caption, words])

        lyric = ""
        for i in content:
            lyric = i[1].replace("&gt;",">").replace("&lt;","<").replace("&amp;","&").replace("[music]","")
            self.lyrics.append([
                i[0],
                lyric,
                i[2],
            ])
            item = QStandardItem(lyric)
            item.setEditable(False)
            item.setData(i[0], Qt.ItemDataRole.UserRole)
            self.lmodel.appendRow([item])



    def scan(self):
        self.current_playlist.clear()
        self.model.clear()
        self.scanny = scan(Path.home() / "Music") # I used to make it do the entire pc but god did that cause ti to get flooded by unnecessary bs
        self.scanny.song.connect(self.song_found)
        self.scanny.start()

    def song_found(self, pth):
        self.current_playlist.append(pth)
        item = QStandardItem(Path(pth).stem)
        item.setEditable(False)
        item.setData(pth, Qt.ItemDataRole.UserRole)
        self.model.appendRow(item)

    def OPEN(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select Audio File",
            "",
            "Audio Files (*.mp3 *.wav *.ogg *.flac *.m4a *.webm);;All Files (*)"
        )

        if file_path:
            self.player.setSource(QUrl.fromLocalFile(file_path))
            self.player.play()
            lyrical_file = next((Path(file_path).with_suffix(ext) for ext in [".en.vtt",".en.srt",".vtt",".srt",".webvtt"] if Path(file_path).with_suffix(ext).exists()), None)
            if lyrical_file:
                with open(lyrical_file, "r", encoding="utf-8") as f:
                    raw = f.read().strip()
                    self.load_lyrics_text(raw)

    def CLOSE(self):
        self.close()
    def pos(self,pos):
        if self.player.isPlaying():
            self.current.setText(ms_to_time(pos))
            if self.loop_ and self.loop_part:
                s, e = self.AB.value()
                if pos >= e:
                    self.player.setPosition(s)
            if not self.Progress.isSliderDown():
                self.Progress.setValue(pos)
            current = None
            for row, (timing, *_) in enumerate(self.lyrics):
                start, end = timing.split(" --> ")
                if time_to_ms(start) <= pos <= time_to_ms(end):
                    current = row

            if current is not None:
                index = self.lmodel.index(current, 0)
                if index != self.Lyricslist.currentIndex():
                    self.Lyricslist.setCurrentIndex(index)
                    self.Lyricslist.scrollTo(index, QListView.ScrollHint.PositionAtCenter)
                
        
    def dur(self,dur):
        self.Progress.setRange(0, dur)
        self.AB.setRange(0, dur)
        self.AB.setValue((0, dur))
        self.end_2.setText(ms_to_time(dur))
        self.current_2.setText(ms_to_time(0)) # yes i am too lazy to right 00:00 (i just did i am such an idiot lol)
        self.end.setText(ms_to_time(dur))
    def seek(self,pos):
        self.player.setPosition(pos)
    def eventFilter(self, obj, e):
        self.last_moved = 0
        if obj == self.Progress and e.type() == QEvent.Type.MouseButtonPress:
            if e.button() == Qt.MouseButton.LeftButton:
                val = QStyle.sliderValueFromPosition(
                    self.Progress.minimum(),
                    self.Progress.maximum(),
                    int(e.position().x()),
                    self.Progress.width()
                )
                self.Progress.setValue(val)
                self.player.setPosition(val)
        if obj == self.AUDIOS and e.type() == QEvent.Type.MouseButtonPress:
            if e.button() == Qt.MouseButton.LeftButton:
                val = QStyle.sliderValueFromPosition(
                    self.AUDIOS.maximum(),
                    self.AUDIOS.minimum(),
                    int(e.position().y()),
                    self.AUDIOS.height()
                )
                self.AUDIOS.setValue(val)
                percentage = int((val/self.AUDIOS.maximum())*100)
                self.audio_output.setVolume(percentage/100)
                self.AUDIOP.setText(str(percentage) + "%")
        return super().eventFilter(obj, e)
    def repeat(self):
        self.player.setPosition(0)
    def STARTSTOP(self):
        if self.player.isPlaying():
            self.player.pause()
        else:
            self.player.play()
    def LYRICS(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Choose Lyrics File",
            "",
            "Text Files (*.srt *.txt *.vtt);;All Files (*)"
        )
        if file_path:
            content = []
            self.lyrics.clear()
            with open(file_path, "r", encoding="utf-8") as f:
                raw_text = f.read().strip()
                self.load_lyrics_text(raw_text)
    def check_cover_art(self):
        meta = self.player.metaData()
        image = meta.value(QMediaMetaData.Key.CoverArtImage) or meta.value(QMediaMetaData.Key.ThumbnailImage)
        if image and not image.isNull():
            self.scene.clear()
            pixmap = QPixmap.fromImage(image)
            item = self.scene.addPixmap(pixmap)
            self.IMAGE.fitInView(item, Qt.AspectRatioMode.KeepAspectRatio)
    def add(self):
        file_paths, _ = QFileDialog.getOpenFileNames(
                    self,
                    "Select Audio File",
                    "",
                    "Audio Files (*.mp3 *.wav *.ogg *.flac *.m4a *.webm);;All Files (*)"
                )
        for path in file_paths:
            if path:
                self.current_playlist.append(path)
                item = QStandardItem(Path(path).stem)
                item.setEditable(False)
                item.setData(path, Qt.ItemDataRole.UserRole)
                self.model.appendRow(item)
    def playlist_clicked(self, index):
        item = self.model.itemFromIndex(index)
        path = item.data(Qt.ItemDataRole.UserRole)
        if Path(path).exists():
            self.player.setSource(QUrl.fromLocalFile(path))
            self.player.play()
            lyrical_file = next((Path(path).with_suffix(ext) for ext in [".en.vtt",".en.srt",".vtt",".srt",".webvtt"] if Path(path).with_suffix(ext).exists()), None)
            if lyrical_file:
                with open(lyrical_file, "r", encoding="utf-8") as f:
                    raw = f.read().strip()
                    self.load_lyrics_text(raw)
        else:
            QMessageBox.information(
                self,
                "AUDIO FILE MOVED OR DELETED (props)",
                "You probably moved or accidentally deleted the original file at " + path
            )
    def SAVELIST(self):
        if len(self.current_playlist) > 0:
            name, ok = QInputDialog.getText(
                self,
                "NAME OF PLAYLIST",
                "TYPE:"
            )
            if ok and name:
                stripped = name.strip()
                self.playlists[stripped] = self.current_playlist
                with self.PLAYLIST.open("w", encoding="utf-8") as f:
                    json.dump(self.playlists, f, indent=4)
        else:
            QMessageBox.information(self, "NO MUSIC FOUND", "ADD MUSIC TO THE PLAYLIST THEN SAVE")
    def load_playlist(self, playlist_name: str):
        if playlist_name in self.playlists:
            self.model.clear()
            self.current_playlist = list(self.playlists[playlist_name])
            for file_path in self.current_playlist:
                item = QStandardItem(Path(file_path).stem)
                item.setEditable(False)
                item.setData(file_path, Qt.ItemDataRole.UserRole)
                self.model.appendRow(item)
    def LOADPLAYLISTS(self):
        if self.playlists:
            names = list(self.playlists.keys())
            choice, ok = QInputDialog.getItem(
                self,
                "Choose a saved playlist",
                "Choose a playlist",
                names,
                0,
                False
            )
            if choice and ok:
                self.load_playlist(choice)
                self.loaded_playlist = choice
    def CLEARLIST(self):
        res = QMessageBox.question(
            self,
            "You sure you wanna delete this list?",
            "Delete?"
        )
        match res:
            case QMessageBox.StandardButton.Yes:
                self.current_playlist.clear()
                self.model.clear()
                if self.loaded_playlist:
                    del self.playlists[self.loaded_playlist]
                    self.loaded_playlist = ""
                    with self.PLAYLIST.open("w", encoding="utf-8") as f:
                        json.dump(self.playlists, f, indent=4)
    def NEWPLAYLIST(self):
        self.current_playlist.clear()
        self.model.clear()
        self.loaded_playlist = ""
    def BACK(self):
        if self.player.position() > 1000:
            self.player.setPosition(0)
        else:
            index = self.MUSIC.currentIndex().row()-1
            if index > -1:
                item = self.model.item(index)
                self.player.setSource(QUrl.fromLocalFile(item.data(Qt.ItemDataRole.UserRole)))
                path = item.data(Qt.ItemDataRole.UserRole)
                if Path(path).exists():
                    self.player.setSource(QUrl.fromLocalFile(path))
                    self.player.play()
                    lyrical_file = next((Path(path).with_suffix(ext) for ext in [".en.vtt",".en.srt",".vtt",".srt",".webvtt"] if Path(path).with_suffix(ext).exists()), None)
                    if lyrical_file:
                        with open(lyrical_file, "r", encoding="utf-8") as f:
                            raw = f.read().strip()
                            self.load_lyrics_text(raw)
                else:
                    QMessageBox.information(
                        self,
                        "AUDIO FILE MOVED OR DELETED (props)",
                        "You probably moved or accidentally deleted the original file at " + path
                    )
            else:
                self.player.setPosition(0)
    def FRONT(self):
        index = self.MUSIC.currentIndex().row()+1
        if 0 <= index < self.model.rowCount():
            item = self.model.item(index)
            self.MUSIC.setCurrentIndex(self.model.indexFromItem(item))
            path = item.data(Qt.ItemDataRole.UserRole)
            if Path(path).exists():
                self.player.setSource(QUrl.fromLocalFile(path))
                self.player.play()
                lyrical_file = next((Path(path).with_suffix(ext) for ext in [".en.vtt",".en.srt",".vtt",".srt",".webvtt"] if Path(path).with_suffix(ext).exists()), None)
                if lyrical_file:
                    with open(lyrical_file, "r", encoding="utf-8") as f:
                        raw = f.read().strip()
                        self.load_lyrics_text(raw)
            else:
                QMessageBox.information(
                    self,
                    "AUDIO FILE MOVED OR DELETED (props)",
                    "You probably moved or accidentally deleted the original file at " + path
                )
                self.FRONT()
        else:
            self.player.stop()
    def LOOPTOGGLE(self, crnt):
        self.loop_ = crnt
        self.LoopPart.setVisible(crnt)
        self.AB.setVisible(crnt and self.loop_part)
        self.end_2.setVisible(crnt and self.loop_part)
        self.current_2.setVisible(crnt and self.loop_part)
    def DONE(self, status):
        if status == QMediaPlayer.MediaStatus.EndOfMedia:
            if self.loop_:
                self.player.setPosition(0)
                self.player.play()
            else:
                self.FRONT()
    def shuff(self):
        if self.current_playlist:
            random.shuffle(self.current_playlist)
            self.model.clear()
            for path in self.current_playlist:
                item = QStandardItem(Path(path).stem)
                item.setEditable(False)
                item.setData(path, Qt.ItemDataRole.UserRole)
                self.model.appendRow(item)
    def seekAUD(self,pos):
        percentage = int((pos/self.AUDIOS.maximum())*100)
        self.audio_output.setVolume(percentage/100)
        self.AUDIOP.setText(str(percentage) + "%")
    def AUDIOOPENNED(self):
        fullname = self.player.source().path().split("/").pop(-1).split(".")
        del fullname[-1]
        if self.player.source().isLocalFile():
            self.title = ""
            self.setWindowTitle("".join(fullname))
        elif self.title:
            self.setWindowTitle(self.title)
    def PLAYING(self,state):
        match state:
            case False:
                self.OC.setText("▷")
                self.setWindowTitle("JARONA PLAYER")
            case True:
                self.OC.setText("||")
                self.AUDIOOPENNED()
    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
        else:
            event.ignore()
    def dropEvent(self, event):
        files = [
            url.toLocalFile()
            for url in event.mimeData().urls()
            if url.toLocalFile().lower().endswith((".mp3", ".wav", ".ogg" ,".flac" ,".m4a",".webm"))
            and os.path.isfile(url.toLocalFile())
        ]
        if files:
            for path in files:
                self.current_playlist.append(path)
                item = QStandardItem(Path(path).stem)
                item.setEditable(False)
                item.setData(path, Qt.ItemDataRole.UserRole)
                self.model.appendRow(item)
            self.player.setSource(QUrl.fromLocalFile(files[0]))
            self.player.play()
            lyrical_file = next((Path(path).with_suffix(ext) for ext in [".en.vtt",".en.srt",".vtt",".srt",".webvtt"] if Path(path).with_suffix(ext).exists()), None)
            if lyrical_file:
                with open(lyrical_file, "r", encoding="utf-8") as f:
                    raw = f.read().strip()
                    self.load_lyrics_text(raw)
    def SETTINGS(self):
        oset = OPENwindow(self)
        oset.show()
    def LYRICAL(self):
        self.LYRIC = LYRICSwindow(self)
        self.LYRIC.show()
    def LOOPPART(self, crnt):
        self.loop_part = crnt
        self.AB.setVisible(crnt)
        self.end_2.setVisible(crnt)
        self.current_2.setVisible(crnt)
    def VALUECHANGED(self,val):
        s, e = val
        current_2_pos = QStyle.sliderPositionFromValue(
            int(self.AB.minimum()),
            int(self.AB.maximum()),
            s,
            int(self.AB.width())
        )
        end_2_pos = QStyle.sliderPositionFromValue(
            int(self.AB.minimum()),
            int(self.AB.maximum()),
            e,
            int(self.AB.width())
        )
        self.current_2.move(current_2_pos + 5, self.current_2.y())
        self.current_2.setText(ms_to_time(s))
        self.end_2.move(end_2_pos - 5, self.end_2.y())
        self.end_2.setText(ms_to_time(e))
    def LYRICSSELECTED(self, item):
        s, _ = item.data(Qt.ItemDataRole.UserRole).split("-->")
        self.player.setPosition(time_to_ms(s))
#    def _poll_media_keys(self):
#        if self._user32.GetAsyncKeyState(VK_MEDIA_PLAY_PAUSE) & 0x0001:
#            self.STARTSTOP()
#        if self._user32.GetAsyncKeyState(VK_MEDIA_NEXT_TRACK) & 0x0001:
#            self.FRONT()
#        if self._user32.GetAsyncKeyState(VK_MEDIA_PREV_TRACK) & 0x0001:
#            self.BACK()
                








app = QApplication(sys.argv)
app.setWindowIcon(QIcon(resource_path("JARONA.png")))
window = MainWindow()
window.show()
sys.exit(app.exec())
