# Technion CS Hackathon 2026 AI&API Workshop

## Introduction
This repo holds the code for the AI&API workshop at the Technion CS Hackathon 2026.
In this workshop, we will learn how to use some examples of APIs that can help you in the hackathon.
In the technical part, we will learn how to build a simple Telegram bot that can be used as a general first response endpoint.

The workshop presentation is located in [link](https://docs.google.com/presentation/d/1_EYfik3V5WSUCKtwXCB_YTKN92ZQAFiobNU0kmjfn78/edit?usp=sharing)

## Prerequisites
- Python installed on your machine (preferably 3.13)
- Basic knowledge of Python programming
- Telegram account and the Telegram app installed on your computer or phone
- An OpenRouter account (https://openrouter.ai/)

## Setup
1. Install `uv` (if not installed), per [uv installation](https://docs.astral.sh/uv/getting-started/installation/):
  ```bash
  curl -LsSf https://astral.sh/uv/install.sh | sh  # macOS or Linux
  powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"  # Windows
  ```
1. Clone the repository:
  ```bash
  git clone
  cd hackathon-2026-workshop
  ```
2. Create a virtual environment + install requirements:
  ```bash
  uv sync
  ```
3. Initialize environment variables:
  ```bash
  cp .env.example .env
  ```
  Then fill the `.env` file with your API keys
4. Run the bot:
    ```bash
    uv run app.py
    ```
5. Open Telegram and search for your bot using the username you set when creating the bot.
6. Start a chat with your bot. Use `/help` or `/start` commands to check if everything works. Then use the `/ask <query>` command to instruct the bot.