# KQL

## Build the query

- Inspect the actual tables and columns at the intended source/workspace. Set the resource scope and time window; missing schema remains a gap.
- For a signal, set `timeGrain` or an explicit KQL window. Set `valueColumnName` to the numeric result column. Group only when the measurement needs it.
- Execute the exact resolved query against that source through an available documented read interface before claiming verification. Retain query text, parameters, source/window, numeric column, cardinality and actual response evidence. Syntax or schema review alone is not execution.

## Check the response

- [Summarize](https://learn.microsoft.com/kusto/query/summarize-operator) without grouping can return a count of zero for empty input. Check data coverage separately; an aggregate zero alone does not prove observed healthy activity.
- Inspect [response errors](https://learn.microsoft.com/azure/azure-monitor/logs/api/response-format). HTTP 200 with `PartialError` is an incomplete result, not verified numeric evidence. Preserve empty, null, denied and partial outcomes distinctly.

## Use query templates

For [query templates](https://learn.microsoft.com/azure/azure-monitor/health-models/signals#query-templates), quote supported substitutions and check the resolved query for each entity. Retain the actual resolved text and entity/source/parameter binding for each execution. One successful binding does not verify the others; blocked or unexecuted bindings stay explicit.
