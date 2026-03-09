import cv2
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import os
import csv
from PIL import Image, ImageTk
import numpy as np

class CameraEmotionLogger:
    def __init__(self):
        self.camera = cv2.VideoCapture(0)
        self.current_image = None
        self.is_capturing = True
        
        # Load face detection classifier
        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )
        
        # Create directories if they don't exist
        self.image_dir = "images"
        if not os.path.exists(self.image_dir):
            os.makedirs(self.image_dir)
            
        # Create CSV file if it doesn't exist
        self.csv_path = "emotion_log.csv"
        if not os.path.exists(self.csv_path):
            with open(self.csv_path, 'w', newline='') as file:
                writer = csv.writer(file)
                writer.writerow(['DateTime', 'Image Name', 'Image Path', 'Emotion'])

        # Main window setup
        self.root = tk.Tk()
        self.root.title("Camera Emotion Logger")
        
        # Set window size
        window_width = 700
        window_height = 600
        
        # Get screen dimensions
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        
        # Calculate position for center of screen
        center_x = int((screen_width/2) - (window_width/2))
        center_y = int((screen_height/2) - (window_height/2))
        
        # Set the position of the window to the center of the screen
        self.root.geometry(f'{window_width}x{window_height}+{center_x}+{center_y}')
        
        # Ensure window comes to front and gets focus
        self.root.lift()
        self.root.focus_force()
        
        # Camera preview
        self.preview_label = tk.Label(self.root)
        self.preview_label.pack(padx=10, pady=10, expand=True)
        
        # Capture button
        self.capture_btn = tk.Button(self.root, text="Capture", command=self.capture_image)
        self.capture_btn.pack(pady=(0, 20))
        
        # Start camera feed
        self.update_preview()

    def detect_and_crop_face(self, frame):
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(30, 30)
        )
        
        if len(faces) == 0:
            return None
        
        # Get the largest face in case multiple faces are detected
        largest_face = max(faces, key=lambda rect: rect[2] * rect[3])
        x, y, w, h = largest_face
        
        # Add padding around the face (20% of face size)
        padding_x = int(w * 0.2)
        padding_y = int(h * 0.2)
        
        # Calculate new coordinates with padding
        start_x = max(x - padding_x, 0)
        start_y = max(y - padding_y, 0)
        end_x = min(x + w + padding_x, frame.shape[1])
        end_y = min(y + h + padding_y, frame.shape[0])
        
        # Crop the image
        face_img = frame[start_y:end_y, start_x:end_x]
        
        return face_img

    def update_preview(self):
        if self.is_capturing:
            ret, frame = self.camera.read()
            if ret:
                # Detect face and draw rectangle
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                faces = self.face_cascade.detectMultiScale(
                    gray,
                    scaleFactor=1.1,
                    minNeighbors=5,
                    minSize=(30, 30)
                )
                
                # Draw rectangle around detected face
                preview_frame = frame.copy()
                for (x, y, w, h) in faces:
                    # Add padding for preview (20%)
                    padding_x = int(w * 0.2)
                    padding_y = int(h * 0.2)
                    cv2.rectangle(
                        preview_frame,
                        (x - padding_x, y - padding_y),
                        (x + w + padding_x, y + h + padding_y),
                        (0, 255, 0),
                        2
                    )
                
                # Convert frame for display
                preview_frame = cv2.cvtColor(preview_frame, cv2.COLOR_BGR2RGB)
                preview_frame = cv2.resize(preview_frame, (640, 480))
                photo = ImageTk.PhotoImage(image=Image.fromarray(preview_frame))
                
                self.preview_label.configure(image=photo)
                self.preview_label.image = photo
                
            self.root.after(10, self.update_preview)

    def capture_image(self):
        ret, frame = self.camera.read()
        if ret:
            # Detect and crop face
            cropped_face = self.detect_and_crop_face(frame)
            
            if cropped_face is not None:
                self.current_image = cropped_face
                self.is_capturing = False
                self.root.withdraw()  # Hide the main window instead of destroying it
                self.show_emotion_popup()
            else:
                messagebox.showerror("Error", "No face detected! Please try again.")

    def save_data(self, emotion):
        # Generate filename with timestamp
        timestamp = datetime.now()
        filename = timestamp.strftime("%m-%d-%y-%H-%M-%S.jpg")
        filepath = os.path.join(self.image_dir, filename)
        
        # Save image
        cv2.imwrite(filepath, self.current_image)
        
        # Log to CSV with updated field order
        with open(self.csv_path, 'a', newline='') as file:
            writer = csv.writer(file)
            writer.writerow([
                timestamp.strftime("%Y-%m-%d %H:%M:%S"),
                filename,
                filepath,
                emotion
            ])

    def show_emotion_popup(self):
        # Create popup window
        popup = tk.Toplevel()
        popup.title("Select Emotion")
        
        # Position window in bottom right corner
        screen_width = popup.winfo_screenwidth()
        screen_height = popup.winfo_screenheight()
        popup.geometry(f"300x400+{screen_width-320}+{screen_height-450}")
        
        # Ensure popup comes to front
        popup.lift()
        popup.focus_force()
        
        # Show captured face preview
        if self.current_image is not None:
            preview = cv2.cvtColor(self.current_image, cv2.COLOR_BGR2RGB)
            preview = Image.fromarray(preview)
            preview.thumbnail((250, 250), Image.LANCZOS)
            photo = ImageTk.PhotoImage(preview)
            preview_label = tk.Label(popup, image=photo)
            preview_label.image = photo
            preview_label.pack(pady=(10, 5))
        
        # Emotion dropdown
        emotions = ['Neutral', 'Stressed','Happy', 'Sad', 'Angry', 'Depressed', 'Fear', 'Disgust', 'Excited', 'Nervous', 'Surprised','Worried']
        emotion_var = tk.StringVar(popup)
        emotion_dropdown = ttk.Combobox(popup, textvariable=emotion_var, values=emotions)
        emotion_dropdown.set("Select Emotion")
        emotion_dropdown.pack(pady=10)
        
        def save():
            if emotion_var.get() != "Select Emotion":
                self.save_data(emotion_var.get())
                popup.destroy()
                self.root.destroy()  # Close the main window completely
                self.camera.release()
                
        def retake():
            popup.destroy()
            self.is_capturing = True
            self.root.deiconify()  # Show the main window again
            self.root.lift()  # Ensure window comes to front
            self.root.focus_force()  # Ensure window gets focus
            self.update_preview()
        
        def cancel():
            popup.destroy()
            self.root.destroy()  # Close the main window completely
            self.camera.release()
        
        # Buttons
        button_frame = tk.Frame(popup)
        button_frame.pack(pady=10)
        
        save_btn = tk.Button(button_frame, text="Save", command=save)
        save_btn.pack(side=tk.LEFT, padx=5)
        
        retake_btn = tk.Button(button_frame, text="Retake", command=retake)
        retake_btn.pack(side=tk.LEFT, padx=5)
        
        cancel_btn = tk.Button(button_frame, text="Cancel", command=cancel)
        cancel_btn.pack(side=tk.LEFT, padx=5)

        # Handle window close button (X)
        popup.protocol("WM_DELETE_WINDOW", cancel)

    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    app = CameraEmotionLogger()
    app.run()