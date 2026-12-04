import serial.tools.list_ports
import subprocess
import time,platform
import customtkinter as ctk


# Create very cool ctk instance
root = ctk.CTk()
root.title("Cyclone Phone")
root.geometry("300x125")
label = ctk.CTkLabel(root,text="Please plugin the phone, \n make sure it wasn't connected to start with")
label.pack()

label2 = ctk.CTkLabel(root,text="Searching....")
label2.pack()


root.update()

time.sleep(5)



def FindPico():
    while True:
        ports = serial.tools.list_ports.comports()
        for port in ports:
            if "Pico" in port.description or "USB Serial" in port.description or "Board in FS" in port.description:
                return port.device
        time.sleep(1)

def OpenTerminal(port):
    root.destroy()
    root = ctk.CTk()
    root.title("Cyclone Phone")
    root.geometry("300x125")
    label = ctk.CTkLabel(root,text=f"Found port {port.description}")
    label.pack()



    root.update()
    time.sleep(2)
    root.destroy()


    os_type = platform.system()

    if os_type == "Windows":
        subprocess.run(
            f"start cmd /k python -m serial.tools.miniterm {port} 115200", shell=True
        )
    elif os_type == "Darwin":
        subprocess.run(
            f'osascript -e \'tell application "Terminal" to do script "python -m serial.tools.miniterm {port} 115200"\'',
            shell=True,
        )
    elif os_type == "Linux":
        subprocess.run(
            f"konsole -e python3 -m serial.tools.miniterm {port} 115200 &",
            shell=True,
        )
    else:
        print(f"Unsupported OS: {os_type}")
        print(f"Manually run: python3 -m serial.tools.miniterm {port} 115200")
        exit()
    #while True:
    #    pass



port = FindPico()
OpenTerminal(port)