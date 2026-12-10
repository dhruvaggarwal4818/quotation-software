"""Run the development server. Honours the PORT environment variable (default 5000)."""

import os

from quotation import create_app

app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", "5000")))
