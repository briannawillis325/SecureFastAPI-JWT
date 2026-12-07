import os
from dotenv import load_dotenv, dotenv_values

load_dotenv ()

SECRET_KEY = os.getenv ("JWT_SECRET_KEY")
ALGORITHM = os.getenv ("JWT_ALGORITHM")

print ("Secret Key Loaded:", bool (SECRET_KEY))
print ("Algorithm:", ALGORITHM)
print ("Available Variables:", list (dotenv_values ("../.env").keys ()))