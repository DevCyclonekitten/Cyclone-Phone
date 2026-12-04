import machine
import utime


class SIM7080GManager():
    def __init__(self):
        self.PWR_EN = 14
        self.LED_PIN = 25
        self.LED = machine.Pin(self.LED_PIN, machine.Pin.OUT)
        self.UART_PORT = 0
        self.UART_BAUDE = 115200
        self.PICO = machine.UART(self.UART_PORT, self.UART_BAUDE)
        self.PWR = machine.Pin(self.PWR_EN, machine.Pin.OUT)

    def CheckChip(self):
        for i in range(1, 4):
            if self.at("AT", "OK") == 1:
                self.Print("Chip is awake")
                return
            else:
                self.PowerChip()
                utime.sleep(2)
    def PowerChip(self):
        self.PWR.value(1)
        utime.sleep(2)
        self.PWR.value(0)
        utime.sleep(0.25)

    def ConfigureChip(self):
        self.Print("[SIM] Setting to Cat-M LTE mode")
        self.at("AT+CFUN=0", "OK",silent=True)
        self.at("AT+CNMP=38", "OK",silent=True)  # Select LTE mode
        self.at("AT+CMNB=1", "OK",silent=True)  # Select NB-IoT mode #catm = 1, nb-iot = 1
        self.at("AT+CFUN=1", "OK",silent=True)
        utime.sleep(1)
    def ConfigureNetwork(self):
        #if self.at("AT+CPIN?", "READY") != 1:
        #    print("------Please check whether the sim card has been inserted!------\n")
        for i in range(10):
            if self.at("AT+CGATT?", "1"):
                self.Print("Sim is online")
                break
            else:
                self.Print("Sim is offline - Retrying")
                utime.sleep(5)
                continue
        self.at("AT+CSQ", "OK")
        self.at("AT+CPSI?", "OK")
        self.at("AT+COPS?", "OK")
        get_resp_info = str(self.at_wait("AT+CGNAPN", "OK"))
        getapn1 = get_resp_info[get_resp_info.find('\"')+1:get_resp_info.rfind('\"')]
        #print(getapn1)
        self.at("AT+CNCFG=0,1,\""+getapn1+"\"", "OK")
        self.at('AT+CNACT=0,1', 'OK')
        self.at('AT+CNACT?', 'OK')
    def Print(self,msg):
        print("[SIM] "+msg)
        self.LED.value(1)
        utime.sleep(0.35)
        self.LED.value(0)
        utime.sleep(0.35)

    def at(self,cmd, back, timeout=1000,silent=False):
        rec_buff = b''
        self.PICO.write((cmd + '\r\n').encode())
        prvmills = utime.ticks_ms()
        while (utime.ticks_ms() - prvmills) < timeout:
            if self.PICO.any():
                rec_buff = b"".join([rec_buff, self.PICO.read(1)])
        if rec_buff != '':
            resp_str = rec_buff.decode('utf-8', 'ignore')
            if back not in resp_str:
                #if(not silent):
                #    self.Print(cmd + ' back:\t' + resp_str)
                return 0
            else:
                #if(not silent):
                #    self.Print(resp_str)
                return 1
        else:
            #print('[SIM] '+cmd + ' no response')
            return 0

        # Send AT command and return raw response bytes/string
    def at_wait(self,cmd, back, timeout=2000,showtext=False):
        rec_buff = b''
        self.PICO.write((cmd + '\r\n').encode())
        prvmills = utime.ticks_ms()
        while (utime.ticks_ms() - prvmills) < timeout:
            if self.PICO.any():
                rec_buff = b"".join([rec_buff, self.PICO.read(1)])
        resp_str = rec_buff.decode('utf-8', 'ignore')
        if resp_str != '':
            if back not in resp_str:
                
                if(showtext):
                    self.Print(cmd + ' back:\t' + resp_str)
            else:
                if(showtext):
                    self.Print(resp_str)
        else:
            if(showtext):
                self.Print(cmd + ' no response')
        return resp_str
    def SendSMS(self,message,phone_number):
        if(len(message)>140):
            self.print("[ERROR] [SIM] Message is too long. Cancelled transmission, please save money you stupid idiot")
            return
        #print("Setting SMS to text mode...")
        self.at("AT+CMGF=1", "OK", 1000)
        
        #print(f"Sending SMS to {phone_number}...")
        self.PICO.write(f'AT+CMGS="{phone_number}"\r\n'.encode())
        utime.sleep(1)
        
        # Send message body followed by Ctrl+Z (ASCII 26)
        self.PICO.write(message + '\x1A')
        utime.sleep(3)
        
        # Read response
        rec_buff = b''
        while self.PICO.any():
            rec_buff = b"".join([rec_buff, self.PICO.read(1)])
        print(rec_buff.decode('utf-8', 'ignore'))
        print("------ SMS Transmission Attempt Finished ------\n")

        
class TUIManager():
    def __init__(self):
        self.SIM = SIM7080GManager()

    def Print(self,msg):
        print("[TUI] "+msg)
    def Startup(self):
        self.Print("Booting chip")
        self.SIM.PowerChip()
        self.Print("Configuring chip for Cat-M")
        self.SIM.ConfigureChip()
        self.Print("Configuring Network")
        self.SIM.ConfigureNetwork()

        self.Print("Loading TUI")

        utime.sleep(5)
        print('\x1b[2J\x1b[H', end='')

        print("=" * 50)
        print("""\nOS: Fire OS x86_32\nKernel: Micropython 0.0.0\nPackages: 1\nShell: Serial /dev/ttyACM0\nCPU: Raspberry Pi (R) RP2040\nSIM: Sim7080G Global Chip\nMemory: 256KB\nDisk: 2MB\nLocal Number: {hidden}\n""")
        print("=" * 50)


    def CreateSMS(self):
        phoneNumber = input("Phone number: ")
        smsMessage = input("Message: ")
        confirm = input(f"\nConfirm: ({phoneNumber}) '{smsMessage}' (y/n) ")

        if(confirm=="y"):
            self.SIM.SendSMS(smsMessage,phoneNumber)
    def ReadSMS(self):
        print("\n- Fetching SMS messages")
        #print("Setting SMS to text mode...")
        self.SIM.at("AT+CMGF=1", "OK", 1000)
        #print("Fetching incoming/stored messages (ALL):")
        self.SIM.at_wait('AT+CMGL="ALL"', "OK", 3000,showtext=True)
    def StreamRawATCommandsLoop(self):
        print("\n- Streaming at commands, use 'exit' to exit.")
        end = False
        while end==False:
            atC = input("[AT]: ")
            if(atC!="exit"):
                self.SIM.at(atC)
            else:
                end=True


    def Mainloop(self):
        while True:
            cmd = input("\n>>> ")

            if(cmd=="help" or cmd=="h"):
                print("- TUI Commands:\n c, create sms\n r, read sms\nat, enter raw at commands")
            elif(cmd=="c"):
                self.CreateSMS()
            elif(cmd=="r"):
                self.ReadSMS()
            elif(cmd=="at"):
                self.StreamRawATCommandsLoop()
            elif(cmd=="p"):
                exit()


t=TUIManager()
t.Startup()
t.Mainloop()