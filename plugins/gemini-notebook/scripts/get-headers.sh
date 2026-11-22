#!/usr/bin/env bash
# headersHelper for the Gemini Notebook API MCP server.
# Prints {"Authorization": "Bearer <token>", "x-goog-user-project": "<project>"} on stdout.
# Reads Application Default Credentials through gcloud, so the one-hour token is
# minted again on every connect. Nothing is written to disk.
# Project id: $GOOGLE_CLOUD_PROJECT, else `gcloud config get-value project`.
set -euo pipefail

if ! command -v gcloud >/dev/null 2>&1; then
  echo "gemini-notebook: gcloud not found. Install the Google Cloud CLI." >&2
  exit 1
fi

project="${GOOGLE_CLOUD_PROJECT:-$(gcloud config get-value project 2>/dev/null || true)}"
if [ -z "$project" ] || [ "$project" = "(unset)" ]; then
  echo "gemini-notebook: no project. Set GOOGLE_CLOUD_PROJECT or run: gcloud config set project <id>" >&2
  exit 1
fi

if ! token="$(gcloud auth application-default print-access-token 2>/dev/null)" || [ -z "$token" ]; then
  echo "gemini-notebook: no ADC token. Run: gcloud auth application-default login --scopes=https://www.googleapis.com/auth/cloud-platform,https://www.googleapis.com/auth/notebook" >&2
  exit 1
fi

case "$token$project" in
  *\"* | *\\* | *$'\n'*) echo "gemini-notebook: unexpected characters in token or project id" >&2; exit 1 ;;
esac

printf '{"Authorization": "Bearer %s", "x-goog-user-project": "%s"}\n' "$token" "$project"
