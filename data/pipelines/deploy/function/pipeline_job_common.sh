#!/usr/bin/env bash
#
# pipeline_job_common.sh — Shared helpers for the scripts that call the HTTP
# routes of a scheduler Function App. Sourced, not executed.

COMMON_SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ENV_FILE="${COMMON_SCRIPT_DIR}/../../../.env"
# First version with `az login --subscription`.
MINIMUM_AZURE_CLI_VERSION="2.86.0"

# POSTs a JSON body to a route of the environment's scheduler Function App,
# authenticated with the Entra ID app of that environment.
post_to_scheduler() {
  local environment="$1" route="$2" request_body="$3"
  local environment_upper
  environment_upper="$(printf '%s' "${environment}" | tr '[:lower:]' '[:upper:]')"
  # Explicit exits: `set -e` is suspended when this is called in an `if` condition.
  local tenant_id subscription_id client_id
  tenant_id="$(read_setting NRW_ENTRA_TENANT_ID)" || exit 1
  subscription_id="$(read_setting NRW_SUBSCRIPTION_ID)" || exit 1
  client_id="$(read_setting "NRW_SCHEDULER_${environment_upper}_CLIENT_ID")" || exit 1
  require_azure_cli_version "${MINIMUM_AZURE_CLI_VERSION}"

  ensure_logged_in "${tenant_id}" "${subscription_id}" "${client_id}" || return 1
  az rest \
    --method post \
    --url "https://nrw-batch-scheduler-${environment}.azurewebsites.net/api/${route}" \
    --resource "api://${client_id}" \
    --headers "Content-Type=application/json" \
    --body "${request_body}"
}

# Logs in interactively only when no token for the scheduler can be acquired
# silently, e.g. on first use or after the refresh token expired.
ensure_logged_in() {
  local tenant_id="$1" subscription_id="$2" client_id="$3"
  if az account get-access-token \
    --tenant "${tenant_id}" \
    --resource "api://${client_id}" \
    --output none 2>/dev/null; then
    return
  fi
  echo "No valid Azure CLI login for the scheduler. Logging in..."
  az login \
    --tenant "${tenant_id}" \
    --subscription "${subscription_id}" \
    --scope "api://${client_id}/user_impersonation" \
    --output none
}

require_azure_cli_version() {
  local minimum_version="$1"
  if ! command -v az >/dev/null; then
    echo "Azure CLI not found. Install version ${minimum_version} or newer: https://learn.microsoft.com/cli/azure/install-azure-cli" >&2
    exit 1
  fi
  local installed_version
  installed_version="$(az version --query '"azure-cli"' --output tsv | tr -d '\r')"
  if ! is_version_at_least "${installed_version}" "${minimum_version}"; then
    echo "Azure CLI ${installed_version} is too old; version ${minimum_version} or newer is needed. Update with 'az upgrade'." >&2
    exit 1
  fi
}

is_version_at_least() {
  local installed_version="$1" minimum_version="$2"
  local -a installed_parts minimum_parts
  IFS=. read -r -a installed_parts <<<"${installed_version}"
  IFS=. read -r -a minimum_parts <<<"${minimum_version}"
  local index
  for index in 0 1 2; do
    local installed_part="${installed_parts[index]:-0}" minimum_part="${minimum_parts[index]:-0}"
    if ((10#${installed_part} != 10#${minimum_part})); then
      ((10#${installed_part} > 10#${minimum_part}))
      return
    fi
  done
}

# Prints the `# Usage:` comment block of the executed script.
print_usage() {
  sed -n '/^# Usage:/,/^[^#]/{/^#/p;}' "$0" | sed 's/^# \{0,1\}//'
}

fail_with_usage() {
  echo "$1" >&2
  print_usage >&2
  exit 1
}

require_option_value() {
  if [[ $# -lt 2 || "$2" == --* ]]; then
    fail_with_usage "Option '$1' requires a value."
  fi
  printf '%s' "$2"
}

# Reads a setting from the shell environment, or else from data/.env. The file
# is parsed, not sourced, so it cannot execute code.
read_setting() {
  local name="$1"
  local value="${!name:-}"
  if [[ -z "${value}" && -f "${ENV_FILE}" ]]; then
    value="$(sed -n "s/^[[:space:]]*${name}[[:space:]]*=[[:space:]]*//p" "${ENV_FILE}" | tail -n 1)"
    value="${value%"${value##*[![:space:]]}"}"
    value="${value#\"}"; value="${value%\"}"
    value="${value#\'}"; value="${value%\'}"
  fi
  if [[ -z "${value}" ]]; then
    echo "Setting '${name}' is not set. Get the value from Bitwarden and set it in your /data ENV file." >&2
    exit 1
  fi
  if [[ ! "${value}" =~ ^[[:xdigit:]]{8}-[[:xdigit:]]{4}-[[:xdigit:]]{4}-[[:xdigit:]]{4}-[[:xdigit:]]{12}$ ]]; then
    echo "Setting '${name}' must be a UUID. Get the value from Bitwarden and set it in your /data ENV file." >&2
    exit 1
  fi
  printf '%s' "${value}"
}
