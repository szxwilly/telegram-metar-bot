import requests
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

# =============================
# 填你的KEY
# =============================

TELEGRAM_TOKEN = "8552566212:AAHUHSS-7izwB4JEJv81kNHy42zgCfAzdJM"
AVIATIONSTACK_KEY = "97dd5b94799da967c2617ac8c664e24c"

# =============================
# 常用机场 IATA → ICAO
# =============================

AIRPORTS = {
"PEK":"ZBAA","PKX":"ZBAD","PVG":"ZSPD","SHA":"ZSSS",
"CAN":"ZGGG","SZX":"ZGSZ","HKG":"VHHH","TPE":"RCTP",
"HND":"RJTT","NRT":"RJAA","KIX":"RJBB",
"ICN":"RKSI","GMP":"RKSS",
"SIN":"WSSS","BKK":"VTBS","DMK":"VTBD",
"KUL":"WMKK","CGK":"WIII",
"DEL":"VIDP","BOM":"VABB",
"DXB":"OMDB","DOH":"OTHH",
"IST":"LTFM",
"LHR":"EGLL","CDG":"LFPG","FRA":"EDDF",
"AMS":"EHAM","MAD":"LEMD","FCO":"LIRF",
"JFK":"KJFK","LGA":"KLGA","EWR":"KEWR",
"LAX":"KLAX","SFO":"KSFO","SEA":"KSEA",
"ORD":"KORD","DFW":"KDFW","ATL":"KATL"
}

# =============================
# IATA → ICAO
# =============================

def get_icao(code):

    code = code.upper()

    if len(code) == 4:
        return code

    return AIRPORTS.get(code, code)

# =============================
# METAR
# =============================

def get_metar(icao):

    url=f"https://aviationweather.gov/api/data/metar?ids={icao}&format=raw"

    try:
        r=requests.get(url,timeout=10)

        if r.status_code==200 and r.text.strip():
            return r.text.strip()

    except:
        pass

    return "METAR unavailable"

# =============================
# TAF
# =============================

def get_taf(icao):

    url=f"https://aviationweather.gov/api/data/taf?ids={icao}&format=raw"

    try:
        r=requests.get(url,timeout=10)

        if r.status_code==200 and r.text.strip():
            return r.text.strip()

    except:
        pass

    return "TAF unavailable"

# =============================
# NOTAM
# =============================

def get_notam(icao):

    url=f"https://api.aviationapi.com/v1/notams?apt={icao}"

    try:

        r=requests.get(url,timeout=10)

        data=r.json()

        if icao in data and data[icao]:

            text=""

            for n in data[icao][:5]:
                text+=n["notam"]+"\n\n"

            return text

    except:
        pass

    return "No NOTAM"

# =============================
# 航班查询
# =============================

def get_flight(flight):

    url=f"http://api.aviationstack.com/v1/flights?access_key={AVIATIONSTACK_KEY}&flight_iata={flight}"

    r=requests.get(url)

    data=r.json()

    if not data["data"]:
        return None

    f=data["data"][0]

    dep=f["departure"]["iata"]
    arr=f["arrival"]["iata"]

    dep_icao=get_icao(dep)
    arr_icao=get_icao(arr)

    return {
        "airline":f["airline"]["name"],
        "dep_airport":f["departure"]["airport"],
        "dep_iata":dep,
        "dep_icao":dep_icao,
        "dep_time":f["departure"]["scheduled"],
        "arr_airport":f["arrival"]["airport"],
        "arr_iata":arr,
        "arr_icao":arr_icao,
        "arr_time":f["arrival"]["scheduled"],
        "status":f["flight_status"]
    }

# =============================
# START
# =============================

async def start(update:Update,context:ContextTypes.DEFAULT_TYPE):

    msg="""
Welcome
Produced by Willy

/flight CA981
/metar VHHH
/taf VHHH
/notam VHHH
/airport VHHH
"""

    await update.message.reply_text(msg)

# =============================
# FLIGHT
# =============================

async def flight(update:Update,context:ContextTypes.DEFAULT_TYPE):

    if not context.args:

        await update.message.reply_text("Usage: /flight CA981")

        return

    flight_number=context.args[0]

    data=get_flight(flight_number)

    if not data:

        await update.message.reply_text("Flight not found")

        return

    dep_metar=get_metar(data["dep_icao"])
    arr_metar=get_metar(data["arr_icao"])
    arr_taf=get_taf(data["arr_icao"])
    arr_notam=get_notam(data["arr_icao"])

    fr=f"https://www.flightradar24.com/{flight_number}"

    msg=f"""
Flight {flight_number}

Airline
{data['airline']}

Route
{data['dep_iata']} → {data['arr_iata']}

Departure
{data['dep_airport']}
{data['dep_time']}

Arrival
{data['arr_airport']}
{data['arr_time']}

Status
{data['status']}

METAR {data['dep_icao']}
{dep_metar}

METAR {data['arr_icao']}
{arr_metar}

TAF {data['arr_icao']}
{arr_taf}

NOTAM {data['arr_icao']}
{arr_notam}

FR24
{fr}
"""

    await update.message.reply_text(msg)

# =============================
# METAR
# =============================

async def metar(update:Update,context:ContextTypes.DEFAULT_TYPE):

    if not context.args:
        return

    icao=get_icao(context.args[0])

    m=get_metar(icao)

    await update.message.reply_text(m)

# =============================
# TAF
# =============================

async def taf(update:Update,context:ContextTypes.DEFAULT_TYPE):

    if not context.args:
        return

    icao=get_icao(context.args[0])

    t=get_taf(icao)

    await update.message.reply_text(t)

# =============================
# NOTAM
# =============================

async def notam(update:Update,context:ContextTypes.DEFAULT_TYPE):

    if not context.args:
        return

    icao=get_icao(context.args[0])

    n=get_notam(icao)

    await update.message.reply_text(n)

async def airport(update:Update,context:ContextTypes.DEFAULT_TYPE):

    if not context.args:
        await update.message.reply_text("Usage: /airport PEK")
        return

    code=context.args[0]

    icao=get_icao(code)

    metar=get_metar(icao)
    taf=get_taf(icao)
    notam=get_notam(icao)

    msg=f"""
Airport {code}/{icao}

METAR
{metar}

TAF
{taf}

NOTAM
{notam}
"""

    await update.message.reply_text(msg)

# =============================
# MAIN
# =============================

def main():

    app=ApplicationBuilder().token("8552566212:AAHUHSS-7izwB4JEJv81kNHy42zgCfAzdJM").build()

    app.add_handler(CommandHandler("start",start))
    app.add_handler(CommandHandler("flight",flight))
    app.add_handler(CommandHandler("metar",metar))
    app.add_handler(CommandHandler("taf",taf))
    app.add_handler(CommandHandler("notam",notam))
    app.add_handler(CommandHandler("airport",airport))

    print("Bot running")

    app.run_polling()

if __name__=="__main__":
    main()