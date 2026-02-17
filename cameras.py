import tkinter as tk
from PIL import Image, ImageTk
import cv2
from typing import Optional, Tuple, Any

class WebcamCapture:
    """Captura frames de una webcam con OpenCV."""
    def __init__(self, device_index: int = 0, width: Optional[int]= None, height: Optional[int] = None):
        self.device_index = device_index
        self.width = width
        self.height = height
        self.cap: Optional[cv2.VideoCapture] = None

    def open(self) -> bool:
        self.cap = cv2.VideoCapture(self.device_index)
        if not self.cap.isOpened():
            self.cap = None
            return False

        if self.width is not None:
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
        if self.height is not None:
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)

        return True

    def read_frame(self):
        """Devuelve (ok, frame_bgr)."""
        if self.cap is None:
            return False, None
        ok, frame = self.cap.read()
        return ok, frame

    def release(self) -> None:
        if self.cap is not None:
            self.cap.release()
            self.cap = None


class WebcamViewer(tk.Frame):
    """Widget Tkinter para visualizar una webcam en tiempo real."""
    def __init__(self, master, device_index: int = 0, fps: int = 30, width: Optional[int]= None, height: Optional[int] = None):
        super().__init__(master)

        self.fps = max(1, int(fps))
        self.delay_ms = int(1000 / self.fps)

        self.cam = WebcamCapture(device_index=device_index, width=width, height=height)

        self.label = tk.Label(self)
        self.label.pack()

        self._running = False
        self._job_id = None
        self._imgtk = None  # mantener referencia para que Tk no la recoja

    def start(self) -> bool:
        if self._running:
            return True

        if not self.cam.open():
            return False

        self._running = True
        self._update_loop()
        return True

    def stop(self) -> None:
        self._running = False
        if self._job_id is not None:
            try:
                self.after_cancel(self._job_id)
            except Exception:
                pass
            self._job_id = None

        self.cam.release()

    def _update_loop(self) -> None:
        if not self._running:
            return

        ok, frame_bgr = self.cam.read_frame()
        if ok and frame_bgr is not None:
            # OpenCV -> RGB
            frame_rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)

            # Convertir a imagen para Tkinter
            img = Image.fromarray(frame_rgb)
            self._imgtk = ImageTk.PhotoImage(image=img)

            self.label.configure(image=self._imgtk)

        # reprogramar siguiente frame
        self._job_id = self.after(self.delay_ms, self._update_loop)