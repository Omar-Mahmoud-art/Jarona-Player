import sys
from PyQt6 import uic
from PyQt6.QtGui import QPixmap
from PyQt6.QtCore import QUrl, QEvent, Qt
from PyQt6.QtMultimedia import QAudioOutput, QMediaPlayer, QMediaMetaData
from PyQt6.QtWidgets import QApplication, QMainWindow, QPushButton, QVBoxLayout, QWidget, QFileDialog, QStyle, QGraphicsScene


# what i did:
# alr so here is everything i made so far as of 12/15/2026:
# 1. I made the UI with qt designer
# 2. I used qt multi media to import audio (with embedded meta data such as images)
# what i need to do:
# 1. make a playlist system
# 2. make all the buttons work
# 3. give it better UI
# 4. Add a sorta transparent playing thing
# 5. maybe even add a music visualizer? (idk if possible in qt but I AM LEARNING!!!!!)
# 6. Make sorta "scan pc for music" option that shows all the music on your pc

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

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        uic.loadUi("lyrical.ui", self)
        self.lyrics = []
        self.atEND = True
        self.last_moved = 0
        self.O.clicked.connect(self.OPEN)
        self.E.clicked.connect(self.CLOSE)
        self.BB.clicked.connect(self.repeat)
        self.OC.clicked.connect(self.STARTSTOP)
        self.L.clicked.connect(self.LYRICS)
        self.text.verticalScrollBar().valueChanged.connect(self.slide)
        self.IMAGE.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.IMAGE.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.scene = QGraphicsScene(self)
        self.IMAGE.setScene(self.scene)
        self.player = QMediaPlayer()
        self.audio_output = QAudioOutput()
        self.player.setAudioOutput(self.audio_output)
        self.audio_output.setVolume(0.8)
        self.player.durationChanged.connect(self.dur)
        self.player.positionChanged.connect(self.pos)
        self.player.metaDataChanged.connect(self.check_cover_art)
        self.Progress.sliderMoved.connect(self.seek)
        self.Progress.installEventFilter(self)

    def OPEN(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select Audio File",
            "",  # Starting directory ("" opens the default/last used folder)
            "Audio Files (*.mp3 *.wav *.ogg *.flac *.m4a);;All Files (*)"
        )

        # Check if the user actually selected a file (didn't click Cancel)
        if file_path:
            self.player.setSource(QUrl.fromLocalFile(file_path))
            self.player.play()

    def CLOSE(self):
        sys.exit(app.exec())
    def pos(self,pos):
        if self.player.isPlaying():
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
            pixmap = QPixmap.fromImage(image)
            item = self.scene.addPixmap(pixmap)
            self.IMAGE.fitInView(item, Qt.AspectRatioMode.KeepAspectRatio)
                    






app = QApplication(sys.argv)
window = MainWindow()
window.show()
sys.exit(app.exec())
