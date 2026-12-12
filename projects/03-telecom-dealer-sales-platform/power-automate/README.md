# Power Automate flows

Two cloud flows replaced the manual work the team did every week in SharePoint: watching for the files, downloading
them, keeping backups, deleting old backups and making sure nothing was missed.

## flow_WeeklyFilesArrived

| Step | Action | Detail |
|---|---|---|
| 1 | Trigger: *When a file is created in a folder* (SharePoint) | One trigger per source library; the folder name identifies the source |
| 2 | Condition | Ignore partial files: wait until the file size stops changing (two checks, 2 minutes apart) |
| 3 | Copy file | To `Backup/<Source>/<yyyy-MM-dd>/` in the same site, so the original drop is kept as received |
| 4 | Append to array | Collect the files of the run; when every expected source of the week has arrived (or at the weekly cut off time), continue |
| 5 | HTTP / runbook call | Start the Python job (`precleaner.py`, `activation_events_cleaner.py`, `onelake_upload.py`) with the list of files |
| 6 | On failure | Email to the data owner with the file name and the step that failed |

## flow_BackupRetention

| Step | Action | Detail |
|---|---|---|
| 1 | Trigger: *Recurrence* | Daily, 02:00 |
| 2 | Get files (properties only) | `Backup/` folders, filter `Created lt addDays(utcNow(), -30)` |
| 3 | Apply to each → Delete file | Backups older than 30 days are removed; SharePoint stops filling up |
| 4 | Compose + email | Weekly summary: files deleted and space recovered |

Why these steps stay in Power Automate instead of Fabric: the trigger lives in SharePoint, the client already licensed
Power Automate, and the business team can read and adjust a flow without touching the data platform.
