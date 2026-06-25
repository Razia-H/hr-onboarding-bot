#!/usr/bin/env python3
"""
build.py
--------
Pre-downloads the SentenceTransformer model at build time so the first
request doesn't time out waiting for the download.
Run automatically by Render as part of the build command.
"""
from sentence_transformers import SentenceTransformer

print("Pre-downloading SentenceTransformer model...")
model = SentenceTransformer("all-MiniLM-L6-v2")
print("Model downloaded and cached successfully.")
