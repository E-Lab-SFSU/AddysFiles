import tkinter as tk
from picamera2 import Picamera2
import cv2
from robocam.robocam import RoboCam
from robocam.laser import Laser
import experiment
import time


class CameraApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Camera Preview")

        # Picamera2 setup
        self.picam2 = Picamera2()
        self.picam2_config = self.picam2.create_preview_configuration(main={"size": (640, 480)})
        self.picam2.configure(self.picam2_config)
        self.picam2.start()

        # UI Elements
        self.create_widgets()

        self.running = True
        self.robocam = RoboCam(baudrate=115200)

        # Start updating the camera preview
        self.update_preview()


    def create_widgets(self):
        # Camera preview
        self.preview_label = tk.Label(self.root)
        self.preview_label.grid(row=0, column=0, columnspan=5, padx=10, pady=10)

        # Variable step size for camera movement in mm
        self.step_size = tk.DoubleVar(value=1.0)

        tk.Label(self.root, text="X").grid(row=1, column=0)
        tk.Label(self.root, text="Y").grid(row=1, column=1)
        tk.Label(self.root, text="Z").grid(row=1, column=2)

        # XYZ movement buttons layout
        self.fX_buttons = tk.Frame(self.root)
        self.fX_buttons.grid(row=2, column=0, rowspan=3)
        # 0.1
        tk.Button(self.fX_buttons, text="-0.1", command=lambda: self.robocam.move_relative(X=-0.1)).grid(row=0, column=0, padx=5, pady=2)
        tk.Button(self.fX_buttons, text="+0.1", command=lambda: self.robocam.move_relative(X=0.1)).grid(row=0, column=1, padx=5, pady=2)
        # 1.0
        tk.Button(self.fX_buttons, text="-1.0", command=lambda: self.robocam.move_relative(X=-1.0)).grid(row=1, column=0, padx=5, pady=2)
        tk.Button(self.fX_buttons, text="+1.0", command=lambda: self.robocam.move_relative(X=1.0)).grid(row=1, column=1, padx=5, pady=2)
        # 10
        tk.Button(self.fX_buttons, text="-10 ", command=lambda: self.robocam.move_relative(X=-10.0)).grid(row=2, column=0, padx=5, pady=2)
        tk.Button(self.fX_buttons, text="+10 ", command=lambda: self.robocam.move_relative(X=10.0)).grid(row=2, column=1, padx=5, pady=2)

        self.fY_buttons = tk.Frame(self.root)
        self.fY_buttons.grid(row=2, column=1, rowspan=3)
        # 0.1
        tk.Button(self.fY_buttons, text="-0.1", command=lambda: self.robocam.move_relative(Y=-0.1)).grid(row=0, column=0, padx=5, pady=2)
        tk.Button(self.fY_buttons, text="+0.1", command=lambda: self.robocam.move_relative(Y=0.1)).grid(row=0, column=1, padx=5, pady=2)
        # 1.0
        tk.Button(self.fY_buttons, text="-1.0", command=lambda: self.robocam.move_relative(Y=-1.0)).grid(row=1, column=0, padx=5, pady=2)
        tk.Button(self.fY_buttons, text="+1.0", command=lambda: self.robocam.move_relative(Y=1.0)).grid(row=1, column=1, padx=5, pady=2)
        # 10
        tk.Button(self.fY_buttons, text="-10 ", command=lambda: self.robocam.move_relative(Y=-10.0)).grid(row=2, column=0, padx=5, pady=2)
        tk.Button(self.fY_buttons, text="+10 ", command=lambda: self.robocam.move_relative(Y=10.0)).grid(row=2, column=1, padx=5, pady=2)


        self.fZ_buttons = tk.Frame(self.root)
        self.fZ_buttons.grid(row=2, column=2, rowspan=3)
        # 0.1
        tk.Button(self.fZ_buttons, text="-0.1", command=lambda: self.robocam.move_relative(Z=-0.1)).grid(row=0, column=0, padx=5, pady=2)
        tk.Button(self.fZ_buttons, text="+0.1", command=lambda: self.robocam.move_relative(Z=0.1)).grid(row=0, column=1, padx=5, pady=2)
        # 1.0
        tk.Button(self.fZ_buttons, text="-1.0", command=lambda: self.robocam.move_relative(Z=-1.0)).grid(row=1, column=0, padx=5, pady=2)
        tk.Button(self.fZ_buttons, text="+1.0", command=lambda: self.robocam.move_relative(Z=1.0)).grid(row=1, column=1, padx=5, pady=2)
        # 10
        tk.Button(self.fZ_buttons, text="-10 ", command=lambda: self.robocam.move_relative(Z=-10.0)).grid(row=2, column=0, padx=5, pady=2)
        tk.Button(self.fZ_buttons, text="+10 ", command=lambda: self.robocam.move_relative(Z=10.0)).grid(row=2, column=1, padx=5, pady=2)


        # Position label
        tk.Label(self.root, text="Position:").grid(row=5, column=0, sticky="e")
        self.position_label = tk.Label(self.root, text="0, 0, 0")
        self.position_label.grid(row=5, column=1, columnspan=3, sticky="w")

        # Right Side Buttons
        # self.LaserONbool = False
        tk.Button(self.root, text="Home", command=lambda: self.robocam.home()).grid(row=2, column=3, columnspan=2, pady=2)
        tk.Button(self.root, text="Take Photo", command= lambda: self.take_picture()).grid(row=3, column=3, columnspan=2, pady=2)
        self.LaserON = tk.Button(self.root, text="Laser ON", command=lambda: self.LaserON.config(text="LaserOFF", relief="sunken") if self.LaserON['text']=="Laser ON" else self.LaserON.config(text="Laser ON", relief="raised"))
        self.LaserON.grid(row=4, column=3, columnspan=2, pady=2)
        # TODO the following lines are just examples of how to use robocam.laser to toggle the GPIO input on and off
        # l = Laser(laser_pin=21)
        # l.switch(Laser.ON)
        # l.switch(Laser.OFF)
        
        # Run experiment
        tk.Button(self.root, text="Run Experiment", command=lambda: self.run_experiment()).grid(row=6, column=4)

        # CSV saving section
        #TODO this section only has visual buttons, they dont do anything
        tk.Label(self.root, text="Position Tracker").grid(row=7, column=0)
        
        # Well Name select and Save Buttons
        self.frame_pos = tk.Frame(self.root)
        self.frame_pos.grid(row=8, column=0, columnspan=2)

        # Wellplate Row and Column Selection Boxes
        alphTuple = ('A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J', 'K', 'L', 'M', 'N', 'O', 'P', 'Q', 'R', 'S', 'T', 'U', 'V', 'W', 'X', 'Y', 'Z')
 
        self.well_row = tk.Spinbox(self.frame_pos, values=alphTuple)
        self.well_row.grid(row=0, column=0)
        self.well_col = tk.Spinbox(self.frame_pos, from_=0, to=99)
        self.well_col.grid(row=0, column=1)

        tk.Button(self.frame_pos, text="Save", command = None).grid(row=0, column=2)
        tk.Button(self.frame_pos, text="Delete Last", command = None).grid(row=0, column=3)
        tk.Button(self.frame_pos, text="Print to Terminal", command = None).grid(row=0, column=4)

        # Output last saved well
        tk.Label(self.root, text="last saved:").grid(row=9, column=0, sticky="e")
        self.lastSaved_label = tk.Label(self.root, text="---")
        self.lastSaved_label.grid(row=9, column=1, sticky="w")

    def update_preview(self):
        if self.running:
            # Capture a frame from the camera
            frame = self.picam2.capture_array("main")

            # Convert the frame to RGB and resize for tkinter
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            frame = cv2.resize(frame, (640, 480))

            # Convert to an image tkinter can use
            photo = tk.PhotoImage(data=cv2.imencode('.ppm', frame)[1].tobytes())

            # Update the preview label
            self.preview_label.configure(image=photo)
            self.preview_label.image = photo

            # Format the position using robocam's X, Y, Z values
            position = f"{self.robocam.X}, {self.robocam.Y}, {self.robocam.Z}"
            self.position_label.config(text=position)

            # Schedule the next update
            self.root.after(30, self.update_preview)
    
    def take_picture(self):
        resolution = (1280, 1024)
        self.picam2.stop()
        cam_config = self.picam2.create_still_configuration(main={"size": resolution})
        self.picam2.configure(cam_config)
        photo_path = f"still_timestamp-{time.strftime('%Y%m%d_%H%M%S')}.png"
        self.picam2.start()
        self.picam2.capture_file(photo_path)
        self.picam2.stop()
        self.picam2_config = self.picam2.create_preview_configuration(main={"size": (640, 480)})
        self.picam2.configure(self.picam2_config)
        self.picam2.start()

    def run_experiment(self):
        self.picam2.stop()
        experiment.main()
        self.picam2.start()

            
        
    def on_close(self):
        self.running = False
        #self.picam2.stop()
        self.root.destroy()

# Main application
if __name__ == "__main__":
    root = tk.Tk()
    app = CameraApp(root)
    root.protocol("WM_DELETE_WINDOW", app.on_close)
    root.mainloop()
