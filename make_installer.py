import os
import sys
import json

def get_input(prompt):
    return input(prompt).strip()

def main():
    print("🦞 Claw Ecosystem Installer Generator")
    print("======================================")

    # 1. Choose OS
    print("\n[1/4] Select your Operating System:")
    print("1) Windows")
    print("2) macOS (Intel or Apple Silicon)")
    print("3) Linux")
    os_choice = get_input("Choice (1-3): ")

    os_map = {"1": "windows", "2": "macos", "3": "linux"}
    target_os = os_map.get(os_choice, "linux")

    # 2. Choose LLM Provider
    print("\n[2/4] Choose your LLM Provider (Brain):")
    providers = [
        "OpenAI (GPT-4o)",
        "Anthropic (Claude 3.5)",
        "Google (Gemini)",
        "DeepSeek",
        "OpenRouter",
        "Groq",
        "Ollama (Local)",
        "LM Studio (Local)"
    ]
    for i, p in enumerate(providers, 1):
        print(f"{i}) {p}")
    llm_choice = get_input(f"Choice (1-{len(providers)}): ")

    try:
        provider = providers[int(llm_choice) - 1]
    except:
        provider = "OpenAI (GPT-4o)"

    # 3. Enter API Key (if not local)
    api_key = ""
    if "Local" not in provider:
        api_key = get_input(f"Enter your API Key for {provider}: ")
    else:
        print(f"Using local provider: {provider}. Ensure your local server is running on the default port.")

    # 4. Generate the Installer
    print("\n[4/4] Generating Installer Scripts...")

    # Configuration Data
    config = {
        "os": target_os,
        "llm_provider": provider,
        "api_key": api_key,
        "local_storage": True
    }

    # Write config to a hidden file for the setup scripts to read
    with open(".install_config.json", "w") as f:
        json.dump(config, f, indent=4)

    # Also write a .env for easy sourcing
    with open(".claw_env", "w") as f:
        f.write(f'export OPENCLAW_LLM_PROVIDER="{provider}"\n')
        f.write(f'export OPENCLAW_API_KEY="{api_key}"\n')

    # Generate setup-unix.sh
    unix_script = f"""#!/bin/bash
# Claw Ecosystem Setup Script for Unix-like systems
echo "Starting Claw Ecosystem Installation for {target_os}..."

# Load config
if [ -f .claw_env ]; then
    source .claw_env
fi

echo "Configured Brain: $OPENCLAW_LLM_PROVIDER"

# Ensure directories exist
mkdir -p ~/.openclaw/skills
mkdir -p ~/.openclaw/logs

# Check for dependencies
command -v git >/dev/null 2>&1 || {{ echo >&2 "Git is required but not installed. Aborting."; exit 1; }}
command -v node >/dev/null 2>&1 || {{ echo >&2 "Node.js is required but not installed. Aborting."; exit 1; }}
command -v python3 >/dev/null 2>&1 || {{ echo >&2 "Python 3 is required but not installed. Aborting."; exit 1; }}

echo "Installing OpenClaw dependencies..."
cd openclaw && npm install && cd ..

echo "Installing Agent Zero dependencies..."
cd agent-zero && pip install -r requirements.txt && cd ..

echo "Setup complete! Run 'node openclaw/openclaw.mjs' to start."
"""

    # Generate setup-win.ps1
    win_script = f"""# Claw Ecosystem Setup Script for Windows
Write-Host "Starting Claw Ecosystem Installation for Windows..."

# Load config
$config = Get-Content .install_config.json | ConvertFrom-Json
$PROVIDER = $config.llm_provider
$KEY = $config.api_key

Write-Host "Configured Brain: $PROVIDER"

# Ensure directories exist
$appData = [System.Environment]::GetFolderPath('ApplicationData')
$clawDir = Join-Path $appData "openclaw"
New-Item -ItemType Directory -Force -Path (Join-Path $clawDir "skills")
New-Item -ItemType Directory -Force -Path (Join-Path $clawDir "logs")

# Set Environment Variables (Current Session)
$env:OPENCLAW_LLM_PROVIDER = $PROVIDER
$env:OPENCLAW_API_KEY = $KEY

# Check for dependencies
if (!(Get-Command git -ErrorAction SilentlyContinue)) {{ Write-Error "Git is required."; exit }}
if (!(Get-Command node -ErrorAction SilentlyContinue)) {{ Write-Error "Node.js is required."; exit }}
if (!(Get-Command python -ErrorAction SilentlyContinue)) {{ Write-Error "Python is required."; exit }}

Write-Host "Installing OpenClaw dependencies..."
Set-Location openclaw
npm install
Set-Location ..

Write-Host "Installing Agent Zero dependencies..."
Set-Location agent-zero
pip install -r requirements.txt
Set-Location ..

Write-Host "Setup complete! Run 'node openclaw/openclaw.mjs' to start."
"""

    with open("setup-unix.sh", "w") as f:
        f.write(unix_script)
    os.chmod("setup-unix.sh", 0o755)

    with open("setup-win.ps1", "w") as f:
        f.write(win_script)

    print("\nSUCCESS: Installer generated!")
    print("- Run 'sh setup-unix.sh' on macOS/Linux")
    print("- Run './setup-win.ps1' on Windows")

if __name__ == "__main__":
    main()
