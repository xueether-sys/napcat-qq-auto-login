import hashlib
import json


with open("config.json", "r", encoding = "utf-8") as f:
    config = json.load(f)

def getYourNapcatToken():
    token = config["napcat_token"]
    token_hash256 = hashlib.sha256(
        (token + ".napcat").encode("utf-8")
    ).hexdigest()

    config["napcat_token_sha256"] = token_hash256
    with open("config.json", "w", encoding = "utf-8") as f:
        json.dump(config, f, indent = 4, ensure_ascii = False)
        print("Get Token Successful")

    return token_hash256

def getYourQQPassword():
    password = config["qq_password"]
    password_md5 = hashlib.md5(
        (password).encode("utf-8")
    ).hexdigest()
    config["qq_password_md5"] = password_md5
    with open("config.json", "w", encoding = "utf-8") as f:
        json.dump(config, f, indent = 4, ensure_ascii = False)
        print("Get Password Successful")
    return  password_md5

