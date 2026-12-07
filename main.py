import json
import requests
import sys
import time
import threading
import cryptography
import utils
import getYourTokenAndPassword as getTP
utils.initConfig()
with open("config.json", "r", encoding="utf-8") as f:
    config = json.load(f)

### define global const variables and other things
with open("config.json", "r", encoding="utf-8") as f:
    config = json.load(f)


PORT = config["port"]
SCHEME = config["scheme"]
HOST = config["host"]
BASE_URL = SCHEME + HOST +  ":" + PORT
TOKEN = config["napcat_token"]
CHECK_LOGIN_API = "/api/QQLogin/CheckLoginStatus"
PASSWORD_LOGIN_API = "/api/QQLogin/PasswordLogin"
NAPCAT_LOGIN_API = "/api/QQLogin/NapcatLogin"
CREDENTIAL_API = "/api/auth/login"
QQ_PASSWORD_MD5 = config["qq_password_md5"]
NAPCAT_TOKEN_SHA256 = config["napcat_token_sha256"]

CREDENTIAL = None
LAST_CREDENTIAL = None
FAILED_COUNT = 0
HTTP_FAILED_COUNT = 0
RETRY_CREDENTIAL = 5
RETRY_CREDENTIAL_TIME = 0
QQ_ONLINE = False
RETRY_TIME = config["retry_time"]
HTTP_RETRY_TIME = config["HTTP_retry_time"]




# def main():
#     isHTTPConnection()
#     isTokenSHA256AndPasswordMD5()
#     getCredential()
#     threading.Thread(
#         target=refreshCredential,
#         daemon=True
#     ).start()
#     loginByPassword()
#     while True:
#         checkQQ()

def main():
    if not isHTTPConnection():
        sys.exit(1)
    if not isTokenSHA256AndPasswordMD5():
        sys.exit(1)
    if not getCredential():
        sys.exit(1)
    threading.Thread(
        target=retryLoginQQ
    ).start()
    if not loginByPassword():
        retryLoginQQ()
    if checkQQ():
        while True:
            checkQQ()



def isTokenSHA256AndPasswordMD5():
    global QQ_PASSWORD_MD5,NAPCAT_TOKEN_SHA256

    check = None
    check1 = False
    check2 = False

    if not NAPCAT_TOKEN_SHA256:
        NAPCAT_TOKEN_SHA256 = getTP.getYourNapcatToken()
        check1 = True

    if not QQ_PASSWORD_MD5:
        QQ_PASSWORD_MD5 = getTP.getYourQQPassword()
        check2 = True

    if check1 and check2:
        check1 = False
        check2 = False
        return True
    elif check1 is None or check2 is None:
        check1 = False
        check2 = False
        return None
    else:
        check1 = False
        check2 = False
        return False

def retryLoginQQ():
    global FAILED_COUNT
    global QQ_ONLINE

    password = QQ_PASSWORD_MD5

    while FAILED_COUNT < RETRY_TIME:
        if not FAILED_COUNT:
            FAILED_COUNT = 1

        try:
            payload = {
                "passwordMd5": password,
                "uin": config["qq_account"]
            }

            headers = {
                "Accept": "application/json, text/plain, */*",
                "Content-Type": "application/json",
                "Authorization": f"Bearer {CREDENTIAL}"
            }

            response = requests.post(
                BASE_URL + PASSWORD_LOGIN_API,
                headers=headers,
                json=payload,
                timeout=10
            )
            checkHTTPStatus(response)
        except requests.exceptions.HTTPError as e:
            printError(e)
        except requests.exceptions.Timeout as e:
            printError(e)
        except requests.exceptions.ConnectionError as e:
            printError(e)
        except requests.exceptions.RequestException as e:
            printError(e)
        else:
            result = response.json()

            if FAILED_COUNT:
                QQ_ONLINE = False
                print(f"Retry login {FAILED_COUNT} times")
                FAILED_COUNT += 1

            if result["code"] == 0:
                QQ_ONLINE = True
            if isStopLogin():
                print("Login Successful")
                return True
            time.sleep(90)
    print("Login Failed!!!")
    sys.exit(1)

def isHTTPConnection():
    try:
        response = requests.get(
            BASE_URL,
            timeout=10
        )
        checkHTTPStatus(response)

    except requests.exceptions.HTTPError as e:
        printError(e)

    except requests.exceptions.Timeout as e:
        printError(e)

    except requests.exceptions.ConnectionError as e:
        printError(e)

    except requests.exceptions.RequestException as e:
        printError(e)

    else:
        print(response.status_code)
        print("HTTP Connection Successful")
        print("#" * 50)
        return True

    print("HTTP Connection Failed")
    print("#" * 50)
    return False

def checkHTTPStatus(response: requests.Response):
    status = response.status_code
    message = None

    if status >= 200 and status < 300:
        return

    elif status == 400:
        message = "Error 400"
        print("Error code 400")

    elif status == 401:
        message = "Error 401"
        print("Error code 401")

    elif status == 403:
        message = "Error 403"
        print("Error code 403")

    elif status == 404:
        message = "Error 404"
        print("Error code 404")

    elif status == 429:
        message = "Error 429"
        print("Error code 429")

    elif 500 <= status < 600:
        print(f"Other 5XX HTTP Error {status}")

    else:
        message = "HTTP Connection Error"

    raise requests.exceptions.HTTPError(
        f"{status}: {message}",
        response = response
    )

def checkQQOnline():
    global QQ_ONLINE

    try:
        headers = {
            "Authorization" : f"Bearer {CREDENTIAL}",
            "ContentType" : "application/json"
        }

        response = requests.post(
            BASE_URL + CHECK_LOGIN_API,
            headers = headers,
            timeout = 10
        )
        checkHTTPStatus(response)
        result = response.json()
    except requests.exceptions.HTTPError as e:
        printError(e)
    except requests.exceptions.Timeout as e:
        printError(e)
    except requests.exceptions.ConnectionError as e:
        printError(e)
    except requests.exceptions.RequestException as e:
        printError(e)
    else:
        if result["code"] == 0:
            QQ_ONLINE = True
        else:
            QQ_ONLINE = False
        return QQ_ONLINE

    QQ_ONLINE = None
    return QQ_ONLINE

def checkQQ():
    global QQ_ONLINE

    while True:
        is_online = checkQQOnline()
        if is_online is False:
            print("QQ Offline!!!")
            loginByPassword()
        elif is_online is None:
            for i in range(5):
                checkQQOnline()
                if is_online:
                    break
        if not isStopLogin():
            break
        QQ_ONLINE = True
        print("QQ Online!!!")
        time.sleep(30)
    QQ_ONLINE = False
    print(f"QQ Retry login too frequently!!!it's over {RETRY_TIME} times")

def getCredential():
    global CREDENTIAL
    global LAST_CREDENTIAL
    global RETRY_CREDENTIAL_TIME
    token_hash = NAPCAT_TOKEN_SHA256
    LAST_CREDENTIAL = CREDENTIAL

    try:
        payload = {
            "hash": token_hash
        }

        headers = {
            "Authorization": "Bearer",
            "Accept": "application/json, text/plain, */*",
            "Content-Type": "application/json"
        }

        response = requests.post(
            BASE_URL + CREDENTIAL_API,
            headers=headers,
            json=payload,
            timeout=10
        )
        checkHTTPStatus(response)
    except requests.exceptions.HTTPError as e:
        printError(e)
    except requests.exceptions.Timeout as e:
        printError(e)
    except requests.exceptions.ConnectionError as e:
        printError(e)
    except requests.exceptions.RequestException as e:
        printError(e)
    else:
        result = response.json()

        if result["code"] == 0:
            CREDENTIAL = result["data"]["Credential"]
            print("#" * 50)
            print("Successful get credential")
            print("#" * 50)

            if LAST_CREDENTIAL == CREDENTIAL:
                RETRY_CREDENTIAL_TIME = 0
                return True
            elif RETRY_CREDENTIAL_TIME < RETRY_CREDENTIAL and LAST_CREDENTIAL != CREDENTIAL:
                RETRY_CREDENTIAL_TIME += 1
                print(f"Retry get Credential {RETRY_CREDENTIAL_TIME} times")
                getCredential()
            else:
                RETRY_CREDENTIAL_TIME = 0
                print("Retry get Credential too much times!!!")
                return False
    print("Get Credential failed")
    print("#" * 50)
    return False

def qq():
    pass

def refreshCredential():
    while True:
        time.sleep(30 * 60)
        getCredential()

def loginByPassword():
    global FAILED_COUNT
    global QQ_ONLINE

    password = QQ_PASSWORD_MD5

    try:
        payload = {
            "passwordMd5": password,
            "uin": config["qq_account"]
        }

        headers = {
            "Accept": "application/json, text/plain, */*",
            "Content-Type": "application/json",
            "Authorization": f"Bearer {CREDENTIAL}"
        }

        response = requests.post(
            BASE_URL + PASSWORD_LOGIN_API,
            headers=headers,
            json=payload,
            timeout=10
        )
        checkHTTPStatus(response)
    except requests.exceptions.HTTPError as e:
        printError(e)
    except requests.exceptions.Timeout as e:
        printError(e)
    except requests.exceptions.ConnectionError as e:
        printError(e)
    except requests.exceptions.RequestException as e:
        printError(e)
    else:
        result = response.json()

        if result["code"] == 0:
            print("Login Successful!!!")
            return True
        elif result["message"] == "QQ Is Logined":
            print("QQ Is Logined")
            return True
    QQ_ONLINE = False
    FAILED_COUNT += 1
    print("Now Begin Retay Login")
    retryLoginQQ()

def isStopLogin():
    global FAILED_COUNT

    if FAILED_COUNT < 0:
        print(f"FAILED_COUNT =  + {FAILED_COUNT}")
        FAILED_COUNT = 0
        return False
    if FAILED_COUNT > RETRY_TIME:
        ### stop to try login qq again
        print(f"FAILED_COUNT = + {FAILED_COUNT}")
        FAILED_COUNT = 0
        return False
    if QQ_ONLINE:
        FAILED_COUNT = 0
        return True

def toStress(message, num = 3):
    num = int(num)
    if num < 3:
        num = 3
    for i in range(num):
        print(message)

def printError(e: Exception):
    print("=" * 60)
    print(f"Error type: {type(e).__name__}")
    print(f"Error message: {e}")
    print("=" * 60)

if __name__ == "__main__":
    main()