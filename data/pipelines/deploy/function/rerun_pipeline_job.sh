#!/usr/bin/env bash
#
# rerun_pipeline_job.sh — Re-run an existing Batch job of a deployed
# environment, through the HTTP route of its scheduler Function App.
#
# The Function App looks up the job in its Batch account and submits a new job
# with the same pipeline command (hazard, config, mock and countries). The new
# job gets its own job ID, uses the current Function App settings and secrets,
# and has run origin `manual`. It does not resume the original job.
#
# Prerequisites:
#   - Membership of the developer group assigned to the scheduler's Entra ID
#     enterprise application.
#   - Azure CLI 2.86.0 or newer installed. The script logs in when needed.
#   - NRW_ENTRA_TENANT_ID, NRW_SUBSCRIPTION_ID and
#     NRW_SCHEDULER_<ENVIRONMENT>_CLIENT_ID set in data/.env (see
#     data/.env.example) or in the shell environment.
#
# Usage:
#   ./rerun_pipeline_job.sh --job-id <job-id> [--environment prod|staging|test]
#   ./rerun_pipeline_job.sh --job-id nrw-floods-20261124-120000
#   ./rerun_pipeline_job.sh --job-id nrw-floods-20261124-120000 --environment staging

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=pipeline_job_common.sh
source "${SCRIPT_DIR}/pipeline_job_common.sh"

main() {
  local environment="prod"
  local job_id=""

  while [[ $# -gt 0 ]]; do
    case "$1" in
      --environment) environment="$(require_option_value "$@")"; shift 2 ;;
      --job-id) job_id="$(require_option_value "$@")"; shift 2 ;;
      -h | --help) print_usage; exit 0 ;;
      *) fail_with_usage "Unknown option '$1'." ;;
    esac
  done

  validate_options "${environment}" "${job_id}"

  echo "Re-running Batch job '${job_id}' on '${environment}'."
  if ! post_to_scheduler "${environment}" "pipeline-jobs/${job_id}/rerun" "{}"; then
    echo "Batch job '${job_id}' was not re-run." >&2
    exit 1
  fi
  echo "Batch job submitted. Monitor it in the Batch account or Application Insights."
}

# The Function App validates the job ID as well; these checks fail fast and
# keep the URL safe.
validate_options() {
  local environment="$1" job_id="$2"
  if [[ "${environment}" != "prod" && "${environment}" != "staging" && "${environment}" != "test" ]]; then
    fail_with_usage "Invalid environment '${environment}'. Use 'prod', 'staging' or 'test'."
  fi
  if [[ -z "${job_id}" ]]; then
    fail_with_usage "Option '--job-id' is required."
  fi
  if [[ ! "${job_id}" =~ ^[A-Za-z0-9_-]{1,64}$ ]]; then
    fail_with_usage "Invalid job ID '${job_id}'."
  fi
}

main "$@"
