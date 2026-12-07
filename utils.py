import os
import shutil

def initConfig():
    if not os.path.exists("config.json"):
        shutil.copyfile(
            "example_config.json",
            "config.json"
        )
        print("Config file has been created.")
        print("Please configure config.json and restart.")
        sys.exit(0)