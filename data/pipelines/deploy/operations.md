# Pipeline operations

How to start, monitor and debug pipeline jobs in Azure. See the [deployment README](README.md) for how it all fits together, and for the resource names per environment.

## Manually starting a job

`function/run_pipeline_job.sh` starts a one-off run on the `test` or `staging` environment. It calls the `POST /api/pipeline-jobs` route of the environment's scheduler Function App, which submits the Batch job(s) with its own settings and managed identity. Logs of these jobs have run origin `manual`. In production, new runs are only started by the daily schedule; to repeat a production job, see [Re-running a job](#re-running-a-job).

### Prerequisites

- Membership of the security group 'NRW developers'.
- `NRW_ENTRA_TENANT_ID`, `NRW_SUBSCRIPTION_ID` and `NRW_SCHEDULER_<ENVIRONMENT>_CLIENT_ID` set in `data/.env` or exported in your shell (shell values take precedence). Replace the `<fill-in>` placeholders from `data/.env.example` with the UUIDs from the Bitwarden collection 'Product - Impact based forecast platform/Development'. Only the scheduler client ID for the selected environment is required. The script rejects missing or invalid IDs before calling Azure CLI.
- Azure CLI 2.86.0 or newer installed. The script calls the route with `az rest`, and runs `az login` for the scheduler's tenant and scope when there is no valid login yet.

```zsh
brew update && brew install azure-cli
```

> Note: the Easy Auth configs of the Azure Function Apps need to trust 04b07795-8ddb-461a-bbee-02f9e1bf7b46, the client ID of the Azure CLI application.

### Starting a run

From `data/pipelines/deploy/`:

```bash
./function/run_pipeline_job.sh [--environment test|staging] [--hazard-type <hazard>] [--mock 0|1] [--country <ISO3>[,<ISO3>...]]
```

All options are optional. `--environment` defaults to `test`. Without the other options, the Function App submits exactly the jobs of the daily schedule, with live data (e.g. GloFAS for floods). For example:

```bash
# Same jobs as the daily schedule, on test
./function/run_pipeline_job.sh

# Floods only, with mock data containing an alert, for Kenya, on staging
./function/run_pipeline_job.sh --environment staging --hazard-type floods --mock 1 --country KEN
```

The script prints the IDs of the submitted Batch jobs.

## Re-running a job

`function/rerun_pipeline_job.sh` re-runs an existing Batch job, e.g. a failed scheduled job in production. It calls the `POST /api/pipeline-jobs/<job-id>/rerun` route of the environment's scheduler Function App, which is available in all environments. The Function App looks up the job in its Batch account and submits a new job with the same pipeline command: the same hazard, config, mock and countries.

The new job:

- gets its own job ID (`nrw-<hazard>-<yyyymmdd-HHMMSS>` of the moment of the re-run) and its own task log container;
- uses the current Function App settings and Key Vault secrets, and the current `pipelines:<NRW_ENVIRONMENT>` image;
- has run origin `manual`, so it can be told apart from the regular daily run in the logs.

It does not resume the original job. Check in the Batch account that the original job really failed (see [Checking job status](#checking-job-status)): re-running a job that is still running or succeeded processes the same data twice.

The route only accepts jobs that this scheduler submitted on the environment's own pool, with a pipeline command it would build identically. Otherwise it returns `422`; an unknown job ID returns `404`. It refuses all requests (`503`) while Easy Auth is not enabled on the Function App.

### Prerequisites

The same as for [manually starting a job](#prerequisites), with `NRW_SCHEDULER_PROD_CLIENT_ID` set for production.

### Re-running

From `data/pipelines/deploy/`:

```bash
./function/rerun_pipeline_job.sh --job-id <job-id> [--environment prod|staging|test]
```

`--environment` defaults to `prod`. For example:

```bash
# Re-run a failed scheduled floods job in production
./function/rerun_pipeline_job.sh --job-id nrw-floods-20261124-120000
```

The script prints the ID of the new Batch job and of the job it re-ran.

## Checking job status

In the environment's Batch account:

- **Jobs**: one job per run, named `nrw-<hazard>-<yyyymmdd-HHMMSS>`. Open the job, then its task, to see its state, exit code and (while the node is still running) its `stdout.txt` and `stderr.txt`.
- **Pools**: node counts and resize errors, for jobs that stay queued without starting.

Test and staging share a Batch account. To see which environment a job belongs to, check `NRW_ENVIRONMENT` in the task's environment settings.

## Logs

### Application Insights

Open **Logs** on the environment's Application Insights component. It contains both the pipeline logs (role name `nrw-pipeline`) and the scheduler Function App logs (role name = Function App name).

All warnings and errors in a time range:

```kusto
union traces, exceptions
| where timestamp between (datetime(2026-10-19T11:30Z) .. datetime(2026-10-19T14:00Z))
| where severityLevel >= 2
| order by timestamp asc
```

NRW-tagged pipeline messages start with a tag (`tag_<name>`, see `LogTag` in `pipelines/infra/utils/nrw_logger.py`) and a live-or-mock marker (`data_live` / `data_mock`). They include `customDimensions.run_origin` (`scheduled`, `manual`, `local`) and, when available, `job_id`, `hazard_type` and `country_code`. The job ID comes from Batch; local runs omit it. Hazard is available after loading the config and while processing the forecast; country is set only for a particular country's processing or failure. Startup, final summary, job-wide, third-party and older messages may therefore lack some or all of these fields.

For example, all logs of scheduled live runs:

```kusto
traces
| where message has "data_live"
| where customDimensions.run_origin == "scheduled"
| order by timestamp desc
```

For a specific Batch job:

```kusto
traces
| where cloud_RoleName == "nrw-pipeline"
| where tostring(customDimensions.job_id) == "nrw-floods-20261124-120000"
| project timestamp, severityLevel, message,
          hazard = tostring(customDimensions.hazard_type),
          country = tostring(customDimensions.country_code)
| order by timestamp asc
```

### Which countries ran for a hazard

Per country: how often its forecast started, completed and failed, and its latest status. A latest status of `started` means the forecast did not finish: it crashed, timed out or is still running. Set `hazard` and `lookback` at the top.

```kusto
let hazard = "floods";
let lookback = 2d;
traces
| where timestamp > ago(lookback)
| where cloud_RoleName == "nrw-pipeline"
| where message has "tag_infra"
| extend
    country = extract(@"for '([A-Z]{3})'", 1, message),
    dataMode = extract(@"data_(\w+)", 1, message),
    runOrigin = tostring(customDimensions.run_origin),
    status = case(
        message contains strcat("Forecast '", hazard, "' for"), "started",
        message contains strcat("Completed '", hazard, "' for"), "completed",
        message contains "Errors for", "failed",
        "")
| where isnotempty(status) and isnotempty(country)
| summarize
    started = countif(status == "started"),
    completed = countif(status == "completed"),
    failed = countif(status == "failed"),
    arg_max(timestamp, status)
    by country, runOrigin, dataMode
| project country, runOrigin, dataMode, lastStatus = status, lastSeen = timestamp, started, completed, failed
| order by lastStatus desc, country asc
```

The query above also works for older logs. The `Errors for '<country>'` message does not include the hazard; newer tagged records have it in `customDimensions.hazard_type`. If several hazards ran in the lookback period, narrow the query down to the run you are interested in.

### Pipeline and backend logs together

All Application Insights components write to the shared `nrw-app-law` Log Analytics workspace, so you can query pipeline and backend logs together there. The pipeline's requests to the API carry the headers `x-nrw-pipeline-run-origin` and `x-nrw-pipeline-source-target` (`live` / `mock`), so pipeline runs can also be traced on the backend side.

The workspace uses a different schema (`AppTraces`, `AppRequests`, `TimeGenerated`, `Message`, `AppRoleName`). Backend role names are `nrw-test`, `nrw-staging` and `nrw-prod`. For example, for test:

```kusto
union
    (AppRequests
     | where AppRoleName == "nrw-test"
     | where OperationName has "POST /api/alerts"
     | extend Component = "Backend API",
              Message = strcat(Name, " -> ", ResultCode)),
    (AppTraces
     | where AppRoleName == "nrw-test"
     | where Message has "/api/alerts"
     | extend Component = "Backend API"),
    (AppTraces
     | where AppRoleName == "nrw-pipeline"
     | where Message has "KEN"
     | extend Component = "Pipeline")
| where TimeGenerated > ago(2d)
| order by TimeGenerated asc
| project TimeGenerated, Component, Message
```

### Saving queries

To make a query reusable for the team, use **Save → Save as query** in the Logs blade, with category `NRW pipelines`. Saved queries are shared through a query pack and show up under **Queries** for everyone with access.

For a query with parameters, such as the hazard above, use **Save → Save as function** in the `nrw-app-law` workspace instead (rewritten to the workspace schema). It can then be called by name, e.g. `PipelineCountryStatus("floods")`.

To get new queries quickly, ask an LLM: select an existing query, add `pipelines/infra/utils/nrw_logger.py` and `pipelines/infra/run_forecasts.py` as context for the log tags and messages, and describe what you want to see.

### Raw task logs

The task's `stdout.txt` and `stderr.txt` contain all output of a job, including output that never reaches Application Insights, such as crashes during startup.

- While the job runs, and shortly after: in the Batch account under **Jobs → job → task**.
- After completion: open **Saved logs** on the task. The files are in the Batch-linked storage account under `job-<lowercase-job-id>/<task-id>/$TaskLog/` (or the convention's hashed container name when needed). The scheduler must have permission to create containers, and the node identity must be able to upload to them. Configure retention separately for these containers.
- Older runs remain in `nrw-data-cache/task-logs/<hazard>/<job-id>/`, subject to the existing 90-day retention rule; they are not automatically moved.

## Getting data for local debugging

GloFAS data of deployed runs is stored in the `nrw-data-cache` container of the environment's storage account (see [blob storage retention](README.md#blob-storage-retention)). To rerun a deployed run locally:

1. Download the files, e.g. the country-split data of MWI for 22 Aug 2026 from test. Run this from `data/`, so the files end up in `DATA_CACHE_DIR` (`./data/`). This needs `Storage Blob Data Reader` on the storage account; you can also download the files in the Azure Portal.

   ```bash
   az storage blob download-batch \
     --account-name nrwbatchtest \
     --source nrw-data-cache \
     --pattern "glofas/country_split/20260822/*MWI*" \
     --destination data \
     --auth-mode login
   ```

2. Run the pipeline on that data, from `data/`:

   ```bash
   uv run pipeline --config pipelines/infra/configs/floods.yaml \
     --country MWI \
     --local-data country \
     --local-data-date 20260822
   ```

See [using local data for debugging](../README.md#using-local-data-for-debugging) for the `--local-data` options.

## Alert emails

Each Batch account has a metric alert that fires when one or more tasks fail (`TaskFailEvent` > 0 in a 5-minute window) and emails the team. The test alert also covers staging, as they share a Batch account.

The email only says that a task failed, not why: check the logs above. The alert resolves itself after the next 5-minute window, so it can fire again on the next failure. The alert rules are defined in `NRW-infra`.

## Common problems

| Symptom                                         | Cause and fix                                                                                                                                                                                                                            |
| ----------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| No job was submitted at the scheduled time      | Check the scheduler's logs in Application Insights (role name = Function App name) and the Function App's **Environment variables**: every Key Vault reference must show as resolved. After rotating a secret, restart the Function App. |
| Task fails immediately with an image pull error | The image `pipelines:<NRW_ENVIRONMENT>` does not exist in `nrwdockerregistry`. Run the `publish_<env>_pipeline_docker_image` workflow.                                                                                                   |
| Job stays queued; no node starts                | Check the pool's resize errors. `AllocationFailed` with "subnet has delegation" means the pool subnet (`BatchPools-<env>`) has a subnet delegation, which must be removed in `NRW-infra`.                                                |
| Task ends with exit code 137                    | The pipeline ran out of memory on the node.                                                                                                                                                                                              |
| Task is terminated after 10 hours               | The task hit its maximum run time (`TASK_MAX_WALL_CLOCK_TIME` in [batch_client.py](function/batch_client.py)).                                                                                                                           |
| Manual run script fails with a permission error | Check the [prerequisites](#prerequisites) for the target environment.                                                                                                                                                                    |
| Re-run script fails with `503`                  | Easy Auth is not enabled on the scheduler Function App, so the re-run route refuses all requests. Enable Entra ID authentication, limited to the developer group.                                                                        |
