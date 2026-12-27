import os

from authlib.integrations.starlette_client import OAuth
from dotenv import load_dotenv

load_dotenv()

oauth = OAuth()

oauth.register(
    name="google",
    client_id=os.environ["GOOGLE_CLIENT_ID"],
    client_secret=os.environ["GOOGLE_CLIENT_SECRET"],
    server_metadata_url=os.environ["GOOGLE_DISCOVERY_URL"],
    client_kwargs={
        "scope": "openid email profile",
        "code_challenge_method": "S256"
    }
)