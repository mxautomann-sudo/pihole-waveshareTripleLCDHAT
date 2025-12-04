#!/usr/bin/python
# -*- coding: UTF-8 -*-
#import chardet
import os
import sys
import time
import logging
import spidev as SPI
import subprocess
sys.path.append("..")
from lib import LCD_0inch96
from lib import LCD_1inch3
from lib import Gain_Param
from PIL import Image,ImageDraw,ImageFont
import RPi.GPIO as GPIO
import re
import math
import requests
import json

# Raspberry Pi pin configuration:
RST_0 =24
DC_0 = 4
BL_0 = 13
bus_0 = 0
device_0 = 0

RST_1 =23
DC_1 = 5
BL_1 = 12
bus_1 = 0
device_1 = 1

RST = 27
DC = 22
BL = 19
bus = 1
device = 0

logging.basicConfig(level=logging.DEBUG)

try:
    disp_0 = LCD_0inch96.LCD_0inch96(spi=SPI.SpiDev(bus_0, device_0),spi_freq=10000000,rst=RST_0,dc=DC_0,bl=BL_0,bl_freq=1000)
    disp_1 = LCD_0inch96.LCD_0inch96(spi=SPI.SpiDev(bus_1, device_1),spi_freq=10000000,rst=RST_1,dc=DC_1,bl=BL_1,bl_freq=1000)
    disp = LCD_1inch3.LCD_1inch3(spi=SPI.SpiDev(bus, device),spi_freq=10000000,rst=RST,dc=DC,bl=BL)

    gain = Gain_Param.Gain_Param()

    disp.Init()
    disp_0.Init()
    disp_1.Init()

    disp.clear()
    disp_0.clear()
    disp_1.clear()

    disp.bl_DutyCycle(100)
    disp_0.bl_DutyCycle(100)
    disp_1.bl_DutyCycle(100)

    image1 = Image.new("RGB", (disp_0.width, disp_0.height), "BLACK")
    draw = ImageDraw.Draw(image1)
    Font2 = ImageFont.truetype("../Font/Font00.ttf",20)
    Font3 = ImageFont.truetype("../Font/Font00.ttf",17)
    Font4 = ImageFont.truetype("../Font/Font00.ttf",35)
    while True:
        #IP
        ip = gain.GET_IP()
        Font1 = ImageFont.truetype("../Font/Font00.ttf",15)
        draw.text((5, 0), 'IP : '+ip, fill = 0x3cbdc4,font=Font1)

        #time
        time_t = time.strftime("%H:%M:%S", time.localtime())
        time_D = time.strftime("%Y-%m-%d ", time.localtime())
        draw.text((5, 25), "Date: "+time_D, fill = 0x46D017,font=Font1)
        draw.text((5, 50), "Time: "+time_t, fill = 0xf7ba47,font=Font1)
        disp_0.ShowImage(image1)
        draw.rectangle((0,0,disp_0.width,disp_0.height),fill = "BLACK") #Cache area covered with white

        #CPU usage
        CPU_usage= os.popen('top -bi -n 2 -d 0.02').read().split('\n\n\n')[0].split('\n')[2]
        CPU_usage= re.sub('[a-zA-z%(): ]','',CPU_usage)
        CPU_usage= CPU_usage.split(',')
        CPU_usagex =100 - eval(CPU_usage[3])
        draw.text((5, 0), "CPU Usage: " + str(math.floor(CPU_usagex))+'%', fill = 0x0b46e3,font=Font1,)

        #Message
        #ads
        image3 = Image.new("RGB", (disp.width, disp.height), "BLACK")
        draw1 = ImageDraw.Draw(image3)
        image4 = Image.open('../pic/ad.jpg')
        disp.ShowImage(image4)
        time.sleep(2)
        
        #Total queries
        response1 = requests.get('http://pi.fritz.box/api/stats/summary')
        data_total = response1.json()
        total_queries = data_total["queries"]["total"]
        draw1.text((20, 0), 'Total Queries : ' + str(total_queries), fill=0xffffff, font=Font2)
        #Ads Blocked
        response2 = requests.get('http://pi.fritz.box/api/stats/summary')
        data_ads = response2.json()
        ads_today = data_ads["queries"]["blocked"]
        draw1.text((60, 30), 'Ads blocked', fill=0xffffff, font=Font2)
        draw1.text((70, 60), str(ads_today), fill=0x0b46e3, font=Font4)
        #Last Blocked
        response3 = requests.get('http://pi.fritz.box/api/stats/recent_blocked')
        data_last = response3.json()
        last_blocked = data_last["blocked"][0]
        draw1.text((60, 110), 'Last blocked', fill=0xffffff, font=Font2)
        draw1.text((5, 140), str(last_blocked), fill=0xffffff, font=Font3)
        #Percent Blocked
        response4 = requests.get('http://pi.fritz.box/api/stats/summary')
        data_percent = response4.json()
        percent_blocked = data_percent["queries"]["percent_blocked"]
        draw1.text((20, 160), 'Percentage Blocked ', fill=0xffffff, font=Font2)
        draw1.text((100, 190), str(math.floor(percent_blocked))+'%', fill=0x46D017, font=Font4)
        
        disp.ShowImage(image3)
        #logging.info("show image")  
        draw1.rectangle((0,0,disp.width, disp.height), "BLACK")
        time.sleep(30)
        
        #TEMP
        temp_t = gain.GET_Temp()
        draw.text((5, 25), "Temp: "+str(math.floor(temp_t))+'℃', fill = 0x0088ff,font=Font1)

        #System disk usage
        x = os.popen('df -h /')
        i2 = 0
        while 1:
            i2 = i2 + 1
            line = x.readline()
            if i2==2:
                Capacity_usage = line.split()[4] # Memory usage (%)
                Hard_capacity = int(re.sub('[%]','',Capacity_usage))
                break

        draw.text((5, 50), "Disk Usage: "+str(math.floor(Hard_capacity))+'%', fill = 0x986DFC,font=Font1) # BGR

        disp_1.ShowImage(image1)
        draw.rectangle((0,0,disp_0.width,disp_0.height),fill = "BLACK")
        time.sleep(0.01)


    disp_0.module_exit()
    disp_1.module_exit()
    logging.info("quit:")
except IOError as e:
    logging.info(e)
except KeyboardInterrupt:
    disp_0.module_exit()
    disp_1.module_exit()
    logging.info("quit:")
    exit()

