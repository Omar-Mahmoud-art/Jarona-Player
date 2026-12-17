import sys
import os
import random
import json
from pathlib import Path
from PyQt6 import uic
from PyQt6.QtGui import QPixmap, QStandardItem, QStandardItemModel, QPainter, QColor
from PyQt6.QtCore import QUrl, QEvent, Qt, QThread, pyqtSignal
from PyQt6.QtMultimedia import QAudioOutput, QMediaPlayer, QMediaMetaData, QAudioBufferOutput
from PyQt6.QtWidgets import QApplication, QMainWindow, QPushButton, QVBoxLayout, QWidget, QFileDialog, QStyle, QGraphicsScene, QListView, QInputDialog, QMessageBox


# what i did:
# alr so here is everything i made so far as of 12/17/2026:
# 1. I made the UI with qt designer
# 2. I used qt multi media to import audio (with embedded meta data such as images)
# 3. all the buttons work now
# 4. I added playlist functionality
# 5. I added loop functionality
# 6. Make sorta "scan pc for music" option that shows all the music on your pc
# 7. add a volume option (shoulda done that since the beginning)
# 8. add a shuffle button
# what i need to do:
# 1. give it better UI
# 2. Add a sorta transparent playing thing
# 3. maybe even add a music visualizer? (idk if possible in qt but I AM LEARNING!!!!!)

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
                if Path(f).suffix.lower() in [".mp3", ".wav", ".ogg"]:
                    self.song.emit(os.path.join(root,f))
        self.done.emit()

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        appdata_dir.mkdir(parents=True, exist_ok=True)
        self.PLAYLIST = appdata_dir / "config.json"
        self.playlists = {} # alr so the idea here that i got is that I am gonna make it save a dictionary with arrays inside of it and the arrays will have the paths to the songs
        self.current_playlist = []
        self.loaded_playlist = ""
        uic.loadUi(resource_path("lyrical.ui"), self)
        self.lyrics = []
        self.atEND = True
        self.loop_ = False
        self.last_moved = 0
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
        self.model = QStandardItemModel()
        self.MUSIC.setModel(self.model)
        self.MUSIC.clicked.connect(self.playlist_clicked)
        if self.PLAYLIST.exists():
            with self.PLAYLIST.open("r", encoding="utf-8") as f:
                self.playlists = json.load(f)
        self.LOAD_2.clicked.connect(self.LOADPLAYLISTS)
        self.text.verticalScrollBar().valueChanged.connect(self.slide)
        self.IMAGE.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.IMAGE.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.scene = QGraphicsScene(self)
        self.IMAGE.setScene(self.scene)
        self.L_2.clicked.connect(self.BACK)
        self.R.clicked.connect(self.FRONT)
        self.LOOP.toggled.connect(self.LOOPTOGGLE)
        self.player = QMediaPlayer()
        self.audio_output = QAudioOutput()
        self.player.setAudioOutput(self.audio_output)
        self.audio_output.setVolume(0.8)
        self.player.durationChanged.connect(self.dur)
        self.player.positionChanged.connect(self.pos)
        self.player.metaDataChanged.connect(self.check_cover_art)
        self.player.mediaStatusChanged.connect(self.DONE)
        self.Progress.sliderMoved.connect(self.seek)
        self.Progress.installEventFilter(self)
        self.SHUFFLE.clicked.connect(self.shuff)
        self.AUDIOS.sliderMoved.connect(self.seekAUD)
        self.scan()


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
            "Audio Files (*.mp3 *.wav *.ogg *.flac *.m4a);;All Files (*)"
        )

        if file_path:
            self.player.setSource(QUrl.fromLocalFile(file_path))
            self.player.play()

    def CLOSE(self):
        sys.exit(app.exec())
    def pos(self,pos):
        if self.player.isPlaying():
            self.current.setText(ms_to_time(pos))
            if not self.Progress.isSliderDown():
                self.Progress.setValue(pos)
            for lines in self.lyrics:
                duration = lines[0]
                text = lines[1]
                starttimestr, endtimestr = duration.split(" --> ")
                starttime = time_to_ms(starttimestr)
                endtime = time_to_ms(endtimestr)
                if pos < starttime or pos > endtime:
                    continue
                else:
                    if self.text.toPlainText() != text:
                        self.text.setText(text)
                    if self.atEND:
                        scrollbar = self.text.verticalScrollBar()
                        scrollbar.setValue(scrollbar.maximum())

    def slide(self):
        scrollbar = self.text.verticalScrollBar()
        if scrollbar.value() == scrollbar.maximum():
            self.atEND = True
        else:
            self.atEND = False
        
    def dur(self,dur):
        self.Progress.setRange(0, dur)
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
        return super().eventFilter(obj, e)
    def repeat(self):
        self.player.setPosition(0)
    def STARTSTOP(self):
        if self.player.isPlaying():
            self.player.pause()
            self.OC.setText("▷")
        else:
            self.player.play()
            self.OC.setText("||")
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
            for block in raw_text.split("\n\n"):
                lines = [line.strip() for line in block.splitlines() if line.strip()]
                if lines:
                    lines.pop(0)
                    content.append(lines)
            lyric = ""
            for i in content:
                lyric += (i[1] + "\n")
                liste = [i[0], lyric]
                self.lyrics.append(liste)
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
                    "Audio Files (*.mp3 *.wav *.ogg *.flac *.m4a);;All Files (*)"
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
        self.player.setSource(QUrl.fromLocalFile(item.data(Qt.ItemDataRole.UserRole)))
        self.player.play()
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
                self.MUSIC.setCurrentIndex(self.model.indexFromItem(item))
                self.player.play()
            else:
                self.player.setPosition(0)
    def FRONT(self):
        index = self.MUSIC.currentIndex().row()+1
        if 0 <= index < self.model.rowCount():
            item = self.model.item(index)
            self.MUSIC.setCurrentIndex(self.model.indexFromItem(item))
            self.player.setSource(QUrl.fromLocalFile(item.data(Qt.ItemDataRole.UserRole)))
            self.player.play()
        else:
            self.player.stop()
    def LOOPTOGGLE(self, crnt):
        self.loop_ = crnt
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








app = QApplication(sys.argv)
window = MainWindow()
window.show()
sys.exit(app.exec())
