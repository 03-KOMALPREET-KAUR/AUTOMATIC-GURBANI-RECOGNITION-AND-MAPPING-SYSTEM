import tkinter as tk
from tkinter import ttk
import speech_recognition as sr
import threading
import time

from new import load_verses, VerseMatcher

guru_matcher = VerseMatcher(load_verses("verses/guru_granth_sahib.txt"))

recognizer = sr.Recognizer()

recognizer.pause_threshold = 0.5
recognizer.dynamic_energy_threshold = True

mic = sr.Microphone()
stop_listening = None


def process_text(spoken_text):
    match_start = time.time()

    matches = guru_matcher.find_next_line(spoken_text)

    match_end = time.time()
    match_time = match_end - match_start
    result_box.delete("1.0", tk.END)

    if matches:

        for res in matches:

            result_box.insert(tk.END, f"Detected: {spoken_text}\n", "header")
            result_box.insert(tk.END, f"{res['paragraph']}\n", "content")

            start = result_box.search(res["matched_line"], "1.0", tk.END)

            if start:

                end = f"{start}+{len(res['matched_line'])}c"

                result_box.tag_add("highlight", start, end)
                result_box.tag_config("highlight", background="#dcf8c6", foreground="black")

    else:

        result_box.insert(tk.END, "Listening... (No match found yet)")

    return match_time



def callback(recognizer, audio):

    try:

        total_start = time.time()
        sr_start = time.time()

        spoken_text = recognizer.recognize_google(audio, language="pa-IN")

        sr_end = time.time()
        sr_time = sr_end - sr_start

        def gui_update():
            match_time = process_text(spoken_text)

            total_end = time.time()
            total_time = total_end - total_start

            print("\n=========== PERFORMANCE ===========")
            print(f"Speech Recognition Time : {sr_time:.3f} sec")
            print(f"Verse Matching Time     : {match_time:.3f} sec")
            print(f"Total Processing Time   : {total_time:.3f} sec")
            print("===================================\n")

        app.after(0, gui_update)

    except Exception:
        pass



def start_listening():

    global stop_listening

    status_label.config(text="● LIVE TRACKING ACTIVE", fg="red")

    with mic as source:
        recognizer.adjust_for_ambient_noise(source, duration=0.5)

    stop_listening = recognizer.listen_in_background(mic, callback)



def stop_listening_func():

    global stop_listening

    if stop_listening:

        stop_listening(wait_for_stop=False)
        stop_listening = None

        status_label.config(text="Stopped", fg="gray")

app = tk.Tk()

app.title("Automatic gurbani recitation and mapping system")
app.geometry("700x550")


tk.Button(
    app,
    text="▶️ START TRACKING",
    command=start_listening,
    font=("Arial", 11, "bold")
).pack(pady=10)


tk.Button(
    app,
    text="⏹️ STOP",
    command=stop_listening_func
).pack()


result_box = tk.Text(
    app,
    height=20,
    width=70,
    font=("Raavi", 12),
    padx=10,
    pady=10
)

result_box.pack(pady=20)

result_box.tag_config("header", foreground="blue", font=("Arial", 10, "italic"))


status_label = tk.Label(app, text="Ready", fg="green")
status_label.pack()
app.mainloop()
