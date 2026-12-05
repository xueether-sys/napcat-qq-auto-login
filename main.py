import json
import requests
import sys
import time
import getYourTokenAndPassword as getTP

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
FAILED_COUNT = 0
HTTP_FAILED_COUNT = 0
QQ_ONLINE = False
RETRY_TIME = config["retry_time"]
HTTP_RETRY_TIME = config["HTTP_retry_time"]

# def main():
#     global HTTP_FAILED_COUNT
#
#     isTokenSHA256AndPasswordMD5()
#
#     if not QQ_ONLINE:
#         while (HTTP_FAILED_COUNT < HTTP_RETRY_TIME):
#             HTTP_FAILED_COUNT += 1
#             if isHTTPConnection():
#                 HTTP_FAILED_COUNT = 0
#                 break
#         if not HTTP_FAILED_COUNT < HTTP_RETRY_TIME:
#             HTTP_FAILED_COUNT = 0
#             print("ERROR: Http Connection")
#             return
#     if CREDENTIAL is None:
#         getCredential()
#     loginByPassword()
#     if not QQ_ONLINE:
#         print("Need to scan OR code!!!")

def main():
    isHTTPConnection()
    isTokenSHA256AndPasswordMD5()
    getCredential()
    loginByPassword()
    while True:
        checkQQ()

def isTokenSHA256AndPasswordMD5():
    global QQ_PASSWORD_MD5,NAPCAT_TOKEN_SHA256

    if not NAPCAT_TOKEN_SHA256:
        NAPCAT_TOKEN_SHA256 = getTP.getYourNapcatToken()
    if not QQ_PASSWORD_MD5:
        QQ_PASSWORD_MD5 = getTP.getYourQQPassword()

def checkLoginStatus():
    global FAILED_COUNT

    while(FAILED_COUNT < RETRY_TIME):
        loginByPassword()
        FAILED_COUNT += 1
        if checkQQOnline():
            break;
    if checkQQOnline():
        FAILED_COUNT = 0
        return
    elif not (FAILED_COUNT < RETRY_TIME):
        print(f"Retry failed,toal to {RETRY_TIME} times")
        sys.exit(1)
    else:
        print("ERROR!!!Please Check!!!")

def isHTTPConnection():
    response = requests.get(
        BASE_URL,
        timeout = 10
    )
    result = response.status_code
    if result != 200:
        print("HTTP Connection Error: + result")
        print("#" * 50)
        return False
    else:
        print(result)
        print("HTTP Connection Successful")
        print("#" * 50)
        return True

def loginNapcat():
    global CREDENTIAL
    token_hash = NAPCAT_TOKEN_SHA256

    response = requests.post(
        BASE_URL + NAPCAT_LOGIN_API,
        json = {"hash":token_hash},
        timeout = 10
    )

    result = response.json()

    if result["code"] == 0:
        CREDENTIAL = result["data"]["Credential"]
        print("login napcat Successfully")
    else:
        print("login napcat Failed")
        print(result)

def checkQQOnline():
    global QQ_ONLINE

    headers = {
        "Authorization" : f"Bearer {CREDENTIAL}",
        "ContentType" : "application/json"
    }

    response = requests.post(
        BASE_URL + CHECK_LOGIN_API,
        headers = headers,
        timeout = 10
    )

    result = response.json()

    if result["code"] == 0:
        QQ_ONLINE = True
    else:
        QQ_ONLINE = False
    return QQ_ONLINE

def checkQQ():
    global QQ_ONLINE

    while True:
        if not QQ_ONLINE:
            print("QQ Offline!!!")
            loginByPassword()
        if not isStopLogin():
            break
        QQ_ONLINE = True
        print("QQ Online!!!")
        time.sleep(30)
    QQ_ONLINE = False
    print(f"QQ Retry login too frequently!!!it's over {RETRY_TIME} times")

def getCredential():
    global CREDENTIAL
    token_hash = NAPCAT_TOKEN_SHA256

    if token_hash:
        print("successful")
    else:
        print("failed")

    payload = {
        "hash" : token_hash
    }

    headers = {
        "Authorization" : "Bearer",
        "Accept" : "application/json, text/plain, */*",
        "Content-Type" : "application/json"
    }

    response = requests.post(
        BASE_URL + CREDENTIAL_API,
        headers = headers,
        json = payload,
        timeout = 10
    )

    result = response.json()

    if result["code"] == 0:
        CREDENTIAL = result["data"]["Credential"]
        print("Successful get credential")
        print("#" * 50)
        return True
    else:
        print("Get credential failed")
        print("#" * 50)
        return False

def loginByPassword():
    global FAILED_COUNT
    global QQ_ONLINE

    password = QQ_PASSWORD_MD5

    count = 0
    while count < RETRY_TIME:
        count += 1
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

        if FAILED_COUNT:
            QQ_ONLINE = False
            print(f"Retry login {FAILED_COUNT} times")
            FAILED_COUNT += 1
        if checkQQOnline():
            QQ_ONLINE = True
        time.sleep(90)

        if isStopLogin():
            print("Login Successful")
            return True

    print("Login Failed!!!")
    return False

def isStopLogin():
    global FAILED_COUNT

    if (FAILED_COUNT < 0):
        print("FAILED_COUNT = " + {FAILED_COUNT})
        FAILED_COUNT = 0
        return False
    if(FAILED_COUNT > RETRY_TIME):
        ### stop to try login qq again
        print("FAILED_COUNT = " + {FAILED_COUNT})
        FAILED_COUNT = 0
        return False
    if(QQ_ONLINE):
        FAILED_COUNT = 0
        return True

def toStress(message, num = 3):
    num = int(num)
    if num < 3:
        num = 3

    else:
        for i in range(num):
            print(message)

if __name__ == "__main__":
    main()