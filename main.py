# Copyright 2024 Kuokuo <500119.cpc@gmail.com>
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

# VERSION INFORMATION
VERSION = "3.00A"
VERDATE = "2026-12-25"

# GitHub  https://github.com/206cc/PicoBETH
# YouTube https://www.youtube.com/@kuokuo702
# On the first boot, please visit https://github.com/206cc/PicoBETH/blob/main/docs/1.Operation_and_Settings_Guide.md#hx711-tension-calibration to see how to calibrate the HX tension parameters.
# For code updates, please visit https://github.com/206cc/PicoBETH/blob/main/docs/3.Maintenance_and_Logs_Guide.md#firmware-update to view the update steps.
# Basic parameters
# 第一次開機請至 https://github.com/206cc/PicoBETH/blob/main/docs/1.Operation_and_Settings_Guide.cht.md#hx711-張力校正 觀看如何校正 HX 張力參數
# 軟體升級請至 https://github.com/206cc/PicoBETH/blob/main/docs/3.Maintenance_and_Logs_Guide.cht.md#韌體更新 觀看升級步驟
# 基本參數
KNOT = 15                       # Default Knot %
                                # 預設打結%
LB_MIN = 15                     # Minimum tension in LB
                                # 設定最低張力
LB_MAX = 35                     # Maximum tension in LB
                                # 設定最高張力
KNOT_RANG = [5, 30]             # Minimum/Maximum percentage for knot
                                # 打結增最低/高%
HX711_DIFRT = 2.0               # Check the HX711 drift in grams.
                                # 檢查HX711飄移值(公克)
LOAD_CELL_KG = 20               # The load cell capacity in KG.(20KG or 50KG)
                                # 使用的荷重元公斤數(20KG or 50KG)
JPLIEW = 0                      # 2086 Improved Bead Clip Head Activation Button. [0=Standard/1=Enhanced](https://github.com/206cc/PicoBETH/tree/imp/beadclip-btn%40jpliew)
                                # 2086 進階的珠夾啟動開關 [0=標準/1=建階](https://github.com/206cc/PicoBETH/tree/imp/beadclip-btn%40jpliew)
EXTRA_CONFIG = {
    "USE_PULLDOWN": True,       # True = PULL_DOWN, False = PULL_UP         
    "HEAD_RESET": 1,            # Bead clip head Reset Mode: 0=Limit switch impact method, 1=Step calculation method. 珠夾頭復位型式 0=限位開關撞擊方式 1=計算步數方式 
    "PS_MAX": 30,               # Maximum percentage in Pre-Strech 設定預拉的最高%
    "CORR_COEF_AUTO": 1,        # Self-learning tension parameter 0=Off 1=On 自我學習張力參數 0=off 1=on
    "CP_FAST": 40,              # Gram value for triggering the fast constant-pull mechanism 觸發快速恆拉微調公克值
    "CP_SLOW": 30,              # Gram value for triggering constant tension adjustment 觸發恆拉微調公克值
    "MOTOR_SPEED_V1": 60,       # Stepper motor at high speed 步進馬達高速
    "MOTOR_SPEED_V2": 500,      # Stepper motor at medium speed 步進馬達中速
    "MOTOR_SPEED_V3": 1000,     # Stepper motor at low speed 步進馬達低速
    "TENNIS": 40                # Initial tension for tennis 網球起始張力
}

import os, gc, sys, json
import time, _thread, machine, random
from machine import I2C, Pin
from src.hx711 import hx711          # from https://github.com/endail/hx711-pico-mpy

# Other parameters 其它參數
FIRST_TEST = 1
SAVE_CFG_ARRAY = ['DEFAULT_LB','PRE_STRECH','HX711_CAL','TENSION_COUNT','BOOT_COUNT', 'LB_KG_SELECT','CP_SW','KNOT','FIRST_TEST','BZ_SW','BZ_LEVEL','HX711_V0','MOTOR_SPEED_LV','LOAD_CELL_KG','LB_MAX','JPLIEW','PS_LB','PROFILE_INDEX','PRESET_NUMBER'] # Saved variables 存檔變數
OPTIONS_DICT = {"UNIT_ARR":['LB', 'LB', 'KG'],
                "ONOFF_ARR":['Off', 'On '],
                "BUZZER_ARR":['Off', 'L1', 'L2', 'L3'],
                "MA_ARR":['M', 'C'],
                "PSKT_ARR":['PS', 'KT'],
                "HEAD":['Standard', 'Enhanced']}
# Main screen cursor positions: tension x3, PS/KT, percent x2, PF group, PF number x2 主畫面游標位置
TS_ARR = [[4,0],[5,0],[7,0],[14,0],[17,0],[18,0],[5,1],[8,1],[9,1]]
MOTOR_SPEED_LV = 8              # Default stepper motor speed level 預設的步進馬達速度等級
MOTOR_MAX_STEPS = 100000
MOTOR_RS_STEPS = 2000           # Number of steps to retreat during slider reset 滑台復位時退回的步數
CORR_COEF = 1.00                # Tension coefficient 張力系數
HX711_V0 = 0
RT_MODE = 0
HEAD_RESET_COUNT = 0
HEAD_RESETTING = 0
MOTOR_SPEED_RATIO = 0
ABORT_GRAM = 1000
HX711_CAL = LOAD_CELL_KG
LB_KG_SELECT = 1                # 1 = LB, 2 = KG
PROFILE_INDEX = 0               # Preset group A-Z 設定檔群組
PRESET_NUMBER = 1               # Preset number 1-99 設定檔編號
RT_SAVE = {}                    # User settings kept during the RT test 穩定性測試期間保留的使用者設定
PF_REC = None                   # Saved values of the selected preset 目前設定檔的內容
DEFAULT_LB = 20.0
PRE_STRECH = 10
CP_SW = 1
BZ_SW = 1
BZ_LEVEL = 3                    # Buzzer volume L1-L3, used when BZ_SW is 1 蜂鳴器音量
PS_LB = 0
MENU_TEMP = 0
MENU_LIST_ARR = {
    "9-1":["Load Cell:"          ,"Select load cell capacity",[16],'LOAD_CELL_KG'],
    "9-2":["Max Tension:"        ,"Set maximum tension limit",[16],'LB_MAX'],
    "9-3":["Start Mode:"         ,"Select tension start mode",[12],'JPLIEW'],
    "9-4":["HX711 Rate:"         ,"View current HX711 sample rate",[None],'HX711'],
    "9-5":["HX711 Drift:"        ,"View current HX711 signal drift",[None],'HX711'],
    "9-6":["Boot Count:"         ,"View total power-on count",[None],'BOOT_COUNT'],
    "9-7":["PS Relax:"           ,"Set pre-stretch relax value (0-9 LB)",[17],'PS_LB']
,
}

EXTRA_CONFIG["PULL_TYPE"] = Pin.PULL_DOWN if EXTRA_CONFIG["USE_PULLDOWN"] else Pin.PULL_UP
EXTRA_CONFIG["PRESSED_STATE"] = 1 if EXTRA_CONFIG["USE_PULLDOWN"] else 0

# Initialize all GPIO pins to low 初始化所有 GPIO
for pin in range(28):
    Pin(pin, Pin.OUT).low()

# Stepper motor 步進馬達
DIR_POS = machine.Pin(3, machine.Pin.OUT)  # DIR+
DIR_NEG = machine.Pin(2, machine.Pin.OUT)  # DIR-
PUL_POS = machine.Pin(5, machine.Pin.OUT)  # PUL+
PUL_NEG = machine.Pin(4, machine.Pin.OUT)  # PUL-

# Limit switches for slider front and rear limits 滑台限位前後限位感應開關
MOTOR_SW_FRONT = Pin(6, Pin.IN, EXTRA_CONFIG["PULL_TYPE"])  # Front limit 滑軌前限位感應開關
MOTOR_SW_REAR = Pin(7, Pin.IN, EXTRA_CONFIG["PULL_TYPE"])   # Rear limit 滑軌後限位感應開關

# Function keys 功能按鍵
BUTTON_HEAD = Pin(8, Pin.IN, EXTRA_CONFIG["PULL_TYPE"])     # Bead clamp head activation button 珠夾頭啟動按鍵
BUTTON_UP = Pin(13, Pin.IN, EXTRA_CONFIG["PULL_TYPE"])      # Up button 上按鍵
BUTTON_DOWN = Pin(12, Pin.IN, EXTRA_CONFIG["PULL_TYPE"])    # Down button 下按鍵
BUTTON_LEFT = Pin(11, Pin.IN, EXTRA_CONFIG["PULL_TYPE"])    # Left button 左按鍵
BUTTON_RIGHT = Pin(10, Pin.IN, EXTRA_CONFIG["PULL_TYPE"])   # Right button 右按鍵
BUTTON_SETTING = Pin(14, Pin.IN, EXTRA_CONFIG["PULL_TYPE"]) # Setting button 設定按鍵
BUTTON_EXIT = Pin(15, Pin.IN, EXTRA_CONFIG["PULL_TYPE"])    # Exit button 取消按鍵
BUTTON_LIST = {
    "BUTTON_HEAD":0,
    "BUTTON_SETTING":0,
    "BUTTON_EXIT":0,
    "BUTTON_UP":0,
    "BUTTON_DOWN":0,
    "BUTTON_LEFT":0,
    "BUTTON_RIGHT":0,
    "MOTOR_SW_FRONT":0,
    "MOTOR_SW_REAR":0}                          # Button list 按鈕列表          
BUTTON_CLICK_MS = 150                           # Button click milliseconds 按鈕點擊毫秒

# LED
LED_GREEN = Pin(19, machine.Pin.OUT)  # Green 綠
LED_YELLOW = Pin(20, machine.Pin.OUT) # Yellow 黃
LED_RED = Pin(21, machine.Pin.OUT)    # Red 紅

# Active buzzer 蜂鳴器
# PWM duty sets the volume: Off, L1 = 2%, L2 = 20%, L3 = 100% (same as the previous On) 以 PWM 佔空比調整音量
BUZZER_DUTY = (0, 1311, 13107, 65535)
BEEP = machine.PWM(Pin(22), freq=1000, duty_u16=0)

# Global variables 全域變數
LB_CONV_G = 0
TENSION_MON = 0
HX_LOST = 99999                 # TENSION_MON when there is no HX711 data, not a real weight HX711 沒有資料時的代碼，不是實際重量
MOTOR_ON = 0
MOTOR_STP = 0
CURSOR_XY_TEMP = 0
CURSOR_XY_TS_TEMP = 1
HX711 = {"RATE":0, "DIFF":0, "V0":[], "CP_HZ":0.125, "HX711_CAL": LOAD_CELL_KG, "HX711_V0":0, "HX711_VAL":None, "WARN":""}
TENSION_COUNT = 0
BOOT_COUNT = 0
TIMER = 0
ERR_MSG = ["", ""]
ABORT_LM = 0
KNOT_FLAG = 0
RT_CC = [1.0, 1.0]
RT_BASE_LB = 20                 # RT start tension: 20 = Badminton, 50 = Tennis 可靠度測試起始張力
TIMER_FLAG = 0
# Main loop variables 主迴圈變數
ts_info_time = 0
press_time = 0
limit = 0
timer_diff = 0
hx_val = None
v0_arr = []
sw_noise_count = 0
SW_NOISE = []                   # Limit switch false triggers not logged yet 尚未記錄的限位誤觸發 (name, us, pos, time)
# System log: sys_log.txt + sys_log.1.txt, at most LOG_LIMIT bytes each 系統日誌，兩個檔案各最多 32KB
LOG_LIMIT = 32 * 1024
LOG_BOOT = 0
BOOT_TIME = time.time()

# 2004 i2c LCD
# from https://github.com/T-622/RPI-PICO-I2C-LCD
I2C_ADDR     = 0x27
I2C_NUM_COLS = 20
if "pico_i2c_lcd2.py" in os.listdir("src"):
    from src.pico_i2c_lcd2 import I2cLcd
    I2C = I2C(0, sda=machine.Pin(0), scl=machine.Pin(1), freq=400000)
    LCD = I2cLcd(I2C, I2C_ADDR, 4, I2C_NUM_COLS)
else:
    from src.pico_i2c_lcd import I2cLcd
    I2C = I2C(0, sda=machine.Pin(0), scl=machine.Pin(1), freq=400000)
    LCD = I2cLcd(I2C, I2C_ADDR, 4, I2C_NUM_COLS)
    LCD.move_to(0, 0)
    LCD.putstr("=== MISSING FILE ===")
    LCD.move_to(0, 1)
    LCD.putstr("src/pico_i2c_lcd2.py")
    LCD.move_to(0, 2)
    LCD.putstr("Required for v2.90B+")
    LCD.move_to(0, 3)
    LCD.putstr("Please upload it.")
    time.sleep(3)
    sys.exit()

# HX711
hx = hx711(Pin(27), Pin(26))
hx.set_power(hx711.power.pwr_up)
# set_gain() waits forever without data. Skip it, init() then shows the error
# 沒有資料時 set_gain() 會永遠等待，先略過，由 init() 顯示錯誤
if hx.get_value_timeout(1000000) is not None:
    hx.set_gain(hx711.gain.gain_128)

hx.set_power(hx711.power.pwr_down)
hx711.wait_power_down()
hx.set_power(hx711.power.pwr_up)
hx711.wait_settle(hx711.rate.rate_80)

# Read file parameters 參數讀取
def config_read():
    if 'config.cfg' in os.listdir():
        file = open('config.cfg', 'r')
        data = file.read()
        config_list = data.split(',')
        for val in config_list:
            cfg = val.split("=")
            if cfg[0] and cfg[0] in SAVE_CFG_ARRAY:
                if "." in cfg[1]:
                    globals()[cfg[0]] = float(cfg[1])
                else:
                    globals()[cfg[0]] = int(cfg[1])
                        
        file.close()
        HX711['HX711_CAL'] = HX711_CAL

# Writing file Parameter 參數寫入
def config_save(flag):
    global HX711_CAL
    if flag == 1:
        HX711['HX711_CAL'] = HX711_CAL
            
    elif flag == 0:
        tmp_HX711_CAL = HX711_CAL
        HX711_CAL = HX711['HX711_CAL']
        
    file = open('config.cfg', 'w')
    save_cfg = ""
    for val in SAVE_CFG_ARRAY:
        # During the RT test the user settings are saved, not the test values 穩定性測試期間存的是使用者設定，不是測試值
        data = RT_SAVE.get(val, globals()[val])
        if isinstance(data, int) or isinstance(data, float):
            save_cfg = save_cfg + val +"=" + str(data) + ","

    file.write(save_cfg)
    file.close()
    if flag == 0:
        HX711_CAL = tmp_HX711_CAL

# Writing file LOG 寫入LOG
# One line per event 每筆一行:
#   boot no., seconds since boot, tension count, level, action, message, data
#   開機次數, 開機後秒數, 張緊次數, 等級, 動作, 訊息, 現場數值
# level: I = info, W = warning, E = error
def logs_save(level, action, msg, data="", err=None):
    msg = str(msg)
    ERR_MSG[1] = msg
    try:
        text = "{},{},{},{},{},{},{}".format(LOG_BOOT, time.time() - BOOT_TIME, TENSION_COUNT, level, action, msg.replace(",", ";"), data)
        with open('sys_log.txt', 'a') as file:
            file.write(text.replace("\n", " ")[:160] + "\n")
            if err:
                sys.print_exception(err, file)
            
            size = file.tell()
        
        # Check the size on every write 每次寫入都檢查大小，滿了就換檔
        if size > LOG_LIMIT:
            os.rename('sys_log.txt', 'sys_log.1.txt')
    
    # A full or failing file system must not stop the machine 空間不足或寫入失敗不影響機器運作
    except Exception:
        pass

# Log a stopped pull and return the message for the LCD 記錄中止的拉線，回傳 LCD 訊息
def pull_log(level, msg, grams, pos):
    now = "{:.1f}".format(grams * 0.00220462)
    # No HX711 data: log the real reason, there is no tension value 沒有資料時記錄真正原因，不寫張力
    if grams == HX_LOST:
        msg = ERR_MSG[0].replace("ERR: ", "") or msg
        now = "NA"
    
    logs_save(level, "PULL", msg, "set={:.1f} now={} pos={}".format(DEFAULT_LB, now, pos))
    return msg

# Set and log a fatal error 設定並記錄致命錯誤
def fatal_error(action, msg, data=""):
    ERR_MSG[0] = msg
    logs_save("E", action, msg, data)

# Active buzzer 有源蜂鳴器
def beepbeep(run_time):
    if BZ_SW == 1:
        BEEP.duty_u16(BUZZER_DUTY[BZ_LEVEL])
        time.sleep(run_time)
        BEEP.duty_u16(0)
    else:
        time.sleep(run_time)

# Tension display 張力顯示
def tension_info(tension, flag):
    if tension is None:
        tension = TENSION_MON

    if flag == 1:
        lcd_putstr("{: >4.1f}".format(display_tension_value(tension[0] / 453.59237)), 9, 0, 4)
        
        tension_diff = tension[0] - tension[1]
        if tension_diff <= -100:
            ts_str = '---'
        elif tension_diff >= 100:
            ts_str = '+++'
        else:
            ts_str = "{:+03d}".format(tension_diff)
        
        lcd_putstr(ts_str, 16, 3, 3)
    else:
        lcd_putstr("{: >4.1f}".format(display_tension_value(tension / 453.59237)), 9, 0, 4)
        if flag == 0:
            ts_arr = []
            for i in range(3):
                ts_arr.append(tension)
                time.sleep(0.01)
            ts_arr = sorted(ts_arr)
            lcd_putstr("{: >5d}G".format(ts_arr[2]), 14, 3, 6)
        elif flag == 2:
            lcd_putstr("{: >5d}R".format(RT_MODE), 14, 3, 6)
        elif flag == 3:
            lcd_putstr("     G", 14, 3, 6)

# Stepper motor operation 步進馬達作動
def set_direction(forward=True):
    if forward:
        DIR_POS.value(1)
        DIR_NEG.value(0)
    else:
        DIR_POS.value(0)
        DIR_NEG.value(1)

# A limit switch counts only when it stays pressed for 1 ms, shorter signals are noise on the wires
# Called only after a pressed reading, so the motor loops are not slowed down
# 限位開關要連續按住 1 毫秒才算數，更短的是線路雜訊。只在讀到按下時才執行，不影響馬達速度
def limit_check(sw, name, pos):
    pressed = EXTRA_CONFIG["PRESSED_STATE"]
    t0 = time.ticks_us()
    while time.ticks_diff(time.ticks_us(), t0) < 1000:
        if sw() != pressed:
            # Logged later in the main loop, do not write files while the motor is running 由主迴圈記錄，馬達運轉中不寫檔
            if len(SW_NOISE) < 20:
                SW_NOISE.append((name, time.ticks_diff(time.ticks_us(), t0), pos, time.ticks_ms()))
            
            return False
    
    # Really pressed: what was seen in the last 0.1 s was contact bounce 確實按下，前 0.1 秒內的是開關彈跳
    while SW_NOISE and SW_NOISE[-1][0] == name and time.ticks_diff(time.ticks_ms(), SW_NOISE[-1][3]) < 100:
        SW_NOISE.pop()
    
    return True

# Increase in tension 張力增加
# Everything used on each motor step is copied to local variables first. Global lookups get slower as this file
# grows and while the second core is running, which slowed the motor down (MR 1.01). Keep globals out of the loops.
# 馬達每一步用到的東西都先放進區域變數。全域變數會隨程式變大、第二核心執行而變慢，曾讓馬達明顯變慢（MR 1.01）。
# 迴圈內請勿使用全域變數，只有第二核心會改的 TENSION_MON、MOTOR_STP 例外
def forward(delay, steps, check, init):
    global MOTOR_ON, MOTOR_STP, RT_MODE
    ticks_us, ticks_diff, sleep_us = time.ticks_us, time.ticks_diff, time.sleep_us
    pul_pos, pul_neg = PUL_POS.value, PUL_NEG.value
    sw_rear, sw_front = MOTOR_SW_REAR.value, MOTOR_SW_FRONT.value
    pressed = EXTRA_CONFIG["PRESSED_STATE"]
    max_steps, abort_gram, buttons = MOTOR_MAX_STEPS, ABORT_GRAM, BUTTON_LIST
    tennis_g = 453 * EXTRA_CONFIG['TENNIS']
    slow = EXTRA_CONFIG["MOTOR_SPEED_V3"]
    LED_GREEN.off()
    # Only the initial pull (check=1) uses the target stop flag 只有初拉使用達標旗標
    MOTOR_STP = 0
    MOTOR_ON = check
    # Initial pull: take up the slack at L9, then use the selected speed above 3 LB
    # 初拉：先以 L9 速度收緊鬆線，張力超過 3 磅後改用設定的速度
    slack = check == 1
    if slack:
        set_delay = delay
        delay = int(EXTRA_CONFIG["MOTOR_SPEED_V1"] * (11 - 9) / 2)
    
    try:
        set_direction(False)
        for i in range(0, steps):
            start_time = ticks_us()
            grams = TENSION_MON
            if check == 1:
                # Switch once at 3 LB (1361 g) 超過 3 磅時切換一次
                if slack and grams > 1361:
                    slack = False
                    delay = set_delay
                
                # Reached the specified tension 到達指定張力
                if MOTOR_STP == 1:
                    return i
                
                # Exit button 離開按鍵
                if buttons['BUTTON_EXIT']:
                    buttons['BUTTON_EXIT'] = 0
                    head_reset(None)
                    return pull_log("I", "Abort", grams, i)
                
                # Tension sensor anomaly or no string (tension less than 5 lb after ABORT_LM) 張力傳感器異常、無夾線(行程已過ABORT_LM時張力小於5磅)
                if grams < 2267 and i > ABORT_LM and RT_MODE == 0:
                    head_reset(None)
                    return pull_log("W", "No string clamped?", grams, i)
                
                # Tension exceeds negative 5 pounds during stringing (Is the YZC-133 installed upside down?) 張緊時張力超過負5磅(YZC-133裝反?)
                if grams < -2267:
                    head_reset(None)
                    return pull_log("E", "Load cell reversed?", grams, i)
            
            # Exceeding the rear limit switch 超過後限位SW
            if i > max_steps or (sw_rear() == pressed and limit_check(sw_rear, "REAR", i)):
                # Called from head_reset(): return the error, do not start another reset 復位中不再重複復位
                if init:
                    # Known distance + 10% 已知距離加 10% 餘裕
                    head_reset(None, min(MOTOR_MAX_STEPS, int((i + MOTOR_RS_STEPS) * 1.1)))
                    return i
                
                if not HEAD_RESETTING:
                    head_reset(None)
                
                RT_MODE = 0
                # check=0: logged by the caller 由呼叫端記錄
                if check == 1:
                    pull_log("E", "Travel limit", grams, i)
                    return f"Travel limit {i}"
                
                return "Travel limit"
            
            if sw_front() == pressed and i > 200 and limit_check(sw_front, "FRONT", i):
                fatal_error("MOTOR", "Motor Reversed?", f"dir=forward pos={i}")
                return f"Motor Reversed? {i}"

            # Exceeding the maximum specified tension 超過最大指定張力
            # No HX711 data: the string is already released during a reset, so still leave the front switch
            # HX711 沒有資料：復位時線已放鬆，仍要前進離開前限位，否則下次無法開機
            if abort_gram < grams and not (grams == HX_LOST and HEAD_RESETTING):
                if not HEAD_RESETTING:
                    head_reset(None)
                RT_MODE = 0
                # No HX711 data is logged by the main loop 沒有資料的錯誤由主迴圈記錄
                if init and grams != HX_LOST:
                    logs_save("E", "MOTOR", "Over max tension", f"now={grams}g pos={i}")
                
                return pull_log("E", "Over max tension", grams, i) if check == 1 else "Over max tension"
            
            if i < 30 or tennis_g < grams:
                sleep_us(slow)
            else:
                wait = delay - ticks_diff(ticks_us(), start_time)
                if wait > 0:
                    sleep_us(wait)
            
            # One motor step 馬達走一步
            pul_pos(1)
            pul_neg(0)
            sleep_us(delay)
            pul_pos(0)
            pul_neg(1)
            sleep_us(delay)

        # Full travel used but the target was not reached 初拉走完行程仍未達標
        if check == 1:
            if MOTOR_STP == 1:
                return steps
            
            grams = TENSION_MON
            head_reset(None)
            RT_MODE = 0
            return pull_log("E", "Target Not Reached", grams, steps)
    finally:
        MOTOR_ON = 0
        MOTOR_STP = 0

# Tension decrease 張力減少
def backward(delay, steps, check):
    ticks_us, ticks_diff, sleep_us = time.ticks_us, time.ticks_diff, time.sleep_us
    pul_pos, pul_neg = PUL_POS.value, PUL_NEG.value
    sw_rear, sw_front = MOTOR_SW_REAR.value, MOTOR_SW_FRONT.value
    pressed = EXTRA_CONFIG["PRESSED_STATE"]
    slow = EXTRA_CONFIG["MOTOR_SPEED_V3"]
    LED_GREEN.off()
    set_direction(True)
    for i in range(0, steps):
        start_time = ticks_us()
        if sw_front() == pressed and limit_check(sw_front, "FRONT", i):
            # Constant pull: not expected here, release and leave the switch 恆拉減磅時不應碰到，放鬆並離開開關
            if not check:
                head_reset(None)
                return "Travel limit"
            
            time.sleep(0.2)
            delay = int(EXTRA_CONFIG["MOTOR_SPEED_V1"] * (11 - MOTOR_SPEED_LV) / 2)
            rel = forward(delay, MOTOR_RS_STEPS, 0, 0)
            # A single tension spike is not a failure: return to the switch and retry once (check=2)
            # 單次張力尖峰不算失敗：先退回前限位，再重走完整距離一次
            if rel == "Over max tension" and check == 1:
                logs_save("W", "RESET", "Reset retry", f"{rel} now={TENSION_MON}g")
                time.sleep(0.2)
                rel = backward(EXTRA_CONFIG["MOTOR_SPEED_V1"], MOTOR_RS_STEPS + 200, 2)
                if rel is None:
                    rel = "Front switch lost"
            
            return rel or 0
        
        if sw_rear() == pressed and i > 200 and limit_check(sw_rear, "REAR", i):
            fatal_error("MOTOR", "Motor Reversed?", f"dir=backward pos={i}")
            return f"{ERR_MSG[0]} {i}"

        if i < 30:
            sleep_us(slow)
        else:
            wait = delay - ticks_diff(ticks_us(), start_time)
            if wait > 0:
                sleep_us(wait)
        
        pul_pos(1)
        pul_neg(0)
        sleep_us(delay)
        pul_pos(0)
        pul_neg(1)
        sleep_us(delay)

# Bead clip head Reset 珠夾頭復位
# seek > 0 (boot only): search up to this many steps, the front switch must be found
# seek > 0（僅開機使用）：最多搜尋的步數，必須碰到前限位
def head_reset(step, seek=0):
    global HEAD_RESET_COUNT, HEAD_RESETTING
    # Full reset: 25% more than the longest pull, so a working front switch is always reached
    # 完整復位：比最長的拉線行程多 25%，前限位正常時一定碰得到
    full = seek or int(MOTOR_MAX_STEPS * 1.25)
    HEAD_RESETTING = 1
    LED_YELLOW.on()
    time.sleep(0.2)
    if seek:
        rel = backward(EXTRA_CONFIG["MOTOR_SPEED_V1"], full, 1)
    elif HEAD_RESET_COUNT == 99:
        rel = backward(EXTRA_CONFIG["MOTOR_SPEED_V1"], full, 1)
        HEAD_RESET_COUNT = 0
    elif step and EXTRA_CONFIG["HEAD_RESET"] == 1:
        rel = backward(EXTRA_CONFIG["MOTOR_SPEED_V1"], step, 1)
        HEAD_RESET_COUNT = HEAD_RESET_COUNT + 1
        grams = TENSION_MON
        # None = all steps done without touching the front switch. Without HX711 data the tension is unknown,
        # so also do the full reset, but do not log it as residual tension
        # None = 走完步數且沒碰到前限位（0 = 已碰到並離開，不必再復位）。沒有 HX711 資料時無法確認張力，
        # 也做一次完整復位，但不記成殘留張力
        if rel is None and abs(grams) > 100:
            rel = backward(EXTRA_CONFIG["MOTOR_SPEED_V1"], full, 1)
            if grams != HX_LOST:
                logs_save("W", "RESET", "Residual tension", f"now={grams}g pos={step}")
            
            HEAD_RESET_COUNT = 0
        else:
            # Step reset stops before the switch 計算步數的復位不會碰到開關
            full = 0
    else:
        rel = backward(EXTRA_CONFIG["MOTOR_SPEED_V1"], full, 1)
        HEAD_RESET_COUNT = HEAD_RESET_COUNT + 1
    
    if full and rel is None and ERR_MSG[0] == "":
        fatal_error("MOTOR", "ERR: Front Limit", f"steps={full}")
    
    HEAD_RESETTING = 0
    LED_YELLOW.off()
    if rel and ERR_MSG[0] == "":
        fatal_error("RESET", "ERR: Head Reset", f"{rel} now={TENSION_MON}g")
    
    # Fatal error during reset (Motor Reversed?): not ready 復位時發生致命錯誤，不亮綠燈
    if ERR_MSG[0]:
        return
    
    beepbeep(0.3)
    LED_GREEN.on()
    return rel

# LCD PUTSTR
def lcd_putstr(text, x, y, length):
    text = text[:length]
    text = f'{text :{" "}<{length}}'
    LCD.move_to(x, y)
    LCD.putstr(text)
    gc.collect()

# Button detection 按鈕偵測
def button_list(key):
    if BUTTON_LIST[key]:
        BUTTON_LIST[key] = 0
        return True
    else:
        return False

# errno check
def handle_error(e, func):
    mem = gc.mem_free()
    ERR_MSG[0] = f"{e}/MEM:{mem} bytes"
    logs_save("E", "SYS", e, f"{func} mem={mem} ver={VERSION}", e)

# Second core 第二核心
def tension_monitoring():
    try:
        global TENSION_MON, MOTOR_STP
        # HX711 zeroing 歸零 HX711
        v0_arr = []
        t0 = time.ticks_ms()
        while True:
            if val := hx.get_value_noblock():
                HX711["V0"].append(val)
                if (time.ticks_ms() - t0) > 1000:
                    v0_arr = sorted(HX711["V0"])
                    HX711["HX711_V0"] = v0_arr[int((len(v0_arr)/2))]
                    HX711["DIFF"] = v0_arr[-1] - v0_arr[0]
                    HX711["RATE"] = len(v0_arr)
                    HX711["CP_HZ"] = round(1 / HX711["RATE"], 3)
                    break
        
        hx_ms = time.ticks_ms()
        hx_lost = False
        while True:
            # Take the time before reading: a pause by a flash write must not look like a timeout
            # 先取時間再讀取，寫入快閃記憶體造成的暫停才不會被誤判為逾時
            now = time.ticks_ms()
            # Tension monitoring 張力監控
            val = hx.get_value_noblock()
            if hx_lost:
                pass
            elif val:
                hx_ms = now
                TENSION_MON = int((val-(HX711["HX711_V0"]))/100*(HX711_CAL/20))
                HX711["HX711_VAL"] = val
                if MOTOR_ON == 1:
                    if LB_CONV_G < (TENSION_MON * CORR_COEF):
                        MOTOR_STP = 1
            
            # No HX711 data for 0.5 s: report an overload, so the overload protection releases the string and stops
            # Kept until reboot, readings that come back later are not trusted
            # HX711 超過 0.5 秒沒有資料：視為超磅，由超磅保護放鬆並停機。維持到重新開機，之後恢復的讀值不再採用
            elif time.ticks_diff(now, hx_ms) > 500:
                hx_lost = True
                TENSION_MON = HX_LOST
                ERR_MSG[0] = ERR_MSG[0] or "ERR: HX711 Timeout"
            
            # Button detection 按鍵偵測
            for key in BUTTON_LIST:
                if globals()[key].value() == EXTRA_CONFIG["PRESSED_STATE"]:
                    BUTTON_LIST[key] = time.ticks_ms()
                elif BUTTON_LIST[key]:
                    if time.ticks_diff(time.ticks_ms(), BUTTON_LIST[key]) > BUTTON_CLICK_MS:
                        BUTTON_LIST[key] = 0
    
    except Exception as e:
        TENSION_MON = HX_LOST
        handle_error(e, "tension_monitoring()")

def display_tension_value(lb, unit=None):
    return round(lb * 0.45359237 if (unit or LB_KG_SELECT) in (2, "KG") else lb, 1)

def draw_target_values(lb, stretch_lb=None):
    lcd_putstr("{: >4.1f}".format(display_tension_value(lb)), 4, 0, 4)
    if stretch_lb is not None:
        lcd_putstr("{: >4.1f}".format(display_tension_value(min(LB_MAX, stretch_lb))), 9, 0, 4)

# System log viewer: LEFT = newer, RIGHT = older, SET = errors only / all, EXIT = continue boot
# 系統日誌檢視：左 = 較新，右 = 較舊，設定 = 只看異常／全部，離開 = 繼續開機
def sys_logs_read(show_all):
    rows = []
    for name in ('sys_log.1.txt', 'sys_log.txt'):
        if name in os.listdir():
            with open(name, 'r') as file:
                for line in file:
                    col = line.split(",", 6)
                    # Skip tracebacks and lines of older versions 略過 Traceback 與舊版格式
                    if len(col) == 7 and col[0].isdigit() and (show_all or col[3] != "I"):
                        rows.append(line.strip())
                        if len(rows) > 50:
                            rows.pop(0)
    
    return rows

def sys_logs_show():
    pressed = EXTRA_CONFIG["PRESSED_STATE"]
    show_all = False
    rows = sys_logs_read(show_all)
    if not rows:
        show_all = True
        rows = sys_logs_read(show_all)
    
    i = 0
    while True:
        LCD.clear()
        if rows:
            col = rows[-1 - i].split(",", 6)
            lcd_putstr(f"{col[3]} {col[4]} #{col[0]}", 0, 0, 14)
            lcd_putstr("{:02d}/{:02d}".format(i + 1, len(rows)), 15, 0, 5)
            lcd_putstr(col[5], 0, 1, I2C_NUM_COLS)
            # Wrap the data at spaces into two rows 現場數值依空白分成兩行
            y = 2
            text = ""
            for word in f"{col[6]} {col[1]}s {col[2]}T".split():
                if text and len(text) + 1 + len(word) > I2C_NUM_COLS:
                    lcd_putstr(text, 0, y, I2C_NUM_COLS)
                    y = y + 1
                    text = word
                    if y > 3:
                        break
                else:
                    text = f"{text} {word}" if text else word
            
            if y <= 3:
                lcd_putstr(text, 0, y, I2C_NUM_COLS)
        else:
            lcd_putstr("No errors logged" if not show_all else "No log entries", 0, 0, I2C_NUM_COLS)
            lcd_putstr("SET=All  EXIT=Boot", 0, 3, I2C_NUM_COLS)
        
        beepbeep(0.1)
        while True:
            key = None
            for pin in (BUTTON_LEFT, BUTTON_RIGHT, BUTTON_SETTING, BUTTON_EXIT):
                if pin.value() == pressed:
                    key = pin
            
            if key:
                time.sleep(0.05)
                while key.value() == pressed:
                    time.sleep(0.01)
                
                break
            
            time.sleep(0.01)
        
        if key is BUTTON_EXIT:
            LCD.clear()
            return
        elif key is BUTTON_LEFT:
            i = max(i - 1, 0)
        elif key is BUTTON_RIGHT:
            i = max(min(i + 1, len(rows) - 1), 0)
        else:
            show_all = not show_all
            rows = sys_logs_read(show_all)
            i = 0

# Motor timing is tuned for MicroPython 1.25; warn for 5 seconds, then continue
# 馬達時序以 MicroPython 1.25 調校，版本不符時提示 5 秒後繼續執行
def mpy_check():
    ver = sys.implementation.version
    if tuple(ver[:2]) == (1, 25):
        return
    
    mpy_text = ".".join(str(v) for v in ver[:3])
    lcd_putstr(" !! SYSTEM CHECK !! ", 0, 0, I2C_NUM_COLS)
    lcd_putstr(f"MicroPython {mpy_text}", 0, 1, I2C_NUM_COLS)
    lcd_putstr("Recommended: 1.25.0", 0, 2, I2C_NUM_COLS)
    for i in range(5, 0, -1):
        lcd_putstr(f"Continue in {i}s", 0, 3, I2C_NUM_COLS)
        time.sleep(1)

# Boot initialization 開機初始化
def init():
    try:
        global PROFILE_INDEX, PRESET_NUMBER, LB_KG_SELECT, LB_CONV_G, ABORT_LM, MOTOR_RS_STEPS, MOTOR_MAX_STEPS, BOOT_COUNT, ABORT_GRAM, BZ_SW, BZ_LEVEL, LOG_BOOT, RT_MODE, MOTOR_SPEED_RATIO, MOTOR_SPEED_LV, LB_MAX, DEFAULT_LB
        beta = ""
        if VERSION[-1].isalpha():
            beta = "(BETA)"
        mpy_check()
        lcd_putstr(" ==== PicoBETH ==== ", 0, 0, I2C_NUM_COLS)
        lcd_putstr(f"Ver {VERSION}{beta}", 0, 1, I2C_NUM_COLS)
        lcd_putstr(f"Date {VERDATE}", 0, 2, I2C_NUM_COLS)
        lcd_putstr("Ghub: 206cc/PicoBETH", 0, 3, I2C_NUM_COLS)
        time.sleep(1)
        lcd_putstr("", 0, 3, I2C_NUM_COLS)
        # Boot modes: hold a key while the dots are running, the dots turn into the name of the mode
        # 開機功能：進度點顯示期間按住按鍵，後面的點會依序換成功能名稱
        keys = ((BUTTON_SETTING, 1), (BUTTON_EXIT, 2), (BUTTON_UP, 3), (BUTTON_RIGHT, 5), (BUTTON_LEFT, 6))
        names = ("", "Hardware Test", "Factory Reset", "Reliability Test", "", "System Log", "Engineering Mode")
        boot_mode = 0
        text = ""
        for i in range(20):
            time.sleep(0.1)
            old_mode = boot_mode
            for key, mode in keys:
                if key.value() == EXTRA_CONFIG["PRESSED_STATE"]:
                    boot_mode = mode
            
            if boot_mode != old_mode:
                text = names[boot_mode]
            
            lcd_putstr(text[:1] or ".", i, 3, 1)
            text = text[1:]
        
        time.sleep(2)
        LCD.clear()
        if boot_mode in (1, 2, 3, 5):
            lcd_putstr(names[boot_mode], 0, 0, I2C_NUM_COLS)
            lcd_putstr("Mode", 0, 1, I2C_NUM_COLS)
            time.sleep(2)
        
        if boot_mode == 5:
            sys_logs_show()
        
        test_MOTOR_SPEED_LV = MOTOR_SPEED_LV
        config_read()
        # Failed boots are not counted, so they share the same number 開機失敗不計數，會共用同一個次數
        LOG_BOOT = BOOT_COUNT + 1
        logs_save("I", "BOOT", "Power on", "ver={} mpy={}".format(VERSION, ".".join(str(v) for v in sys.implementation.version[:3])))
        # Repair an over-range value saved by older versions (20KG only) 修正舊版存下的超範圍值
        if LOAD_CELL_KG == 20:
            LB_MAX = min(40, LB_MAX)
        DEFAULT_LB = min(DEFAULT_LB, LB_MAX)
        # LB&KG of older versions becomes LB 舊版的 LB&KG 改為 LB
        LB_KG_SELECT = 2 if LB_KG_SELECT == 2 else 1
        PROFILE_INDEX = max(0, min(25, int(PROFILE_INDEX)))
        PRESET_NUMBER = max(1, min(99, int(PRESET_NUMBER)))
        apply_main_profile(True)
        BZ_LEVEL = max(1, min(3, int(BZ_LEVEL)))
        ori_BZ_SW = BZ_SW
        ori_MOTOR_SPEED_LV = max(1, min(9, MOTOR_SPEED_LV))
        MOTOR_SPEED_LV = test_MOTOR_SPEED_LV
        BZ_SW = 1
        main_interface()
        lcd_putstr(f"{ori_MOTOR_SPEED_LV}", 10, 3, 1)
        LB_CONV_G = min(int((DEFAULT_LB * 453.59237) * ((PRE_STRECH + 100) / 100)), int(LB_MAX * 453.59237))
        lcd_putstr("Initializing HX711", 0, 2, I2C_NUM_COLS)
        _thread.start_new_thread(tension_monitoring, ())
 
        # 檢查 Load Cell 公斤數
        if LOAD_CELL_KG not in (20, 50):
            fatal_error("BOOT", f"ERR: Load Cell {LOAD_CELL_KG}")
        
        # Waiting for HX711 zeroing 等待 HX711 歸零
        i = 0
        while True:
            if HX711["RATE"] != 0:
                break
            
            if i > 20:
                fatal_error("HX711", "ERR: HX711@Zero #1")
                break
            
            i = i + 1
            time.sleep(0.1)

        # Skip the checks below when no HX711 data was received (keep "Zero #1") 未收到 HX711 資料時略過以下檢查
        hx_ok = HX711["RATE"] != 0

        # Sampling error less than 0.01 grams (HX711 damaged?) 取樣誤差過小於 0.01公克(HX711損壞?)
        if hx_ok and HX711["DIFF"] < 10:
            fatal_error("HX711", "ERR: HX711@Zero #2")

        # Check if HX711 RATE exceeds 75Hz 檢查 HX711 RATE 是否超過 75Hz
        if hx_ok and HX711["RATE"] < 75:
            fatal_error("HX711", f"ERR: HX711@{HX711['RATE']}Hz")

        # Sampling error exceeds HX711_DIFRT gram or is less than 0.2G. (unstable) 取樣誤差過大超過 HX711_DIFRT 或小於 0.2公克(不穩定)
        if hx_ok and (HX711["DIFF"] > (HX711_DIFRT * 1000) or 10 <= HX711["DIFF"] < 150):
            fatal_error("HX711", f"ERR: HX_DIFRT@{round(HX711['DIFF']/1000, 1)}G")

        # Standby error exceeds 5 grams (unstable) 待機誤差過大超過 5公克(不穩定)
        if abs(TENSION_MON) > 5:
            fatal_error("HX711", f"ERR: HX711@{abs(TENSION_MON)}G #2")
        
        # HX711 log
        hx_diff_g = int(abs(HX711_V0 - HX711["HX711_V0"]) / 100 * (HX711_CAL / 20))
        logs_save("I", "HX711", "Ready" if ERR_MSG[0] == "" else "Check failed", f"v0={HX711['HX711_V0']} diff={HX711['DIFF']} rate={HX711['RATE']} off={hx_diff_g}g cal={HX711_CAL:.2f}")

        # Check if any button is in the unpressed state 檢查是否有按鍵處於未按下狀態
        chk_sw = check_sw()
        if chk_sw:
            fatal_error("BOOT", f"ERR: {chk_sw}")

        if ERR_MSG[0] == "": 
            # Engineering Mode
            if boot_mode == 6:
                lcd_putstr("Engineering Mode", 0, 0, I2C_NUM_COLS)
                engineering_mode()
                # The menu may have raised ABORT_GRAM; keep the low limit until the motor check passes 還原開機自檢的低張力保護
                ABORT_GRAM = 1000
                main_interface()
            
            if boot_mode == 2:
                lcd_putstr("Factory Reset?", 0, 2, I2C_NUM_COLS)
                lcd_putstr("UP=Yes  DOWN=No", 0, 3, I2C_NUM_COLS)
                while True:
                    if button_list('BUTTON_UP'):
                        if 'config.cfg' in os.listdir():
                            os.rename('config.cfg', 'config.cfg'+'.bak')
                        
                        logs_save("I", "BOOT", "Factory reset")
                        machine.reset()
                    elif button_list('BUTTON_DOWN'):
                        main_interface()
                        break
            elif button_list('BUTTON_SETTING') or boot_mode == 1:
                logs_save("I", "BOOT", "Hardware test")
                hw_test(1, ori_BZ_SW)
                if ERR_MSG[0]:
                    return
            elif button_list('BUTTON_UP') or boot_mode == 3:
                RT_MODE = 1
            
            if FIRST_TEST == 1:
                logs_save("I", "BOOT", "Hardware test", "first boot")
                hw_test(0, ori_BZ_SW)
                if ERR_MSG[0]:
                    return
            
            time.sleep(3)
            # The HX711 may have failed while waiting 等待期間 HX711 可能已斷訊，不啟動馬達
            if ERR_MSG[0]:
                return
            
            lcd_putstr("Checking Motor...", 0, 2, I2C_NUM_COLS)
            head_reset(None, MOTOR_MAX_STEPS)
            # Stop here, do not drive the motor again 復位失敗即停止，不再驅動馬達
            if ERR_MSG[0]:
                return
            
            t0 = time.ticks_ms()
            rel = forward(int(EXTRA_CONFIG["MOTOR_SPEED_V1"] * (11 - MOTOR_SPEED_LV) / 2), MOTOR_MAX_STEPS, 0, 1)
            # The reset after reaching the rear switch failed 到達後限位後復位失敗
            if ERR_MSG[0]:
                return
            
            if not isinstance(rel, int):
                # None = full range without touching the rear switch 走完全程未碰到後限位
                if rel is None:
                    fatal_error("MOTOR", "ERR: Rear Limit", f"steps={MOTOR_MAX_STEPS}")
                else:
                    ERR_MSG[0] = rel
            else:
                MOTOR_MAX_STEPS = rel
                motor_time = time.ticks_ms() - t0
                MOTOR_SPEED_RATIO = round(MOTOR_MAX_STEPS/motor_time, 2)
                info = f"steps={MOTOR_MAX_STEPS} time={motor_time} mr={MOTOR_SPEED_RATIO} lv={MOTOR_SPEED_LV}"
                if MOTOR_MAX_STEPS < 5000:
                    fatal_error("MOTOR", "ERR: MAX STEPS", info)
                else:
                    logs_save("I", "MOTOR", "Ready", info)
                    MOTOR_RS_STEPS = int(MOTOR_MAX_STEPS / 20)
                    ABORT_LM = int(int(MOTOR_MAX_STEPS) * 0.4)
                    BZ_SW = ori_BZ_SW
                    head_reset(None, MOTOR_MAX_STEPS)
                    if ERR_MSG[0]:
                        return
                    
                    MOTOR_SPEED_LV = ori_MOTOR_SPEED_LV
                    if DEFAULT_LB > LB_MAX:
                        DEFAULT_LB = LB_MAX
                    ABORT_GRAM = (LB_MAX + 5) * 454
                    
                    LED_RED.off()
                    main_interface()
                    check_hx_calibration()
                    beepbeep(0.3)
                    BOOT_COUNT = BOOT_COUNT + 1
                    if ERR_MSG[0] == "":
                        config_save(0)

    except Exception as e:
        handle_error(e, "init()")

# Start increasing tension 開始增加張力
def start_tensioning():
    try:
        global MOTOR_ON, MOTOR_STP, TENSION_COUNT, CORR_COEF, KNOT_FLAG, LB_CONV_G, RT_MODE
        start_time = time.time()
        LCD.hide_cursor()
        lcd_putstr("Tensioning", 0, 2, I2C_NUM_COLS)
        lcd_putstr("     ", 15, 1, 5)
        if KNOT_FLAG == 0:
            LB_CONV_G = min(int((DEFAULT_LB * 453.59237) * ((PRE_STRECH + 100) / 100)), int(LB_MAX * 453.59237))
        else:
            LB_CONV_G = min(int((DEFAULT_LB * 453.59237) * ((KNOT + 100) / 100)), int(LB_MAX * 453.59237))
        
        rel = forward(int(EXTRA_CONFIG["MOTOR_SPEED_V1"] * (11 - MOTOR_SPEED_LV) / 2), MOTOR_MAX_STEPS, 1, 0)
        if isinstance(rel, int):
            head_pos = rel
        else:
            RT_MODE = 0
            lcd_putstr(f"{rel}", 0, 2, I2C_NUM_COLS)
            return 0       
        
        MOTOR_ON = 0
        abort_flag = 0
        ts_phase = 0
        cc_count_add = 0
        cc_add_flag = 0
        manual_flag = 1
        mt_ts = time.ticks_add(time.ticks_ms(), -500)
        target_flag = False
        forward_flag = False
        temp_LB_CONV_G = LB_CONV_G
        LED_YELLOW.off ()
        t0 = time.time()
        # Reached specified tension 到達指定張力
        while True:
            tension = TENSION_MON
            cp_phase = 0
            ft = 1
            # IAAA
            if ts_phase == 0:
                if abs(temp_LB_CONV_G - tension) < EXTRA_CONFIG["CP_FAST"]:
                    beepbeep(0.3)
                    tension_info(temp_LB_CONV_G, 3)
                    lcd_putstr("Target Reached", 0, 2, I2C_NUM_COLS)
                    lcd_putstr("S:---", 15, 1, 5)
                    if KNOT_FLAG == 0:
                        temp_LB_CONV_G = int((DEFAULT_LB - PS_LB) * 453.59237)
                        
                    if PRE_STRECH == 0 and KNOT_FLAG == 0:
                        t0 = time.time()
                        ts_phase = 2
                        temp_LB_CONV_G = int(DEFAULT_LB * 453.59237)
                        target_flag = True
                        LED_YELLOW.on()
                        if CP_SW == 1:
                            manual_flag = 1
                        else:
                            manual_flag = 0
                    else:
                        ts_phase = 1
                        
            elif ts_phase == 1:
                if (abs(temp_LB_CONV_G - tension) < (EXTRA_CONFIG["CP_SLOW"] * 2)) and (time.time() - t0) >= 1:
                    tension_info([tension, temp_LB_CONV_G], 1)
                    ts_phase = 2
                    if KNOT_FLAG == 0:
                        temp_LB_CONV_G = int(DEFAULT_LB * 453.59237)
                        
            elif target_flag == False and ts_phase == 2 and (temp_LB_CONV_G < (tension + EXTRA_CONFIG["CP_SLOW"])):
                t0 = time.time()
                LED_YELLOW.on()
                beepbeep(0.1)
                target_flag = True
                if CP_SW == 1:
                    manual_flag = 1
                else:
                    manual_flag = 0
            
            # Constant-pull increase 恆拉增加張力
            if (temp_LB_CONV_G + 5) > tension and (manual_flag == 1 or ts_phase == 0):
                diff_g = temp_LB_CONV_G - tension
                if diff_g > 906:
                    cp_phase = 2
                    if cc_add_flag == 0:
                        cc_count_add = cc_count_add + 1000
                elif diff_g < (EXTRA_CONFIG["CP_FAST"] * 2) and ts_phase == 2:
                    cp_phase = 0
                    cc_add_flag = 1
                    if diff_g > 10:
                        if PRE_STRECH == 0 and diff_g > 50:
                            cp_phase = 1
                        else:
                            ft = 2
                else:
                    ft = 2
                    cp_phase = 1
                    if cc_add_flag == 0:
                        cc_count_add = cc_count_add + 1
                
                abort_flag = forward(EXTRA_CONFIG["MOTOR_SPEED_V2"], ft, 0 ,0)
                head_pos = head_pos + ft
                forward_flag = True
                
            # Constant-pull decrease 恆拉減少張力
            if (temp_LB_CONV_G + (EXTRA_CONFIG["CP_SLOW"])) < tension and (manual_flag == 1 or ts_phase == 0):
                diff_g =  tension - temp_LB_CONV_G
                if diff_g < EXTRA_CONFIG["CP_FAST"] * (10 - (PRE_STRECH / 10)) and ts_phase == 2:
                    cp_phase = 0
                else:
                    cp_phase = 1
                
                abort_flag = backward(EXTRA_CONFIG["MOTOR_SPEED_V2"], ft, 0)
                head_pos = head_pos - ft
                forward_flag = False
                
            # forward()/backward() return an error string on abort 馬達函式回傳字串表示異常中止
            # Overload while holding, manual mode included 維持張力時超磅（含手動模式）
            # Outside the possible travel: wrong tension reading or a dead limit switch 超出可能的行程：張力讀值異常或限位失效
            if (tension > ABORT_GRAM or not 0 <= head_pos <= MOTOR_MAX_STEPS * 1.1) and not abort_flag:
                head_reset(None)
                abort_flag = "Over max tension" if tension > ABORT_GRAM else "Travel limit"
            
            if abort_flag:
                lcd_putstr(OPTIONS_DICT['MA_ARR'][CP_SW], 12, 3, 1)
                draw_target_values(DEFAULT_LB)
                abort_flag = pull_log("E", abort_flag, HX_LOST if TENSION_MON == HX_LOST else tension, head_pos)
                lcd_putstr(abort_flag, 0, 2, I2C_NUM_COLS)
                lcd_putstr("     ", 15, 1, 5)
                MOTOR_STP = 0
                RT_MODE = 0
                return 0
            
            # Manually increase tension 手動增加張力
            if button_list('BUTTON_UP') and RT_MODE == 0 and time.ticks_diff(time.ticks_ms(), mt_ts) > 250:
                if LB_KG_SELECT == 2:
                    temp_lb = (int(temp_LB_CONV_G / 499) + 1) / 2
                    temp_LB_CONV_G = min(int(temp_lb * 1000), int(LB_MAX * 453.59237))
                else:
                    temp_lb = (int(temp_LB_CONV_G / 226) + 1) / 2
                    temp_LB_CONV_G = min(int(temp_lb * 453.59237), int(LB_MAX * 453.59237))
                
                draw_target_values(temp_LB_CONV_G / 453.59237)
                mt_ts = time.ticks_ms()
                forward_flag = True
                time.sleep(0.2)
                beepbeep(0.1)
                    
            # Manually decrease tension 手動減少張力
            if button_list('BUTTON_DOWN') and RT_MODE == 0 and time.ticks_diff(time.ticks_ms(), mt_ts) > 250:
                mt_ts = time.ticks_ms()
                if LB_KG_SELECT == 2: 
                    temp_lb = (int(temp_LB_CONV_G / 499) - 1) / 2
                    temp_LB_CONV_G = min(int(temp_lb * 1000), int(LB_MAX * 453.59237))
                else:
                    temp_lb = (int(temp_LB_CONV_G / 226) - 1) / 2
                    temp_LB_CONV_G = min(int(temp_lb * 453.59237), int(LB_MAX * 453.59237))
                
                draw_target_values(temp_LB_CONV_G / 453.59237)
                forward_flag = False
                time.sleep(0.2)
                beepbeep(0.1)
                    
            # Manual & automatic adjustment toggle 手動&自動微調切換
            if button_list('BUTTON_SETTING') and RT_MODE == 0 and time.ticks_diff(time.ticks_ms(), mt_ts) > 500:
                mt_ts = time.ticks_ms()
                if manual_flag == 0:
                    manual_flag = 1
                else:
                    manual_flag = 0
                        
                lcd_putstr(OPTIONS_DICT['MA_ARR'][manual_flag], 12, 3, 1)
                beepbeep(0.1)
            
            # String Broken (suddenly less than 5 lb) 斷線(突然小於5磅)
            if tension < 2267:
                lcd_putstr(OPTIONS_DICT['MA_ARR'][CP_SW], 12, 3, 1)
                lcd_putstr("Resetting...", 0, 2, I2C_NUM_COLS)
                draw_target_values(DEFAULT_LB)
                head_reset(None)
                lcd_putstr("String Broken?", 0, 2, I2C_NUM_COLS)
                lcd_putstr("     ", 15, 1, 5)
                MOTOR_STP = 0
                RT_MODE = 0
                pull_log("W", "String Broken?", tension, head_pos)
                return 0
            
            # Exit & head button 取消與珠夾頭按鈕
            if JPLIEW or RT_MODE != 0:
                button_head_pressed = False
            else:
                button_head_pressed = button_list('BUTTON_HEAD')
            button_exit_pressed = button_list('BUTTON_EXIT')
            rt_mode_time = time.time() - t0
            rt_mode_pressed = (ts_phase == 2 and rt_mode_time >= 3 and RT_MODE != 0 and target_flag == True)
            # Not finished in 20 s: release without counting, rt_mode() reports the timeout
            # 20 秒內未完成：放鬆且不計次數，由 rt_mode() 回報逾時
            if RT_MODE != 0 and time.time() - start_time >= 20:
                pull_log("W", "Not settled", tension, head_pos)
                head_reset(None)
                return 0
            
            if button_head_pressed or button_exit_pressed or rt_mode_pressed:
                #CC參數自動調整
                if EXTRA_CONFIG["CORR_COEF_AUTO"] == 1:
                    if cc_count_add >= 1000 and CORR_COEF >= 1.1:
                        CORR_COEF = CORR_COEF - 0.05
                    elif cc_count_add > 20:
                        CORR_COEF = CORR_COEF - 0.01
                    elif cc_count_add == 0 and CORR_COEF <= 1.0:
                        CORR_COEF = CORR_COEF + 0.03
                    elif cc_count_add < 10:
                        CORR_COEF = CORR_COEF + 0.01
                    
                    CORR_COEF = max(0.95, min(CORR_COEF, 1.2))
                
                lcd_putstr(OPTIONS_DICT['MA_ARR'][CP_SW], 12, 3, 1)
                lcd_putstr("Resetting...", 0, 2, I2C_NUM_COLS)
                draw_target_values(DEFAULT_LB)
                head_reset(head_pos)
                check_hx_calibration()
                lcd_putstr("     ", 15, 1, 5)
                MOTOR_STP = 0
                if ts_phase == 2:
                    TENSION_COUNT = TENSION_COUNT + 1
                    if KNOT_FLAG == 1:
                        KNOT_FLAG = 0
                        lcd_putstr(OPTIONS_DICT['PSKT_ARR'][KNOT_FLAG], 14, 0, 2)
                        lcd_putstr("{: >2d}".format(PRE_STRECH), 17, 0, 2)
                    
                    config_save(0)
                else:
                    pull_log("I", "Stopped early", tension, head_pos)
                return 0
            
            # Slow Constant-Pull 慢速恆拉
            if cp_phase == 0: 
                tension_info([tension, temp_LB_CONV_G], 1)
                if ts_phase == 2:
                    s_time = time.time() - t0
                    if s_time > 999 or target_flag == False:
                        s_time = "---"
                    else:
                        s_time = "{:>3d}".format(s_time)
                    lcd_putstr(s_time, 17, 1, 3)
                else:
                    lcd_putstr("   ", 17, 1, 3)
            # Fast Constant-Pull 快速恆拉
            elif cp_phase == 1:
                if forward_flag == True:
                    time.sleep(HX711["CP_HZ"])
                else:
                    time.sleep_us(EXTRA_CONFIG["MOTOR_SPEED_V1"])

    except Exception as e:
        handle_error(e, "start_tensioning()")

# Main screen 主畫面
def setting_ts():
    try:
        global DEFAULT_LB, PRE_STRECH, CURSOR_XY_TS_TEMP, KNOT_FLAG, KNOT, PROFILE_INDEX, PRESET_NUMBER
        pressed = EXTRA_CONFIG["PRESSED_STATE"]
        i = CURSOR_XY_TS_TEMP
        draw_target_values(DEFAULT_LB, DEFAULT_LB * ((KNOT if KNOT_FLAG else PRE_STRECH) + 100) / 100)
        last_set_time = time.ticks_ms()
        LCD.move_to(TS_ARR[i][0], TS_ARR[i][1])
        LCD.blink_cursor_on()
        beepbeep(0.04)
        while True:
            # Action of pressing the up or down button 按下上下鍵動作
            if BUTTON_UP.value() == pressed or BUTTON_DOWN.value() == pressed:
                step = 1 if BUTTON_UP.value() == pressed else -1
                x, y = TS_ARR[i]
                percent = KNOT if KNOT_FLAG else PRE_STRECH
                # PF: [A][01] load the preset, an empty one resets to 20.0 LB / 9.0 KG and PS 0
                # 切換設定檔並載入，空的設定檔回到 20.0 LB／9.0 KG、預拉 0
                if y == 1:
                    if x == 5:
                        PROFILE_INDEX = (PROFILE_INDEX + step) % 26
                    else:
                        PRESET_NUMBER = profile_number(PRESET_NUMBER, step, x == 8)
                    
                    apply_main_profile()
                    percent = PRE_STRECH
                    lcd_putstr(OPTIONS_DICT['UNIT_ARR'][LB_KG_SELECT], 0, 0, 2)
                
                # Tension digits, in the selected unit 張力位數，依目前單位調整
                elif x < 8:
                    value = display_tension_value(DEFAULT_LB) + step * {4: 10, 5: 1, 7: 0.1}[x]
                    DEFAULT_LB = max(LB_MIN, min(LB_MAX, value / 0.45359237 if LB_KG_SELECT == 2 else round(value, 1)))
                
                # Pre-Stretch or knot tying switch 預拉或打結切換
                elif x == 14:
                    KNOT_FLAG = 1 - KNOT_FLAG
                    percent = KNOT if KNOT_FLAG else PRE_STRECH
                
                # Pre-Stretch or knot 10-digit setting 設定預拉或打結十位數
                elif x == 17:
                    if percent < 5:
                        percent = 10 if step > 0 else 0
                    else:
                        percent = percent + step * 10
                
                # Pre-Stretch or knot single-digit setting 設定預拉或打結個位數
                else:
                    percent = percent + step * (1 if percent < 5 or (percent == 5 and step < 0) else 5)
                
                if KNOT_FLAG == 1:
                    percent = KNOT = max(KNOT_RANG[0], min(KNOT_RANG[1], percent))
                else:
                    percent = PRE_STRECH = max(0, min(EXTRA_CONFIG["PS_MAX"], percent))
                
                LCD.blink_cursor_off()
                LCD.hide_cursor()
                lcd_putstr(OPTIONS_DICT['PSKT_ARR'][KNOT_FLAG], 14, 0, 2)
                lcd_putstr("{: >2d}".format(percent), 17, 0, 2)
                draw_target_values(DEFAULT_LB, DEFAULT_LB * (percent + 100) / 100)
                draw_main_profile_label()
                LCD.move_to(x, y)
                LCD.show_cursor()
                LCD.blink_cursor_on()
                last_set_time = time.ticks_ms()
                beepbeep(0.1)
                time.sleep(0.1)

            # Action of pressing the left or right button 按下左右鍵動作
            if BUTTON_RIGHT.value() == pressed or BUTTON_LEFT.value() == pressed:
                LCD.hide_cursor()
                LCD.blink_cursor_on()
                i = (i + (1 if BUTTON_RIGHT.value() == pressed else -1)) % len(TS_ARR)
                CURSOR_XY_TS_TEMP = i
                LCD.move_to(TS_ARR[i][0], TS_ARR[i][1])
                last_set_time = time.ticks_ms()
                beepbeep(0.1)
                time.sleep(0.1)

            # Action of pressing the exit button 按下離開鍵動作
            if button_list('BUTTON_EXIT') or (time.ticks_diff(time.ticks_ms(), last_set_time) > (1.8 * 1000)):
                config_save(0)
                LCD.blink_cursor_off()
                LCD.hide_cursor()
                time.sleep(0.1)
                beepbeep(0.04)
                return 0
            
    except Exception as e:
        handle_error(e, "setting_ts()")

# Tension presets (PF), same file as PicoBETH-J 張力設定檔，與 J 版共用格式
# presets.json: {"A01": {"unit": "LB", "tension": 20.0, "ps": 0}, ...}
# Read and written one record at a time, so many presets do not use up the memory of the Pico
# 逐筆讀寫，設定檔再多也不會用光 Pico 的記憶體
def profile_items():
    if 'presets.json' in os.listdir():
        with open('presets.json') as file:
            text = ""
            while True:
                data = file.read(128)
                text = text + data
                while "}" in text:
                    item, text = text.split("}", 1)
                    i = item.rfind("{")
                    if i > 0 and item[:i].count('"') == 2:
                        yield item[:i].split('"')[1], item[i:] + "}"
                
                # End of file or damaged file 檔案結束或損毀
                if not data or len(text) > 512:
                    return

def profile_key(group, number):
    return "{}{:02d}".format(chr(65 + group), number)

# 01-99: tens digit = change by 10, ones digit = change by 1 十位數加減 10，個位數加減 1
def profile_number(number, step, tens):
    if tens:
        return (number + step * 10) % 100 or (10 if step > 0 else 90)
    
    return (number - 1 + step) % 99 + 1

# Return (unit, tension in LB, PS), or None if empty or not valid for this machine 空的或不適用本機時回傳 None
def profile_load(key):
    result = None
    try:
        for name, text in profile_items():
            if name == key:
                data = json.loads(text)
                unit, lb, ps = data["unit"], float(data["tension"]), int(data["ps"])
                if unit == "KG":
                    lb = lb / 0.45359237
                
                # 0.2 LB margin: the limits rounded to 0.1 KG are slightly out of range 上下限換算成 0.1 KG 時會略為超出
                if unit in ("LB", "KG") and LB_MIN - 0.2 < lb < LB_MAX + 0.2 and 0 <= ps <= EXTRA_CONFIG["PS_MAX"] and ps % 5 == 0:
                    result = unit, max(LB_MIN, min(LB_MAX, lb)), ps
    
    except (OSError, ValueError, KeyError, TypeError, OverflowError):
        pass
    
    return result

# Save one preset, data=None deletes it. The old file is kept until the new one is complete
# 儲存一筆設定檔，data=None 為刪除。新檔寫完才取代舊檔
def profile_save(key, data):
    try:
        with open('presets.tmp', 'w') as file:
            mark = "{"
            for name, text in profile_items():
                if name != key:
                    file.write('{}"{}": {}'.format(mark, name, text))
                    mark = ", "
            
            if data:
                file.write('{}"{}": {}'.format(mark, key, json.dumps(data)))
                mark = ""
            
            file.write("{}" if mark == "{" else "}")
        
        os.rename('presets.tmp', 'presets.json')
        return True
    
    # ValueError: damaged presets.json with unreadable characters 檔案損毀，含無法解讀的字元
    except (OSError, ValueError) as e:
        # Give the space of the unfinished file back 刪除未完成的暫存檔，釋放空間
        if 'presets.tmp' in os.listdir():
            os.remove('presets.tmp')
        
        logs_save("E", "SET", "Preset save failed", key, e)
        return False

# "*" = empty preset, "!" = main screen differs from the preset 星號 = 空設定檔，驚嘆號 = 主畫面與設定檔不同
def draw_main_profile_label():
    mark = "*"
    if PF_REC:
        unit, lb, ps = PF_REC
        same = OPTIONS_DICT['UNIT_ARR'][LB_KG_SELECT] == unit and PRE_STRECH == ps
        mark = " " if same and display_tension_value(DEFAULT_LB) == display_tension_value(lb) else "!"
    
    # The timer uses columns 14-19 第 14-19 欄是計時器
    lcd_putstr("PF: [{}][{:02d}]{}".format(chr(65 + PROFILE_INDEX), PRESET_NUMBER, mark), 0, 1, 14)

# Apply the selected preset. keep_current=True (boot): an empty preset keeps the values of config.cfg
# 套用目前設定檔。keep_current=True（開機）：空的設定檔保留 config.cfg 的數值
def apply_main_profile(keep_current=False):
    global PF_REC, LB_KG_SELECT, DEFAULT_LB, PRE_STRECH, KNOT_FLAG
    PF_REC = profile_load(profile_key(PROFILE_INDEX, PRESET_NUMBER))
    if PF_REC:
        LB_KG_SELECT = OPTIONS_DICT['UNIT_ARR'].index(PF_REC[0], 1)
        DEFAULT_LB, PRE_STRECH = PF_REC[1:]
    elif not keep_current:
        DEFAULT_LB = 9.0 / 0.45359237 if LB_KG_SELECT == 2 else 20.0
        PRE_STRECH = 0
    
    KNOT_FLAG = 0

def draw_profile_row(unit, lb, ps, mark=" "):
    text = "--.- PS:--" if lb is None else "{: >4.1f} PS:{:02d}".format(display_tension_value(lb, unit), ps)
    lcd_putstr(f"{unit}:{text}{mark}[S][D]", 0, 2, I2C_NUM_COLS)

# Preset editor 1-7, does not change the main screen values 設定檔編輯，不會改變主畫面的數值
# LEFT / RIGHT = move, UP / DOWN = change, SET on [S] = save, SET on [D] = delete
def profile_setting_editor():
    pressed = EXTRA_CONFIG["PRESSED_STATE"]
    cells = ((14, 1), (17, 1), (18, 1), (0, 2), (3, 2), (4, 2), (6, 2), (12, 2), (15, 2), (18, 2))
    group, number = PROFILE_INDEX, PRESET_NUMBER
    unit = OPTIONS_DICT['UNIT_ARR'][LB_KG_SELECT]
    i = 0
    load = True
    beepbeep(0.1)
    button_release('BUTTON_SETTING')
    while True:
        if load:
            load = False
            key = profile_key(group, number)
            saved = profile_load(key)
            lb = ps = None
            if saved:
                unit, lb, ps = saved
        
        # "*" = changed but not saved yet 已修改但尚未存檔
        data = lb is not None and {"unit": unit, "tension": display_tension_value(lb, unit), "ps": ps}
        changed = data and not (saved and saved[0] == unit and saved[2] == ps and display_tension_value(saved[1], unit) == data["tension"])
        LCD.hide_cursor()
        lcd_putstr(f"PROFILE SET: [{key[0]}][{key[1:]}]", 0, 1, I2C_NUM_COLS)
        draw_profile_row(unit, lb, ps, "*" if changed else " ")
        LCD.move_to(cells[i][0], cells[i][1])
        LCD.show_cursor()
        LCD.blink_cursor_on()
        while True:
            time.sleep(0.03)
            step = 1 if BUTTON_UP.value() == pressed else -1 if BUTTON_DOWN.value() == pressed else 0
            confirm = button_list('BUTTON_SETTING') or step
            if button_list('BUTTON_EXIT'):
                LCD.blink_cursor_off()
                LCD.hide_cursor()
                beepbeep(0.1)
                button_release('BUTTON_EXIT')
                return
            
            if button_list('BUTTON_RIGHT'):
                i = (i + 1) % len(cells)
                beepbeep(0.1)
                button_release('BUTTON_RIGHT')
                break
            
            if button_list('BUTTON_LEFT'):
                i = (i - 1) % len(cells)
                beepbeep(0.1)
                button_release('BUTTON_LEFT')
                break
            
            if i >= 8 and confirm:
                # Two short beeps = done, one long beep = nothing to do or failed 兩短聲 = 完成，一長聲 = 無內容或失敗
                if i == 8:
                    done = data and (not changed or profile_save(key, data))
                else:
                    done = saved and profile_save(key, None)
                
                load = done or i == 9
                beepbeep(0.05 if done else 0.3)
                if done:
                    time.sleep(0.08)
                    beepbeep(0.05)
                
                for name in ('BUTTON_SETTING', 'BUTTON_UP', 'BUTTON_DOWN'):
                    button_release(name)
                
                break
            
            if step:
                if i == 0:
                    group = (group + step) % 26
                    load = True
                elif i < 3:
                    number = profile_number(number, step, i == 1)
                    load = True
                elif i == 3:
                    unit = "LB" if unit == "KG" else "KG"
                # First press on an empty preset only fills in the default values 空設定檔第一次按只帶入預設值
                elif lb is None:
                    lb = 9.0 / 0.45359237 if unit == "KG" else 20.0
                    ps = 0
                elif i < 7:
                    lb = round(data["tension"] + step * (10, 1, 0.1)[i - 4], 1)
                    lb = max(LB_MIN, min(LB_MAX, lb / 0.45359237 if unit == "KG" else lb))
                else:
                    ps = (ps + step * 5) % (EXTRA_CONFIG["PS_MAX"] // 5 * 5 + 5)
                
                beepbeep(0.05)
                time.sleep(0.15)
                break

SCROLL_STATE = {}

# Settings pages 1-1 to 1-7 (same style as PicoBETH-J) 設定選單，樣式同 J 版
SETTING_MENU = (
    ("Motor Speed:", "Adjust motor speed level"),
    ("Display Unit:", "Select LB / KG display unit"),
    ("Const Pull:", "Enable constant pull mode"),
    ("HX711 CAL:", "Calibrate load cell tension"),
    ("Buzzer:", "Adjust buzzer volume level"),
    ("System Info:", "View software / hardware information"),
    ("PROFILE SET:", "")
)

# LCD PUTSTR with marquee 跑馬燈（同 J 版）
# Text longer than length: pause -> scroll to the end -> pause -> clear -> restart.
# Non-blocking, call it repeatedly. marquee=False writes the text once and resets the state.
# 文字超過 length 時：停留 -> 捲到結尾 -> 停留 -> 清除 -> 重新開始。不會卡住程式，需在迴圈中重複呼叫
def lcd_putstr2(text, x, y, length, marquee=False, interval_ms=300, pause_s=3):
    key = (x, y, length)
    state = SCROLL_STATE.get(key)
    now = time.ticks_ms()
    if not marquee or state is None or state[0] != text:
        lcd_putstr(text[:length], x, y, length)
        SCROLL_STATE[key] = [text, 0, now] if marquee else None
        return
    
    last = len(text) - length
    if last <= 0:
        return
    
    # state: [text, offset, time], offset -1 = cleared
    offset = state[1]
    if time.ticks_diff(now, state[2]) < (pause_s * 1000 if offset in (0, last) else interval_ms):
        return
    
    offset = -1 if offset == last else offset + 1
    lcd_putstr(text[offset:offset + length] if offset >= 0 else "", x, y, length)
    state[1] = offset
    state[2] = now

# Wait until the key is released, one press = one action 等待放開按鍵，按一次只動作一次
def button_release(key):
    while globals()[key].value() == EXTRA_CONFIG["PRESSED_STATE"]:
        time.sleep(0.01)
    
    time.sleep(0.05)
    BUTTON_LIST[key] = 0

# Settings screen 設定頁面
# LEFT / RIGHT = page, UP / DOWN = change, SET = open, EXIT = save and return
# 左右 = 換頁，上下 = 調整，設定 = 進入，離開 = 存檔返回
def setting():
    try:
        global CURSOR_XY_TEMP, LB_KG_SELECT, DEFAULT_LB, CURSOR_XY_TS_TEMP, CP_SW, BZ_SW, BZ_LEVEL, MOTOR_SPEED_LV
        pressed = EXTRA_CONFIG["PRESSED_STATE"]
        down_count = 0
        setting_interface()
        beepbeep(0.1)
        button_release('BUTTON_SETTING')
        while True:
            i = CURSOR_XY_TEMP
            if i != 6:
                lcd_putstr2(SETTING_MENU[i][1], 0, 2, I2C_NUM_COLS, marquee=True)
            
            for key, step in (('BUTTON_RIGHT', 1), ('BUTTON_LEFT', -1)):
                if button_list(key):
                    CURSOR_XY_TEMP = max(0, min(len(SETTING_MENU) - 1, i + step))
                    down_count = 0
                    setting_interface()
                    beepbeep(0.1)
                    button_release(key)
            
            if i != CURSOR_XY_TEMP:
                continue
            
            if button_list('BUTTON_SETTING'):
                if i == 3:
                    setting_hx_calibration()
                    setting_interface()
                elif i == 5:
                    setting_system_info()
                    setting_interface()
                elif i == 6:
                    profile_setting_editor()
                    setting_interface()
            
            elif i == 5:
                # Hidden entry: press DOWN 5 times on System Info 隱藏入口：在 System Info 按 5 次下鍵進入工程選單
                if button_list('BUTTON_DOWN'):
                    down_count = down_count + 1
                    beepbeep(0.05)
                    button_release('BUTTON_DOWN')
                    if down_count >= 5:
                        down_count = 0
                        beepbeep(0.1)
                        engineering_mode()
                        setting_interface()
            
            elif i not in (3, 6) and (BUTTON_UP.value() == pressed or BUTTON_DOWN.value() == pressed):
                step = 1 if BUTTON_UP.value() == pressed else -1
                # Motor speed 馬達速度
                if i == 0:
                    MOTOR_SPEED_LV = max(1, min(9, MOTOR_SPEED_LV + step))
                # Display unit 顯示單位
                elif i == 1:
                    # Same as PicoBETH-J: the tension returns to 20.0 LB / 9.0 KG 同 J 版，切換單位時張力回到 20.0 LB／9.0 KG
                    CURSOR_XY_TS_TEMP = 1
                    LB_KG_SELECT = 3 - LB_KG_SELECT
                    DEFAULT_LB = 9.0 / 0.45359237 if LB_KG_SELECT == 2 else 20.0
                # Constant pull 恆拉
                elif i == 2:
                    CP_SW = 1 - CP_SW
                # Buzzer volume Off <-> L1 <-> L2 <-> L3 蜂鳴器音量
                else:
                    level = max(0, min(3, (BZ_LEVEL if BZ_SW == 1 else 0) + step))
                    BZ_SW = 1 if level else 0
                    BZ_LEVEL = level or BZ_LEVEL
                
                setting_value_update()
                beepbeep(0.1)
                time.sleep(0.15)
            
            if button_list('BUTTON_EXIT'):
                config_save(0)
                time.sleep(0.1)
                beepbeep(0.1)
                button_release('BUTTON_EXIT')
                return 0
            
            time.sleep(0.05)
    
    except Exception as e:
        handle_error(e, "setting()")

# HX711 calibration editor HX711 校正頁面
def setting_hx_calibration():
    global HX711_CAL, HX711_V0, FIRST_TEST
    pressed = EXTRA_CONFIG["PRESSED_STATE"]
    digits = ((15, 10), (16, 1), (18, 0.1), (19, 0.01))
    i = 0
    lcd_putstr(" ==== HX CAL  ==== ", 0, 0, I2C_NUM_COLS)
    lcd_putstr("Calibration:", 0, 1, I2C_NUM_COLS)
    lcd_putstr("< > DIGIT  UP/DOWN", 0, 2, I2C_NUM_COLS)
    lcd_putstr("SET=SAVE   EXIT=BACK", 0, 3, I2C_NUM_COLS)
    # The press that opened this page must not save 進入本頁的那次按鍵不可視為存檔
    button_release('BUTTON_SETTING')
    while True:
        # "S" = changed but not saved yet 數值已改但尚未存檔
        LCD.hide_cursor()
        lcd_putstr("S" if HX711['HX711_CAL'] != HX711_CAL else " ", 13, 1, 1)
        lcd_putstr("{:5.2f}".format(HX711_CAL), 15, 1, 5)
        LCD.move_to(digits[i][0], 1)
        LCD.show_cursor()
        LCD.blink_cursor_on()
        beepbeep(0.1)
        time.sleep(0.1)
        while True:
            step = 0
            if BUTTON_UP.value() == pressed:
                step = digits[i][1]
            elif BUTTON_DOWN.value() == pressed:
                step = -digits[i][1]
            
            if step:
                HX711_CAL = max(LOAD_CELL_KG - 10, min(LOAD_CELL_KG + 10, round(HX711_CAL + step, 2)))
                if FIRST_TEST == 2:
                    FIRST_TEST = 0
                
                break
            
            if BUTTON_RIGHT.value() == pressed:
                i = (i + 1) % 4
                break
            
            if BUTTON_LEFT.value() == pressed:
                i = (i - 1) % 4
                break
            
            # SET always saves, so a correct default value can be confirmed too 按設定一律存檔，數值未變也視為完成校正
            if button_list('BUTTON_SETTING'):
                HX711_V0 = HX711["HX711_V0"]
                config_save(1)
                logs_save("I", "SET", "Calibration", f"cal={HX711_CAL:.2f} v0={HX711_V0}")
                button_release('BUTTON_SETTING')
                break
            
            if button_list('BUTTON_EXIT'):
                beepbeep(0.1)
                button_release('BUTTON_EXIT')
                return
            
            time.sleep(0.01)

# System information page 系統資訊頁面
def setting_system_info():
    beepbeep(0.1)
    lcd_putstr(f"SW:V{VERSION}_{VERDATE}", 0, 0, I2C_NUM_COLS)
    lcd_putstr(f"HX:{HX711['DIFF']/1000:.1f}g/{min(HX711['V0'])}/{HX711['RATE']}Hz", 0, 1, I2C_NUM_COLS)
    lcd_putstr(f"MR:{MOTOR_SPEED_RATIO: >1.2f} MS:{int(EXTRA_CONFIG['MOTOR_SPEED_V1']):02d} {BOOT_COUNT: >5d}B", 0, 2, I2C_NUM_COLS)
    lcd_putstr(f"CC:{CORR_COEF: >1.2f}  EXIT=BACK", 0, 3, I2C_NUM_COLS)
    while not button_list('BUTTON_EXIT'):
        time.sleep(0.05)
    
    beepbeep(0.1)
    button_release('BUTTON_EXIT')

# Update only the value field, so the page does not flicker 只更新數值，避免畫面閃爍
def setting_value_update():
    i = CURSOR_XY_TEMP
    if i == 0:
        text = f"L{MOTOR_SPEED_LV}"
    elif i == 1:
        text = OPTIONS_DICT['UNIT_ARR'][LB_KG_SELECT]
    elif i == 2:
        text = OPTIONS_DICT['ONOFF_ARR'][CP_SW].strip()
    elif i == 3:
        # "*" = changed but not saved yet 數值已改但尚未存檔
        text = "{:.2f}{}".format(HX711_CAL, "*" if HX711['HX711_CAL'] != HX711_CAL else "")
    elif i == 4:
        text = OPTIONS_DICT['BUZZER_ARR'][BZ_LEVEL if BZ_SW == 1 else 0]
    else:
        text = "v" + VERSION
    
    lcd_putstr("{:>7}".format(text), 13, 1, 7)

# Settings interface 設定介面顯示
def setting_interface():
    LCD.blink_cursor_off()
    LCD.hide_cursor()
    lcd_putstr(f" ==== MENU 1-{CURSOR_XY_TEMP + 1} ==== ", 0, 0, I2C_NUM_COLS)
    lcd_putstr2("", 0, 2, I2C_NUM_COLS)
    if CURSOR_XY_TEMP == 6:
        key = profile_key(PROFILE_INDEX, PRESET_NUMBER)
        lcd_putstr(f"PROFILE SET: [{key[0]}][{key[1:]}]", 0, 1, I2C_NUM_COLS)
        draw_profile_row(*(profile_load(key) or (OPTIONS_DICT['UNIT_ARR'][LB_KG_SELECT], None, None)))
    else:
        lcd_putstr(SETTING_MENU[CURSOR_XY_TEMP][0], 0, 1, 13)
        setting_value_update()
    
    lcd_putstr(f"[\x7FB N\x7E SET]  {TENSION_COUNT:>6}T", 0, 3, I2C_NUM_COLS)

# Main screen 主畫面顯示
def main_interface():
    global PF_REC
    PF_REC = profile_load(profile_key(PROFILE_INDEX, PRESET_NUMBER))
    LCD.hide_cursor()
    lcd_putstr(f"{OPTIONS_DICT['UNIT_ARR'][LB_KG_SELECT]}:     /--.- {OPTIONS_DICT['PSKT_ARR'][KNOT_FLAG]}:  %", 0, 0, I2C_NUM_COLS)
    draw_main_profile_label()
    lcd_putstr("", 14, 1, 6)
    lcd_putstr("", 0, 2, I2C_NUM_COLS)
    lcd_putstr(f"=PICO=   L{MOTOR_SPEED_LV} {OPTIONS_DICT['MA_ARR'][CP_SW]}", 0, 3, I2C_NUM_COLS)
    draw_target_values(DEFAULT_LB)
    lcd_putstr(f"{KNOT if KNOT_FLAG else PRE_STRECH: >2d}", 17, 0, 2)

# Timer 計時器顯示
def show_timer():
    if TIMER:
        LCD.hide_cursor()
        lcd_putstr("   m  ", 14, 1, 6)
        timer_diff = TIMER_FLAG - TIMER
        if timer_diff < 0:
            return 0
        
        lcd_putstr("{: >3d}".format(int(timer_diff / 60)), 14, 1, 3)
        lcd_putstr("{: >2d}".format(timer_diff % 60), 18, 1, 2)

# Hardware Functional Testing 硬體功能測試
def hw_test(flag, ori_BZ_SW):
    global FIRST_TEST, BZ_SW
    keys = ("SETTING", "UP", "DOWN", "LEFT", "RIGHT", "EXIT", "HEAD")
    leds = ((LED_GREEN, "Green"), (LED_YELLOW, "Yellow"), (LED_RED, "Red"))
    LED_RED.off()
    i = 1
    while True:
        # T1-T7: buttons 按鍵
        if i <= 7:
            text = "Press " + keys[i - 1]
            key = "BUTTON_" + keys[i - 1]
        # T8-T9: limit switches 限位開關
        elif i <= 9:
            text = "Hit REAR LIMIT" if i == 8 else "Hit FRONT LIMIT"
            key = "MOTOR_SW_REAR" if i == 8 else "MOTOR_SW_FRONT"
        # T10-T12: LED
        elif i <= 12:
            text = leds[i - 10][1] + " LED on?"
            key = "BUTTON_SETTING"
            leds[i - 10][0].on()
            lcd_putstr("[Press SET]", 0, 3, 14)
        elif i <= 15:
            text = ("Buzzer beeping?", "RIGHT=Forward?", "LEFT=Backward?")[i - 13]
            key = "BUTTON_SETTING"
        else:
            text = "Pull > 1000g"
            key = None
            lcd_putstr(" ", 0, 3, 14)
        
        lcd_putstr(f"T{i}: {text}", 0, 2, I2C_NUM_COLS)
        rel = None
        if i == 13:
            beepbeep(0.2)
        elif i == 14 and button_list('BUTTON_RIGHT'):
            rel = forward(EXTRA_CONFIG["MOTOR_SPEED_V2"], 500, 0, 0)
        elif i == 15 and button_list('BUTTON_LEFT'):
            rel = backward(EXTRA_CONFIG["MOTOR_SPEED_V2"], 500, 1)
        elif i == 16 and abs(TENSION_MON) > 1000:
            lcd_putstr(f"T{i}: ALL TEST PASS", 0, 2, I2C_NUM_COLS)
            logs_save("I", "BOOT", "Hardware test passed")
            FIRST_TEST = 2
            if flag == 0:
                BZ_SW = ori_BZ_SW
                config_save(0)
            
            lcd_putstr("EXIT=Reboot", 0, 3, I2C_NUM_COLS)
            while True:
                if button_list('BUTTON_EXIT'):
                    machine.reset()
        
        if ERR_MSG[0]:
            return
        
        if rel:
            logs_save("W", "MOTOR", rel, f"hardware test T{i}")
        
        if key and button_list(key):
            if 10 <= i <= 12:
                leds[i - 10][0].off()
            
            lcd_putstr(f"T{i}: PASS", 0, 2, I2C_NUM_COLS)
            if i <= 9:
                lcd_putstr("", 0, 3, 14)
            
            i = i + 1
            time.sleep(0.1)
        
        tension_info(None, 0)

# Reliability Testing Mode 穩定性測試模式
def rt_mode():
    try:
        global RT_MODE, PRE_STRECH, DEFAULT_LB, TIMER, CP_SW, CORR_COEF, RT_BASE_LB
        tmp_TENSION_COUNT = TENSION_COUNT
        tmp_RT_MODE = RT_MODE
        if RT_MODE == 1:
            if 'rt_logs.txt' in os.listdir():
                os.remove('rt_logs.txt')
                
            if 'rt_logs.1.txt' in os.listdir():
                os.remove('rt_logs.1.txt')
            # Restored when the test ends 測試結束後恢復
            RT_SAVE.update({"DEFAULT_LB":DEFAULT_LB, "PRE_STRECH":PRE_STRECH, "CP_SW":CP_SW})
            CP_SW = 1
            PRE_STRECH = 10
            RT_CC[0], RT_CC[1] = CORR_COEF, CORR_COEF
            TIMER = time.time()
            lcd_putstr("{: >2d}".format(PRE_STRECH), 17, 0, 2)
            
            # Select the test range (same as PicoBETH-J) 選擇測試範圍（同 J 版）
            #   DOWN = Badminton 20-30 LB
            #   UP   = Tennis 50-60 LB, only when Max Tension is over 60 LB (50KG load cell)
            tennis_ok = LB_MAX > 60
            
            # Ignore an UP still held from the boot RT-mode entry 忽略開機時仍按住的上鍵
            pressed = EXTRA_CONFIG["PRESSED_STATE"]
            while BUTTON_UP.value() == pressed or BUTTON_DOWN.value() == pressed:
                time.sleep(0.01)
            
            time.sleep(0.2)
            BUTTON_LIST['BUTTON_UP'] = 0
            BUTTON_LIST['BUTTON_DOWN'] = 0
            text = "DOWN=Badminton 20-30"
            if tennis_ok:
                text = text + " / UP=Tennis 50-60"
            
            lcd_putstr2("", 0, 2, I2C_NUM_COLS)
            while True:
                lcd_putstr2(text, 0, 2, I2C_NUM_COLS, marquee=True)
                if button_list('BUTTON_DOWN'):
                    RT_BASE_LB = 20
                    break
                
                if tennis_ok and button_list('BUTTON_UP'):
                    RT_BASE_LB = 50
                    break
                
                time.sleep(0.02)
            
            beepbeep(0.1)
            logs_save("I", "RT", "Started", f"range={RT_BASE_LB}-{RT_BASE_LB + 10}")
        
        if RT_MODE % 10 == 0:
            RT_CC[0] = random.uniform(0.95, 1.2)
            CORR_COEF = RT_CC[0]
        
        # RT_BASE_LB + 0-10 LB, never above Max Tension 起始值加 0-10 磅，不超過最大張力
        DEFAULT_LB = min(RT_BASE_LB + (RT_MODE % 11), LB_MAX)
        draw_target_values(DEFAULT_LB)
        draw_main_profile_label()
        lcd_putstr("    --G", 13, 3, 7)
        t0 = time.time()
        start_tensioning()
        # Fatal error: keep the test count on screen and stop 致命錯誤，保留測試次數並停止
        if ERR_MSG[0]:
            lcd_putstr("{: >5d}R".format(tmp_RT_MODE), 14, 3, 6)
            logs_save("I", "RT", "Stopped", f"count={tmp_RT_MODE}")
            RT_MODE = 0
            return
        
        rtm_time = (time.time() - t0)
        lcd_putstr("{: >4d}".format(min(int((time.time() - TIMER) / 60), 9999)) + "m", 15, 1, 5)
        tension_info(None, 2)    
        rt_str = f"{TENSION_COUNT}T/{CORR_COEF:.2f}/{RT_CC[0]:.2f}/{rtm_time}"
        lcd_putstr(rt_str, 0, 2, I2C_NUM_COLS)
        if button_list('BUTTON_UP'):
            time.sleep(5)
        
        lcd_putstr("SET=Stop RT Mode", 0, 2, I2C_NUM_COLS)
        if button_list('BUTTON_SETTING'):
            RT_MODE = 0
            beepbeep(0.1)
            lcd_putstr("RT Mode: Stopped", 0, 2, I2C_NUM_COLS)
            logs_save("I", "RT", "Stopped by user", f"count={tmp_RT_MODE}")
        elif rtm_time >= 20:
            RT_MODE = 0
            beepbeep(0.1)
            lcd_putstr("RT Mode: Timeout", 0, 2, I2C_NUM_COLS)
            logs_save("E", "RT", "Timeout", f"count={tmp_RT_MODE} time={rtm_time}")
        elif (tmp_TENSION_COUNT + 1) != TENSION_COUNT:
            RT_MODE = 0
            beepbeep(0.1)
            lcd_putstr(ERR_MSG[1], 0, 2, I2C_NUM_COLS)
            logs_save("I", "RT", "Stopped", f"count={tmp_RT_MODE}")
        
        if RT_MODE != 0:
            try:
                with open('rt_logs.txt', 'a') as file:
                    file.write(f"{RT_MODE}/{rt_str}\n")
                
                if RT_MODE % 1000 == 0:
                    os.rename('rt_logs.txt', 'rt_logs.1.txt')
            except OSError:
                pass
            
            RT_MODE = RT_MODE + 1
        else:
            lcd_putstr("{: >4d}".format(min(int((time.time() - TIMER) / 60), 9999)) + "m", 15, 1, 5)
            lcd_putstr("{: >5d}R".format(tmp_RT_MODE), 14, 3, 6)
            while True:
                if button_list('BUTTON_EXIT'):
                    break
            
            TIMER = 0
            CORR_COEF = RT_CC[1]
            globals().update(RT_SAVE)
            RT_SAVE.clear()
            main_interface()
            check_hx_calibration()
            beepbeep(0.1)
            # The same press must not start the timer 同一次按鍵不可順便啟動計時器
            button_release('BUTTON_EXIT')
            
    except Exception as e:
        handle_error(e, "rt_mode()")

def check_sw():
    lcd_putstr("Checking Switches...", 0, 2, I2C_NUM_COLS)
    check_count = 0
    while check_count < 3:
        for key in BUTTON_LIST:
            if button_list(key):
                return key
    
        check_count = check_count + 1
        time.sleep(0.3)
    
    return False

# Idle status: "Ready", or keep reminding until HX711 is calibrated (tensioning is still allowed)
# 待機文字：正常顯示 Ready，尚未校正時持續提醒，但不禁止拉線（校正需要拉線）
def check_hx_calibration():
    # A changed value works at once but is lost at power off until saved with SET in 1-4
    # 校正值修改後立即生效，但要在 1-4 按 SET 才會存檔，否則關機後消失
    if HX711['HX711_CAL'] != HX711_CAL:
        lcd_putstr("HX711 CAL not saved", 0, 2, I2C_NUM_COLS)
        return
    
    hx_diff_g = int((HX711["HX711_V0"] - HX711_V0) / 100 * (HX711_CAL / 20))
    if abs(hx_diff_g) > 45:
        if HX711_V0 == 0:
            hx_str = "Calibrate HX711!"
        else:
            hx_str = "Check HX711 Cal."
        lcd_putstr(f"{hx_str}", 0, 2, I2C_NUM_COLS)
        
        # Checked repeatedly while idle, log only once per boot 待機時會反覆檢查，每次開機只記錄一次
        if HX711["WARN"] != hx_str:
            HX711["WARN"] = hx_str
            logs_save("W", "HX711", hx_str, f"off={hx_diff_g}g")
    else:
        lcd_putstr("Calibrate HX711!" if HX711_V0 == 0 else "Ready", 0, 2, I2C_NUM_COLS)

def process_setting_item(item):
    global LB_MAX, LOAD_CELL_KG, ABORT_GRAM, HX711_CAL, JPLIEW, HX711_V0, PS_LB, DEFAULT_LB

    pressed = EXTRA_CONFIG["PRESSED_STATE"]
    try:
        LCD.move_to(MENU_LIST_ARR[item][2][0], 1)
        LCD.blink_cursor_on()
        cursor_x = 0
        change_flag = False
        move_flag = False
        temp_LOAD_CELL_KG = LOAD_CELL_KG
        old = globals()[MENU_LIST_ARR[item][3]]
        edited = False
        beepbeep(0.2)
        while True:
            if item == "9-1":
                if BUTTON_UP.value() == pressed or BUTTON_DOWN.value() == pressed:
                    LOAD_CELL_KG = 70 - LOAD_CELL_KG
                    
                    # 如設定 LOAD_CELL 需重新校正
                    if temp_LOAD_CELL_KG != LOAD_CELL_KG:
                        if LOAD_CELL_KG == 20:
                            HX711_CAL = 20
                        elif LOAD_CELL_KG == 50:
                            HX711_CAL = 50
                            
                        HX711_V0 = 0
                        config_save(1)
                        
                    temp_LOAD_CELL_KG = LOAD_CELL_KG
                    val_item = f"{LOAD_CELL_KG}KG"
                    change_flag = True
            
            elif item == "9-2":
                if BUTTON_LEFT.value() == pressed:
                    cursor_x = (cursor_x - 1) % 2
                    move_flag = True
                
                elif BUTTON_RIGHT.value() == pressed:
                    cursor_x = (cursor_x + 1) % 2
                    move_flag = True

                elif cursor_x == 0:
                    if BUTTON_UP.value() == pressed:
                        LB_MAX = LB_MAX + 10
                        change_flag = True
                    elif BUTTON_DOWN.value() == pressed:
                        LB_MAX = LB_MAX - 10
                        change_flag = True
                        
                elif cursor_x == 1:
                    if BUTTON_UP.value() == pressed:
                        LB_MAX = LB_MAX + 1
                        change_flag = True
                    elif BUTTON_DOWN.value() == pressed:
                        LB_MAX = LB_MAX - 1
                        change_flag = True
                
                if change_flag:
                    if LOAD_CELL_KG == 20:
                        LB_MAX = max(35, min(40, LB_MAX))
                    elif LOAD_CELL_KG == 50:
                        LB_MAX = max(35, min(70, LB_MAX))
                    ABORT_GRAM = (LB_MAX + 5) * 454
                    val_item = f"{LB_MAX}LB"

            elif item == "9-3":
                if BUTTON_UP.value() == pressed or BUTTON_DOWN.value() == pressed:
                    JPLIEW = 1 - JPLIEW
                    val_item = OPTIONS_DICT['HEAD'][JPLIEW]
                    change_flag = True
            
            elif item == "9-7":
                if BUTTON_UP.value() == pressed or BUTTON_DOWN.value() == pressed:
                    if BUTTON_UP.value() == pressed:
                        PS_LB = min(PS_LB + 1, 9)
                    elif BUTTON_DOWN.value() == pressed:
                        PS_LB = max(PS_LB - 1, 0)
                    
                    val_item = f"{PS_LB}LB"
                    change_flag = True
            
            if button_list('BUTTON_EXIT'):
                LCD.blink_cursor_off()
                # Apply the limits to the final values only 離開時才依最終設定限制張力
                if LOAD_CELL_KG == 20:
                    LB_MAX = min(40, LB_MAX)
                ABORT_GRAM = (LB_MAX + 5) * 454
                DEFAULT_LB = min(DEFAULT_LB, LB_MAX)
                config_save(0)
                if edited:
                    logs_save("I", "SET", MENU_LIST_ARR[item][0].rstrip(":"), f"{old}->{globals()[MENU_LIST_ARR[item][3]]} max={LB_MAX} cal={HX711_CAL:.2f}")
                
                button_release('BUTTON_EXIT')
                return
                
            if change_flag == True:
                edited = True
                lcd_putstr(f"{val_item}", (I2C_NUM_COLS - len(val_item)), 1, len(val_item))
                LCD.move_to(MENU_LIST_ARR[item][2][0] + cursor_x, 1)
                config_save(0)
                beepbeep(0.1)
                change_flag = False

            if move_flag:
                LCD.move_to(MENU_LIST_ARR[item][2][0] + cursor_x, 1)
                beepbeep(0.1)
                move_flag = False
                
            time.sleep(0.15)
        
    except Exception as e:
        handle_error(e, "process_setting_item()") 

# Engineering Mode 設定頁面
def engineering_mode():
    try:
        global MENU_TEMP
    
        lcd_putstr(" ==== MENU     ==== ", 0, 0, I2C_NUM_COLS)
        lcd_putstr(f"[\x7FB N\x7E SET]  {TENSION_COUNT:>6}T", 0, 3, I2C_NUM_COLS)
        
        menu_len = len(MENU_LIST_ARR)

        sort_item = []
        for key in MENU_LIST_ARR:
            sort_item.append(key)
            
        sort_item.sort()

        i = MENU_TEMP
        
        while True:
            key = sort_item[i]
            val = MENU_LIST_ARR[sort_item[i]]
            lcd_putstr(f"{val[0]}", 0, 1, I2C_NUM_COLS)
            lcd_putstr2("", 0, 2, I2C_NUM_COLS)
            lcd_putstr(f"{key}", 11, 0, 3)
            
            # 顯示 itme 數值
            val_item = ""
            if key == '9-1':
                val_item = f"{globals()[MENU_LIST_ARR[key][3]]}KG"
            elif key == '9-2':
                val_item = f"{str(globals()[MENU_LIST_ARR[key][3]])}LB"
            elif key == '9-3':
                val_item = f"{OPTIONS_DICT['HEAD'][globals()[MENU_LIST_ARR[key][3]]]}"
            elif key == '9-4':
                val_item = f"{HX711['RATE']}Hz"
            elif key == '9-5':
                val_item = f"{str(HX711['DIFF'] / 1000)[:3]}G"
            elif key == '9-6':
                val_item = f"{globals()[MENU_LIST_ARR[key][3]]}"
            elif key == '9-7':
                val_item = f"{globals()[MENU_LIST_ARR[key][3]]}LB"
            
            lcd_putstr(f"{val_item}", (I2C_NUM_COLS - len(val_item)), 1, len(val_item))
            LCD.hide_cursor()
            
            while True:
                lcd_putstr2(val[1], 0, 2, I2C_NUM_COLS, marquee=True)
                if button_list('BUTTON_RIGHT'):
                    i = min(i + 1, menu_len - 1)
                    MENU_TEMP = i
                    break
                    
                elif button_list('BUTTON_LEFT'):
                    i = max(i - 1, 0)
                    MENU_TEMP = i
                    break
                    
                elif button_list('BUTTON_SETTING'):
                    if MENU_LIST_ARR[key][2][0] != None:
                        process_setting_item(key) 
                        
                    break
                    
                elif button_list('BUTTON_EXIT'):
                    beepbeep(0.1)
                    button_release('BUTTON_EXIT')
                    return
                    
                time.sleep(0.1)
            
            beepbeep(0.15)
            button_release('BUTTON_RIGHT')
            button_release('BUTTON_LEFT')
    
    except Exception as e:
        handle_error(e, "engineering_mode()")

init()
try:
    ts_info_time = time.ticks_ms()
    v0_arr = []
    while True:
        # Limit switch false triggers, at most 50 lines per boot 限位誤觸發，每次開機最多記 50 筆
        for item in SW_NOISE:
            sw_noise_count = sw_noise_count + 1
            if sw_noise_count <= 50:
                logs_save("W", "SWITCH", "False trigger", "{} {}us pos={}".format(*item))
        
        SW_NOISE.clear()
        # Check fatal errors before handling any button 先檢查致命錯誤，再處理按鍵
        if ERR_MSG[0]:
            # Set by the second core, which must not write files 由第二核心設定，不可在該處寫檔
            if ERR_MSG[0] == "ERR: HX711 Timeout":
                logs_save("E", "HX711", ERR_MSG[0])
            
            LED_RED.on()
            lcd_putstr(ERR_MSG[0], 0, 2, I2C_NUM_COLS)
            beepbeep(3)
            break
        
        if RT_MODE == 0:
            # Start tensioning 開始張緊
            if button_list('BUTTON_HEAD'):
                start_tensioning()
                if ERR_MSG[0]:
                    continue
                
                show_timer()
            
            # Setting mode 設定模式
            if button_list('BUTTON_SETTING'):
                beepbeep(0.1)
                setting()
                main_interface()
                check_hx_calibration()
                beepbeep(0.1)
                show_timer()
            
            # Timer switch & Head reset 計時器開關 & 珠夾復位
            if button_list('BUTTON_EXIT'):
                press_time = time.ticks_ms()
                while BUTTON_EXIT.value() == EXTRA_CONFIG["PRESSED_STATE"]:
                    if time.ticks_diff(time.ticks_ms(), press_time) > 1000:
                        head_reset(None)
                        break
                
                if ERR_MSG[0]:
                    continue
                
                if time.ticks_diff(time.ticks_ms(), press_time) <= 1000:
                    if TIMER:
                        if TIMER_FLAG:
                            TIMER = 0
                            TIMER_FLAG = 0
                            lcd_putstr("      ", 14, 1, 6)
                        else:
                            TIMER_FLAG = time.time()
                    else:
                        TIMER = time.time()
                        lcd_putstr("   m  ", 14, 1, 6)
                    
                beepbeep(0.5)
            
            # Tension increment/decrement setting 加減張力設定
            if button_list('BUTTON_UP') or button_list('BUTTON_DOWN') or button_list('BUTTON_LEFT') or button_list('BUTTON_RIGHT'):
                setting_ts()
            
            # Tension display update 張力顯示更新
            if time.ticks_diff(time.ticks_ms(), ts_info_time) > 100:
                LCD.hide_cursor()
                tension_info(None, 0)
                if TIMER:
                    if TIMER_FLAG == 0:
                        timer_diff = time.time() - TIMER
                        lcd_putstr("{: >3d}".format(int(timer_diff / 60)), 14, 1, 3)
                        lcd_putstr("{: >2d}".format(timer_diff % 60), 18, 1, 2)
                
                LCD.move_to(TS_ARR[CURSOR_XY_TS_TEMP][0], TS_ARR[CURSOR_XY_TS_TEMP][1])
                LCD.show_cursor()
                ts_info_time = time.ticks_ms()
            
        # Reliability Testing Mode 穩定性測試模式
        else:
            rt_mode()
        
        # 自動 V0 修正
        # Use every reading only once 每筆讀值只使用一次，避免重複計入舊資料
        hx_val = HX711["HX711_VAL"]
        if hx_val is not None:
            HX711["HX711_VAL"] = None
            # Skip readings over 100 g so a load is not taken as zero. Also accept values near the
            # calibrated zero, to recover when the machine was booted with a load.
            # 超過 100g 不列入，避免把外力當成零點；接近校正時零點的也接受，開機時受力才能恢復
            limit = 200000 / HX711_CAL
            if abs(hx_val - HX711["HX711_V0"]) < limit or abs(hx_val - HX711_V0) < limit:
                v0_arr.append(hx_val)
        
        if len(v0_arr) > 500:
            v0_arr = sorted(v0_arr)
            HX711["HX711_V0"] = v0_arr[int(len(v0_arr) / 2)]
            v0_arr = []
            check_hx_calibration()
            gc.collect()
        
        time.sleep(0.01)
    
except Exception as e:
    handle_error(e, "main_loop()")
