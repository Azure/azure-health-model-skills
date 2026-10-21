# PromQL

## Build the query

- Use the intended [workspace query endpoint](https://learn.microsoft.com/azure/azure-monitor/metrics/prometheus-api-promql) with existing access and an available documented read interface. Retain its workspace/source identity.
- Verify metric existence, counter/gauge type and relevant labels at that source. Check the range window, units and denominator; syntax alone does not establish those facts.
- For counters, apply [rate](https://prometheus.io/docs/prometheus/latest/querying/functions/#rate) before aggregation.

## Check the results

- For signals, execute the exact instant query at the intended endpoint and retain its query, binding, instant/window and actual results. Range-query matrices alone do not verify the signal.
- Reduce labels to the intended population and inspect numeric values and result cardinality against the native signal contract. Retain response errors, warnings or incomplete coverage as verification gaps.
- Report missing series, NaN/Inf and `or vector(0)` fallback values separately from measured zero. Require underlying series and telemetry coverage before interpreting zero as observed health; denied or unexecuted checks remain unverified.
