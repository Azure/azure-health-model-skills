# Azure metrics

## Build the query

- Read [metric definitions](https://learn.microsoft.com/rest/api/monitor/metric-definitions/list) from the actual scoped resource. Record the namespace, metric name, unit, dimensions, supported aggregations and time grains. Documentation or a catalog identifies candidates, not live availability.
- Choose the aggregation, window and dimension filters for the intended population. An absent definition or unsupported selection stays an explicit verification gap.
- When authorized deployed telemetry is available, execute that exact selection through an available documented read interface and retain its source, window and actual values. Definition-only evidence does not verify a numeric measurement.

## Check the response

- Inspect the returned series, cardinality, timestamps, errors and coverage. Keep null or missing datapoints separate from measured zero; a successful request without samples is not a verified numeric result.
- Check the [effective response parameters](https://learn.microsoft.com/rest/api/monitor/metrics/list). Report adjusted time grains or ignored filters. Claim an exact match only when the response confirms it; retain mismatches as gaps.
