#!/bin/bash
set -e
uvicorn main:app --reload --port 3000
