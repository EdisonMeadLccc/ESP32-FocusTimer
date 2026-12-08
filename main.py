import network
import socket
import time
from machine import Pin

# --- Wi-Fi Credentials ---
wifiSsid = "SSID"
wifiPassword = "Password"

# --- Pin Setup ---
ledRed    = Pin(25, Pin.OUT) # Focus
ledGreen  = Pin(26, Pin.OUT) # Short Break
ledYellow = Pin(27, Pin.OUT) # Long Break
buttonPin = Pin(32, Pin.IN, Pin.PULL_UP)

# --- Timer State ---
focusMin = 25
shortMin = 5
longMin  = 15

currentStage = "FOCUS"
completedSessions = 0
isRunning = False
remainingSec = focusMin * 60


def getStageDuration(stageName):
    if stageName == "FOCUS":
        return focusMin * 60
    if stageName == "SHORT_BREAK":
        return shortMin * 60
    return longMin * 60


def getStageLabel(stageName):
    if stageName == "FOCUS":
        return "Focus (Red)"
    if stageName == "SHORT_BREAK":
        return "Short Break (Green)"
    return "Long Break (Yellow)"


def updateLeds():
    ledRed.value(1 if (currentStage == "FOCUS" and isRunning) else 0)
    ledGreen.value(1 if (currentStage == "SHORT_BREAK" and isRunning) else 0)
    ledYellow.value(1 if (currentStage == "LONG_BREAK" and isRunning) else 0)


def advanceStage():
    global currentStage, completedSessions, remainingSec
    if currentStage == "FOCUS":
        completedSessions += 1
        currentStage = "LONG_BREAK" if (completedSessions % 4 == 0) else "SHORT_BREAK"
    else:
        currentStage = "FOCUS"
    remainingSec = getStageDuration(currentStage)
    updateLeds()


def connectWifi():
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    if not wlan.isconnected():
        print("Connecting to Wi-Fi...")
        wlan.connect(wifiSsid, wifiPassword)
        while not wlan.isconnected():
            time.sleep(0.5)
    ipAddr = wlan.ifconfig()[0]
    print("Connected! IP Address:", ipAddr)
    return ipAddr


def buildHtml():
    mins, secs = divmod(remainingSec, 60)
    stateText = "Running" if isRunning else "Paused"
    return f"""<!DOCTYPE html>
<html>
<head><title>Focus Timer</title></head>
<body>
  <h1>ESP32 Focus Timer</h1>
  <p>Stage: {getStageLabel(currentStage)}</p>
  <p>State: {stateText}</p>
  <p>Time Left: {mins}m {secs:02d}s</p>
  <hr>
  <form action="/update" method="POST">
    Focus (min): <input type="number" name="focus" min="1" max="120" value="{focusMin}"><br><br>
    Short Break (min): <input type="number" name="short" min="1" max="60" value="{shortMin}"><br><br>
    Long Break (min): <input type="number" name="long" min="1" max="90" value="{longMin}"><br><br>
    <button type="submit">Save and Reset</button>
  </form>
</body>
</html>"""


def handleClient(conn):
    global focusMin, shortMin, longMin, isRunning, currentStage, completedSessions, remainingSec
    try:
        conn.settimeout(1.0)
        request = conn.recv(1024).decode()
        if not request:
            return

        if request.startswith("POST /update"):
            parts = request.split("\r\n\r\n", 1)
            if len(parts) == 2:
                params = dict(item.split("=") for item in parts[1].split("&") if "=" in item)
                focusMin = max(1, int(params.get("focus", focusMin)))
                shortMin = max(1, int(params.get("short", shortMin)))
                longMin  = max(1, int(params.get("long", longMin)))

                isRunning = False
                currentStage = "FOCUS"
                completedSessions = 0
                remainingSec = getStageDuration(currentStage)
                updateLeds()

            conn.send(b"HTTP/1.1 303 See Other\r\nLocation: /\r\nConnection: close\r\n\r\n")
        else:
            html = buildHtml()
            conn.send(b"HTTP/1.1 200 OK\r\nContent-Type: text/html\r\nConnection: close\r\n\r\n")
            conn.send(html.encode())
    except Exception as e:
        print("Web error:", e)
    finally:
        conn.close()


# --- Startup ---
updateLeds()
connectWifi()

serverSocket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
serverSocket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
serverSocket.bind(("0.0.0.0", 80))
serverSocket.listen(5)
serverSocket.setblocking(False)
print("HTTP server running on Port 80")

# --- Main Loop ---
lastTickMs = time.ticks_ms()
lastBtnMs = 0
lastBtnState = 1

while True:
    nowMs = time.ticks_ms()

    # 1. Check physical button (200ms debounce)
    btnState = buttonPin.value()
    if btnState == 0 and lastBtnState == 1 and time.ticks_diff(nowMs, lastBtnMs) > 200:
        lastBtnMs = nowMs
        isRunning = not isRunning
        lastTickMs = nowMs
        updateLeds()
        print("Timer Started" if isRunning else "Timer Paused")
    lastBtnState = btnState

    # 2. Update countdown every 1000ms
    if isRunning and time.ticks_diff(nowMs, lastTickMs) >= 1000:
        lastTickMs = nowMs
        if remainingSec > 1:
            remainingSec -= 1
        else:
            advanceStage()

    # 3. Check for incoming web requests (non-blocking)
    try:
        conn, addr = serverSocket.accept()
        handleClient(conn)
    except OSError:
        pass

    time.sleep_ms(10)
