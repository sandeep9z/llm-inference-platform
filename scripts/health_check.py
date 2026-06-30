#!/usr/bin/env python3
"""Health check script for LLM inference platform."""

import sys
import json
import argparse
import requests


def check_health(endpoint: str) -> bool:
    try:
        resp = requests.get(f"{endpoint}/health", timeout=5)
        return resp.status_code == 200
    except requests.exceptions.RequestException as e:
        print(f"Health check failed: {e}")
        return False


def check_models(endpoint: str) -> list:
    try:
        resp = requests.get(f"{endpoint}/v1/models", timeout=5)
        resp.raise_for_status()
        return resp.json().get("data", [])
    except requests.exceptions.RequestException as e:
        print(f"Model list failed: {e}")
        return []


def test_inference(endpoint: str, model: str) -> bool:
    payload = {
        "model": model,
        "prompt": "ping",
        "max_tokens": 5,
        "temperature": 0,
    }
    try:
        resp = requests.post(
            f"{endpoint}/v1/completions",
            json=payload,
            timeout=30,
        )
        resp.raise_for_status()
        result = resp.json()
        return "choices" in result and len(result["choices"]) > 0
    except requests.exceptions.RequestException as e:
        print(f"Inference test failed: {e}")
        return False


def main():
    parser = argparse.ArgumentParser(description="LLM platform health check")
    parser.add_argument("--endpoint", default="http://localhost:8000")
    parser.add_argument("--model", default="mistralai/Mistral-7B-Instruct-v0.2")
    args = parser.parse_args()

    print(f"Checking LLM platform at {args.endpoint}")

    if not check_health(args.endpoint):
        print("FAIL: Health endpoint down")
        sys.exit(1)
    print("OK: Health check passed")

    models = check_models(args.endpoint)
    if not models:
        print("WARN: No models loaded")
    else:
        print(f"OK: Models loaded: {[m['id'] for m in models]}")

    if not test_inference(args.endpoint, args.model):
        print("FAIL: Inference test failed")
        sys.exit(1)
    print("OK: Inference test passed")
    print("Platform is healthy")


if __name__ == "__main__":
    main()
