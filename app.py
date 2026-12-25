import tkinter as tk
from tkinter import ttk
import time, threading, queue, math
from monitor import Monitor, measurements

ink = "#153f38"
mint = "#d6f3df"
paper = "#f7f7ef"
gold = "#ffbd76"
muted = "#526d64"


def clock(s):
    return "%02d:%02d:%02d" % (s // 3600, s // 60 % 60, s % 60)


def camera(stop, q, index):
    cap = None
    try:
        import cv2
        import mediapipe as mp
        from PIL import Image

        cap = cv2.VideoCapture(index)
        if not cap.isOpened():
            raise RuntimeError("Check camera permission or try another camera.")
        with (
            mp.solutions.pose.Pose(model_complexity=1) as pose,
            mp.solutions.face_mesh.FaceMesh() as mesh,
        ):
            while not stop.is_set():
                ok, img = cap.read()
                if not ok:
                    raise RuntimeError("No video. Close other camera apps and retry.")
                h, w = img.shape[:2]
                rgb = cv2.cvtColor(
                    cv2.resize(img, (640, round(h * 640 / w))), cv2.COLOR_BGR2RGB
                )
                h, w = rgb.shape[:2]
                body = pose.process(rgb).pose_landmarks
                faces = mesh.process(rgb).multi_face_landmarks
                m = measurements(
                    body.landmark if body else None,
                    faces[0].landmark if faces else None,
                    w,
                    h,
                )
                if m:
                    a, b = [
                        (int(body.landmark[i].x * w), int(body.landmark[i].y * h))
                        for i in (11, 12)
                    ]
                    cv2.line(rgb, a, b, (175, 250, 196), 2)
                    for pt in (a, b):
                        cv2.circle(rgb, pt, 6, (255, 190, 112), -1)
                if not q.full():
                    q.put((m, Image.fromarray(cv2.flip(rgb, 1))))
                stop.wait(0.035)
    except Exception as err:
        q.put(str(err))
    finally:
        if cap is not None:
            cap.release()


class App:
    def __init__(self, r):
        self.r = r
        r.title("DeskBloom  •  Sitting & break monitor")
        r.configure(bg=paper)
        r.resizable(False, False)
        self.mode = None
        self.popup = None
        self.live = Monitor()
        self.m = self.live
        self.until = 0
        self.latest = None
        self.stop = threading.Event()
        self.font = "Segoe UI"

        def label(parent, text, size=14, color=ink, bold=False):
            z = tk.Label(
                parent,
                text=text,
                font=(self.font, -size, "bold" if bold else "normal"),
                fg=color,
                bg=parent["bg"],
                anchor="w",
            )
            z.pack(fill="x")
            return z

        self.label = label

        def bar(parent, bg=paper, pad=0):
            z = tk.Frame(parent, bg=bg)
            z.pack(fill="x", pady=pad)
            return z

        self.bar = bar

        def button(parent, text, cmd, bg=ink, fg="white"):
            z = tk.Button(
                parent,
                text=text,
                command=cmd,
                bg=bg,
                fg=fg,
                relief="flat",
                bd=0,
                cursor="hand2",
                font=(self.font, -14, "bold"),
                padx=15,
                pady=9,
            )
            z.pack(side="left", padx=(0, 8))
            return z

        self.button = button
        box = tk.Frame(r, bg=paper, padx=26, pady=18)
        box.pack()
        top = bar(box)
        tk.Label(
            top, text="✿  DeskBloom", font=(self.font, -26, "bold"), bg=paper, fg=ink
        ).pack(side="left")
        self.state = tk.Label(
            top,
            text="CAMERA OFF",
            font=(self.font, -12, "bold"),
            bg=mint,
            fg=ink,
            padx=12,
            pady=6,
        )
        self.state.pack(side="right")
        mid = bar(box, pad=16)
        left = tk.Frame(mid, bg=paper)
        left.pack(side="left")
        self.canvas = tk.Canvas(
            left, width=480, height=320, bg=ink, highlightthickness=0
        )
        self.canvas.pack()
        self.art()
        controls = bar(left, pad=9)
        self.start = button(controls, "Start camera", lambda: self.switch("live"))
        self.setbtn = button(controls, "Set seated position", self.calibrate, mint, ink)
        self.demo = button(
            controls, "Try demo", lambda: self.switch("demo"), "#e5e9df", ink
        )
        right = tk.Frame(mid, width=330, height=378, bg="white", padx=20, pady=15)
        right.pack(side="right", padx=(18, 0))
        right.pack_propagate(False)
        label(right, "CURRENT SITTING TIME", 12, muted, True)
        self.timer = label(right, "00:00:00", 42, ink, True)
        self.progress = tk.Canvas(
            right, width=290, height=7, bg="#e8eee8", highlightthickness=0
        )
        self.progress.pack(pady=7)
        self.next = label(right, "", 14)
        self.stats = label(right, "", 14, muted)
        tk.Frame(right, height=1, bg="#e1eae3").pack(fill="x", pady=13)
        self.rows = []
        for name in ["Position", "Posture", "Face"]:
            row = bar(right, "white", 6)
            val = tk.Label(row, bg="white", fg=ink, font=(self.font, -15, "bold"))
            val.pack(side="right")
            label(row, name, 15, muted)
            self.rows.append(val)
        self.restbtn = button(
            bar(right, "white", 9), "Take a break", self.rest, gold, ink
        )
        self.tip = label(box, "", 15, ink, True)
        self.tip.configure(bg=mint, padx=14, pady=12, wraplength=790)
        prefs = bar(box, pad=12)

        def select(name, values):
            tk.Label(prefs, text=name, fg=ink, bg=paper, font=(self.font, -14)).pack(
                side="left"
            )
            v = ttk.Combobox(prefs, values=values, state="readonly", width=5)
            v.current(0)
            v.pack(side="left", padx=(6, 18))
            return v

        self.interval = select(
            "Remind after (min)", [30, 10, 15, 20, 25, 45, 60, 90, 120]
        )
        self.duration = select("Break (min)", [2, 1, 3, 5, 10])
        self.device = select("Camera", [0, 1, 2, 3])
        self.sound = tk.BooleanVar(value=True)
        tk.Checkbutton(prefs, text="Sound", variable=self.sound, bg=paper, fg=ink).pack(
            side="left"
        )
        label(
            box,
            "Video stays on this device. Sitting and fatigue cues are estimates. Session totals clear when you quit.",
            13,
            muted,
        )
        r.protocol("WM_DELETE_WINDOW", self.quit)
        self.tick()

    def art(self, caption="Camera is off"):
        c = self.canvas
        c.delete("all")
        for i in range(8):
            a = i * math.pi / 4
            x, y = 240 + 39 * math.cos(a), 128 + 39 * math.sin(a)
            c.create_oval(x - 25, y - 25, x + 25, y + 25, fill=mint, outline="")
        c.create_oval(209, 97, 271, 159, fill=gold, outline="")
        for x in (230, 250):
            c.create_oval(x - 2, 119, x + 2, 126, fill=ink, outline="")
        c.create_arc(
            229, 122, 251, 140, start=205, extent=130, style="arc", outline=ink, width=2
        )
        c.create_text(
            240, 231, text=caption, fill="white", font=(self.font, -21, "bold")
        )
        c.create_text(
            240,
            265,
            text="Keep your face and both shoulders in view.",
            fill=mint,
            font=(self.font, -15),
        )

    def quit(self):
        self.stop.set()
        self.r.destroy()

    def switch(self, mode):
        self.stop.set()
        self.dismiss()
        self.mode = None if self.mode == mode else mode
        if hasattr(self, "error"):
            del self.error
        self.values = ("—", "—", "—")
        self.latest = None
        self.until = 0
        self.last = self.begin = time.monotonic()
        self.m = self.live
        self.live.base = None
        self.live.away = self.live.closed = self.live.opened = self.live.lean = 0
        self.start.config(text="Stop camera" if self.mode == "live" else "Start camera")
        self.demo.config(text="End demo" if self.mode == "demo" else "Try demo")
        self.device.config(state="disabled" if self.mode == "live" else "readonly")
        self.state.config(
            text={
                None: "CAMERA OFF",
                "live": "CAMERA ON",
                "demo": "SIMULATED  •  25 s CYCLE",
            }[self.mode]
        )
        self.art()
        if self.mode == "live":
            self.art("Opening camera…")
            self.stop = threading.Event()
            self.q = queue.Queue(1)
            threading.Thread(
                target=camera,
                args=(self.stop, self.q, int(self.device.get())),
                daemon=True,
            ).start()
        elif self.mode:
            self.m = Monitor()
            self.m.base = (200, 200, 0.5, 0, 0, 0.3, 0.1, None)

    def calibrate(self):
        if self.latest and self.mode == "live":
            self.m.base = self.latest
            self.m.closed = self.m.opened = self.m.lean = 0
            self.dismiss()

    def dismiss(self):
        if self.popup:
            self.popup.destroy()
            self.popup = None

    def snooze(self):
        self.m.cooldown = 300
        self.m.snooze = self.m.streak + (5 if self.mode == "demo" else 300)
        self.dismiss()

    def rest(self):
        self.dismiss()
        if self.until:
            self.until = 0
            self.m.cooldown = 30
        else:
            self.until = time.monotonic() + (
                6 if self.mode == "demo" else int(self.duration.get()) * 60
            )
            self.art("Break in progress")

    def alert(self, msg):
        if self.popup:
            return
        if self.sound.get():
            self.r.bell()
        p = self.popup = tk.Toplevel(self.r, bg=paper, padx=22, pady=20)
        p.title("DeskBloom reminder")
        p.attributes("-topmost", True)
        p.protocol("WM_DELETE_WINDOW", self.snooze)
        self.label(
            p,
            "Demo reminder" if self.mode == "demo" else "A moment for you",
            22,
            ink,
            True,
        )
        self.label(p, msg, 16).configure(wraplength=360, pady=12)
        line = self.bar(p)
        self.button(line, "Take a break", self.rest)
        self.button(
            line,
            "Snooze 5 s" if self.mode == "demo" else "Snooze 5 min",
            self.snooze,
            mint,
            ink,
        )

    def tick(self):
        now = time.monotonic()
        demo = self.mode == "demo"
        cyc = 25 if demo else int(self.interval.get()) * 60
        length = 6 if demo else int(self.duration.get()) * 60
        m = self.m
        tip = "Start the camera, sit upright with eyes open, then set your seated position."
        if self.until and now >= self.until:
            self.until = 0
            m.rest()
            if self.sound.get():
                self.r.bell()
        data = None
        if demo:
            phase = (now - self.begin) % 25
            caption = (
                "Seated"
                if phase < 6 or phase >= 15
                else "Head lowered"
                if phase < 12
                else "Eyes closed"
            )
            data = (
                200,
                200,
                0.3 if 6 <= phase < 12 else 0.5,
                0,
                0,
                0.04 if 12 <= phase < 15 else 0.3,
                0.1,
                None,
            )
            if not self.until:
                self.art("Demo  /  " + caption)
            tip = "Simulated readings only. Watch for an eye closure reminder and a sitting reminder."
        elif self.mode:
            tip = (
                "Sit upright with eyes open, then click Set seated position."
                if not m.base
                else "Tracking locally. Keep the camera fixed and recalibrate if you move it."
            )
            if not self.q.empty():
                item = self.q.get()
                if isinstance(item, str):
                    self.switch("live")
                    self.error = item
                else:
                    data, img = item
                    if not self.until:
                        from PIL import ImageTk

                        img.thumbnail((480, 320))
                        self.frame = ImageTk.PhotoImage(img)
                        self.canvas.delete("all")
                        self.canvas.create_image(240, 160, image=self.frame)
            else:
                data = False
        if not self.mode:
            tip = getattr(self, "error", tip)
            self.values = ("—", "—", "—")
        elif self.until:
            self.values = ("On break", "—", "—")
            tip = "Step away and stretch. Session resumes in " + clock(
                math.ceil(self.until - now)
            )
            self.last = now
        elif data is not False:
            self.latest = data
            *self.values, warning = m.step(data, now - self.last, cyc, length)
            self.last = now
            if warning:
                self.alert(warning)
            if m.away:
                self.dismiss()
        elif now - self.last > 3:
            self.latest = None
            self.values = ("Waiting for video", "—", "—")
            tip = "No frames received. Check camera access if this continues."
        if m.away and not self.until:
            tip = (
                "Standing or out of view. Break counts after "
                + clock(length - m.away)
                + " more."
            )
        self.tip.config(text=tip)
        self.setbtn.config(
            state="normal"
            if self.mode == "live" and self.latest and not self.until
            else "disabled"
        )
        self.restbtn.config(
            text="End break early" if self.until else "Take a break",
            state="normal" if m.base else "disabled",
        )
        for row, value in zip(self.rows, self.values):
            row.config(text=value)
        self.timer.config(text=clock(m.streak))
        self.stats.config(
            text=f"Session  {clock(m.total)}     •     Breaks  {m.breaks}"
        )
        due = max(m.snooze, cyc)
        self.next.config(
            text="Next break in " + clock(max(0, math.ceil(due - m.streak)))
        )
        self.progress.delete("all")
        self.progress.create_rectangle(
            0, 0, 290 * min(1, m.streak / due), 7, fill="#379a71", outline=""
        )
        self.r.after(80, self.tick)


if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()
