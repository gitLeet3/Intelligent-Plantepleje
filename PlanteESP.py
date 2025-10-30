#Local imports
import NyCam
import Soil
import Wifi
#Global imports
import time
import os
import socket
import struct
import _thread
from machine import Pin, SDCard, SPI, PWM, I2C
from neopixel import NeoPixel



#Motor settings
pin_dir = Pin(32, Pin.OUT)
pin_pwm = Pin(25, Pin.OUT)
pwm = PWM(pin_pwm, freq=500)
pin_dir.value(1)
pwm.duty(0)
#Light settings
pin_light = Pin(0, Pin.OUT)
np = NeoPixel(pin_light,12)
purple = (128, 0, 128)
off = (0,0,0)

#SD settings
image_path = "/sd/plante"
sd = SDCard(slot=1)  
vfs = os.VfsFat(sd) 
os.mount(vfs, "/sd")

#Server settings
server_ip = "192.168.1.176"
server_port = 5000

#Camera settings
spi = SPI(1, baudrate=8000000, polarity=0, phase=0, bits=8, firstbit=0, sck=Pin(18), mosi=Pin(23), miso=Pin(19))
cs = Pin(5, Pin.OUT, value=1)
cam = NyCam.Camera(spi, cs)

#Soil settings
sens = Soil.SoilSensor(I2C(1, scl=Pin(21), sda=Pin(22)))
low_moisture = 50
cooldown = 600
start_time = time.time()

def light():
    while True:
        for i in range(12):
            np[i] = purple
            np.write()
        time.sleep(28800)
        for i in range(12):
            np[i] = off
            np.write()     
        time.sleep(57600)
    
def sd_card():
    try:
        os.stat(image_path) 
    except OSError:
        os.mkdir(image_path)
    
def setup_camera():
    try:
        cam.resolution = "1920x1080"
        cam.set_brightness_level(cam.BRIGHTNESS_PLUS_4)
        cam.set_contrast(cam.CONTRAST_MINUS_3)
        cam.set_filter(cam.SPECIAL_NORMAL)
    except Exception as e:
        print(f"Error in setup_camera {e}")
        pass

def capture_picture():
    try:
        timestamp = time.localtime()
        formatted_time = "{:04d}-{:02d}-{:02d}_{:02d}_{:02d}_{:02d}".format(
        timestamp[0], timestamp[1], timestamp[2], timestamp[3], timestamp[4], timestamp[5])
        filename = "/sd/plante/" + formatted_time + ".jpg"
        
        cam.capture_jpg()
        cam.saveJPG(filename)
    except Exception as e:
        print(f"Error in capture_picture {e}")
        return None
    return filename



def send_picture(image_path):
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.connect((server_ip, server_port))
        file_size = os.stat(image_path)[6]
        print(f"Sending file of size {file_size} bytes")

        s.send(struct.pack('I', file_size))  

        
        with open(image_path, 'rb') as f:
            while True:
                chunk = f.read(1024) 
                if not chunk:
                    break
                s.send(chunk)  

        s.close()
        print("Image sent successfully")
    
    except Exception as e:
        print(f"Error in send_picture: {e}")
        pass

def picture_handler():
    while True:
        try:
            filename = capture_picture()
            if filename:
                send_picture(filename)
                time.sleep(3600)

        except Exception as e:
            print(f"Error in picture_handler{e}")
            time.sleep(60)
def soil():
    try:
        t = sens.get_temp()
        h = sens.get_hum()
        hprocent = float((h/1016)*100)
    
    except Exception as e:
        print(f"Error in soil_function {e}")
        pass
    return hprocent, t


def motor():
    
    for i in range(1,6):
        pwm.duty(120*i)
        time.sleep(0.5)
        print(f"Running motor function {i}")
    pwm.duty(0)


def main():
    global start_time
    while True:
        try:
            current_time = time.time()
            hprocent, t = soil()
            print(f"Humidity is {hprocent}, and temperature is {t}")
            if hprocent < (low_moisture):
                if (current_time - start_time) > cooldown:
                    motor()
                    print("Watering")
                    start_time = time.time()
            
            
            time.sleep(5)

        except Exception as e:
            print(f"Error in main {e}")
            pass
    


#Initialiseringer
try:
    _thread.start_new_thread(light,())
    _thread.start_new_thread(picture_handler,())
    Wifi.wifi()
    sd_card()
    setup_camera()
except Exception as e:
    print(f"Error in initialiseringer {e}")
    pass



main()








