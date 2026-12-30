# Server check agent

A small AI agent that checks your Linux server every 10 minutes and explains the result in simple English.

It can only run four read-only checks: disk, memory, load and failed services. It cannot change your server.

## Run it on an Ubuntu server

```bash
# 1. Log in and install what you need
ssh -i key.pem ubuntu@SERVER_IP
sudo apt update
sudo apt install -y git python3-venv

# 2. Copy the code
git clone https://github.com/vigneshr-cloud/server-check-agent.git agent
cd agent
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt

# 3. Add your key (keep "your-key" to try demo mode, no cost)
cp .env.example .env
chmod 600 .env
nano .env

# 4. Keep it running
sudo cp agent.service /etc/systemd/system/agent.service
sudo systemctl enable --now agent

# 5. Read the logs
journalctl -u agent -f
```

## Before you sleep

- Set a spending limit at your AI provider. Every check uses the API.
- Never push `.env` to GitHub.
- Stop the server after practice. It costs money.

Made by [@vignesh.raveendran_official](https://www.instagram.com/vignesh.raveendran_official/)
