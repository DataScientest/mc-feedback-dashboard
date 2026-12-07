# Config values

import os
from dotenv import load_dotenv

load_dotenv()


SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-12345")
SLACK_CHANNEL = os.getenv("SLACK_CHANNEL")
SLACK_TOKEN = os.getenv("SLACK_TOKEN")

# Seasonal theme: purely visual layer, loaded from static/themes/<name>.css|js.
# Switch off by setting SEASONAL_THEME= (empty) in .env, or change the default.
# Only names listed in AVAILABLE_SEASONAL_THEMES are honoured.
AVAILABLE_SEASONAL_THEMES = {"christmas"}
SEASONAL_THEME = os.getenv("SEASONAL_THEME", "christmas").strip().lower()
