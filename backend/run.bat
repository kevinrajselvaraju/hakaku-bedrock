#!/bin/sh
# Start script for the streaming Lambda (a shell script, despite the name:
# Windows only marks files like .bat as executable when packaging the zip).
exec python3 stream_app.py
