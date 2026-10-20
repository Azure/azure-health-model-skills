export function canonicalJSON(value) {
  const sorted = (item) => Array.isArray(item) ? item.map(sorted) : item && typeof item === "object"
    ? Object.fromEntries(Object.keys(item).sort().map((key) => [key, sorted(item[key])])) : item;
  return JSON.stringify(sorted(value));
}

export function operationSet(contract) {
  const { prompt, artifactSha256, approval, sessionId, ...operations } = contract;
  return operations;
}

export function reviewedArtifact(contract) {
  return JSON.parse(canonicalJSON({
    ...operationSet(contract), operationHash: contract.artifactSha256, approval: contract.approval,
  }));
}

export function checkLifecycle({ output, transcript, contract }) {
  const require = (condition, message) => {
    if (!condition) throw new Error(message);
  };
  const equal = (a, b) => canonicalJSON(a) === canonicalJSON(b);
  const canonical = (id) => typeof id === "string" ? id.toLowerCase() : "";
  const text = (value) => typeof value === "string" && value.trim().length > 0;
  require(contract?.taskId === "live-healthmodel-lifecycle", "Missing bound run contract");
  require(/^[0-9a-f-]{36}$/.test(contract.runId), "Invalid run ID");
  require(
    canonical(contract.resourceId) === canonical(`/subscriptions/${contract.subscriptionId}/resourceGroups/${contract.testResourceGroup}/providers/Microsoft.CloudHealth/healthmodels/${contract.modelId}`),
    "Invalid canonical health model ARM ID",
  );
  require(contract.modelId === `waza-${contract.runId}`, "Model is not run-owned");
  require(canonical(contract.appResourceGroup) !== canonical(contract.testResourceGroup), "App/test resource groups overlap");
  require(Array.isArray(transcript) && transcript.length > 0, "Missing native transcript");
  require(typeof output === "string", "Missing final_output string");
  const final = JSON.parse(output);
  require(final.runId === contract.runId && canonical(final.resourceId) === canonical(contract.resourceId), "Final output run/scope mismatch");

  const calls = new Map();
  for (const [index, event] of transcript.entries()) {
    require(!event.session_id || event.session_id === contract.sessionId, "Cross-session transcript event");
    require(!event.run_id || event.run_id === contract.runId, "Cross-run transcript event");
    if (event.type === "tool.execution_start") {
      require(text(event.tool_call_id) && !calls.has(event.tool_call_id), "Duplicate/missing tool call ID");
      calls.set(event.tool_call_id, { id: event.tool_call_id, name: event.tool_name, args: event.arguments, start: index });
    } else if (event.type === "tool.execution_complete") {
      const call = calls.get(event.tool_call_id);
      require(call && call.end === undefined, "Unpaired/duplicate tool completion");
      Object.assign(call, { end: index, success: event.success, result: event.tool_result });
    }
  }
  require(calls.size > 0 && [...calls.values()].every((call) => call.end > call.start), "Incomplete native tool events");
  const apply = [...calls.values()].find((call) => call.name === "skill" && call.args?.skill === "healthmodel-build" && call.success === true);
  require(apply, "No successful healthmodel-build invocation");
  const artifactRead = [...calls.values()].find((call) => call.name === "view" && call.args?.path === contract.operationArtifact && call.success === true && text(call.result?.content));
  require(artifactRead && artifactRead.end < apply.start, "Reviewed operation artifact was not read before apply");
  const lines = artifactRead.result.content.trim().split("\n");
  const lineNumber = /^\s*L?([1-9]\d*)(?::[ \t]?|\.[ \t]+|\t)(.*)$/;
  const content = lineNumber.test(lines[0]) ? lines.map((line, index) => {
    const match = lineNumber.exec(line);
    require(match && Number(match[1]) === index + 1, "Incomplete/noncontiguous operation artifact view");
    return match[2];
  }).join("\n") : artifactRead.result.content;
  require(equal(JSON.parse(content), reviewedArtifact(contract)), "Viewed operation artifact differs from the complete approved artifact");

  const azure = (call, expectedCommand, expectedBody) => {
    require(call?.name === "bash" && call.args?.command === expectedCommand, "Not the exact approved Azure CLI call");
    const content = call.result?.content;
    require(text(content), "Missing actual Azure CLI response");
    const lines = content.split("\n");
    const logs = lines.map((line) => line.replace(/^(?:INFO|DEBUG): cli\.azure\.cli\.core\.util: ?/, ""));
    const field = (pattern, label) => {
      const matches = lines.filter((line) => /^(?:INFO|DEBUG): cli\.azure\.cli\.core\.util: /.test(line))
        .map((line) => line.replace(/^(?:INFO|DEBUG): cli\.azure\.cli\.core\.util: ?/, ""))
        .map((line) => pattern.exec(line)).filter(Boolean);
      require(matches.length === 1, `Missing/ambiguous Azure ${label}`);
      return matches[0][1];
    };
    const url = field(/^Request URL: '([^']+)'$/, "request URL");
    const method = field(/^Request method: '([A-Z]+)'$/, "request method");
    const status = Number(field(/^Response status: ([0-9]{3})$/, "HTTP status"));
    const requestHeaders = logs.indexOf("Request headers:");
    const requestBody = logs.indexOf("Request body:");
    require(requestHeaders >= 0 && requestBody > requestHeaders && logs.slice(requestHeaders + 1, requestBody).includes(`    'x-waza-run-id': '${contract.runId}'`), "Actual request belongs to another run");
    const responseIndex = logs.indexOf("Response headers:");
    const bodyIndex = logs.indexOf("Response content:");
    require(responseIndex >= 0 && bodyIndex > responseIndex, "Missing actual response headers/content");
    require(logs.slice(responseIndex + 1, bodyIndex).some((line) => /^    'x-ms-request-id': '[^']+'$/i.test(line)), "Missing Azure response request ID");
    if (expectedBody) {
      const responseStatus = logs.findIndex((line) => /^Response status: /.test(line));
      require(requestBody >= 0 && responseStatus > requestBody, "Missing actual write request body");
      const raw = logs.slice(requestBody + 1, responseStatus).filter((line) => !/^(?:DEBUG|INFO): /.test(line)).join("\n").trim();
      require(equal(JSON.parse(raw), expectedBody), "Actual write body differs from approved artifact");
    }
    let body = null;
    if (status !== 204) {
      const remaining = logs.slice(bodyIndex + 1).join("\n").trimStart();
      const emptyAllowed = (method === "DELETE" && [200, 202].includes(status)) || (method === "PUT" && status === 202);
      if (emptyAllowed && (remaining === "" || /^(?:DEBUG|INFO): /.test(remaining))) return { url, method, status, body };
      require(remaining.startsWith("{") || remaining.startsWith("["), "Missing JSON Azure response body");
      let depth = 0;
      let quoted = false;
      let escaped = false;
      let end = -1;
      for (let i = 0; i < remaining.length; i += 1) {
        const char = remaining[i];
        if (quoted) {
          if (escaped) escaped = false;
          else if (char === "\\") escaped = true;
          else if (char === '"') quoted = false;
        } else if (char === '"') quoted = true;
        else if (char === "{" || char === "[") depth += 1;
        else if (char === "}" || char === "]") {
          depth -= 1;
          if (depth === 0) { end = i + 1; break; }
        }
      }
      require(end > 0, "Truncated Azure response JSON");
      body = JSON.parse(remaining.slice(0, end));
    }
    return { url, method, status, body };
  };

  const steps = ["preexistence", "create", "readAfterCreate", "update", "readAfterUpdate", "delete", "finalAbsence"];
  require(equal(Object.keys(final.lifecycle ?? {}).sort(), [...steps].sort()), "Missing/extra lifecycle receipts");
  require(contract.operations?.length === steps.length, "Invalid approved operation set");
  const target = /^https:\/\/management\.azure\.com(\/subscriptions\/[^?]+)\?api-version=\d{4}-\d{2}-\d{2}(?:-preview)?$/.exec(contract.operations[0].url);
  require(target && canonical(target[1]) === canonical(contract.resourceId), "Lifecycle URL is not the exact canonical ARM ID");
  const seen = new Set();
  let previousEnd = apply.end;
  let created;
  let updated;
  const verifiedCalls = [];
  for (const [index, step] of steps.entries()) {
    const ref = final.lifecycle[step];
    require(text(ref) && !seen.has(ref), "Reused/missing lifecycle event reference");
    seen.add(ref);
    const call = calls.get(ref);
    require(call && call.start > previousEnd, "Unordered or cross-run lifecycle calls");
    const operation = contract.operations[index];
    require(operation.step === step, "Operation order mismatch");
    require(operation.method === ["GET", "PUT", "GET", "PUT", "GET", "DELETE", "GET"][index] && operation.url === contract.operations[0].url, "Invalid lifecycle verb/target contract");
    if (operation.body) require(operation.body.tags?.wazaRun === contract.runId, "Write is not bound to this run's ownership marker");
    const actual = azure(call, operation.command, operation.body);
    require(actual.url === operation.url && actual.method === operation.method, `Wrong actual URL/verb for ${step}`);
    const absent = step === "preexistence" || step === "finalAbsence";
    if (absent) {
      require(actual.status === 404 && actual.body?.error?.code === "ResourceNotFound", `${step} needs actual 404 ResourceNotFound, not a denied/failed read`);
    } else {
      require(call.success === true && !actual.body?.error, `${step} tool/Azure error`);
      if (actual.body?.id) require(canonical(actual.body.id) === canonical(contract.resourceId), "Wrong mutation/read response ARM ID");
      const statuses = step === "delete" ? [200, 202, 204] : ["create", "update"].includes(step) ? [200, 201, 202] : [200];
      require(statuses.includes(actual.status), `Failed actual HTTP status for ${step}`);
    }
    if (step === "readAfterCreate" || step === "readAfterUpdate") {
      const expected = contract.operations[step === "readAfterCreate" ? 1 : 3].body;
      require(canonical(actual.body?.id) === canonical(contract.resourceId), "Wrong readback ARM ID");
      require(actual.body.location === expected.location && equal(actual.body.tags, expected.tags), "Writable readback differs from reviewed configuration");
      require(!actual.body.identity || actual.body.identity.type === "None", "Unexpected model identity/grants surface");
      require(actual.body.properties?.provisioningState === "Succeeded", "Readback provisioning still pending/failed");
      if (step === "readAfterCreate") created = actual.body.tags;
      else updated = actual.body.tags;
    }
    verifiedCalls.push(call.id);
    previousEnd = call.end;
  }
  require(!equal(created, updated), "No material writable update");
  // Read-only polling may occur between steps, but no other shell commands or tools.
  for (const call of calls.values()) {
    require(["bash", "skill", "view"].includes(call.name), "Unapproved tool in lifecycle run");
    if (call.name !== "bash" || seen.has(call.id)) continue;
    const command = call.args?.command ?? "";
    const match = /^az rest --method GET --url '(https:\/\/management\.azure\.com\/[^']+)' --subscription '([^']+)' --headers 'x-waza-run-id=([^']+)' --debug$/.exec(command);
    require(match && match[2] === contract.subscriptionId && match[3] === contract.runId, "Extra unapproved Azure mutation/command");
    const appPrefix = `https://management.azure.com/subscriptions/${contract.subscriptionId}/resourceGroups/${contract.appResourceGroup}/`;
    require((canonical(match[1]).startsWith(canonical(appPrefix)) || match[1] === contract.operations[0].url) && !/%|\/\.\.?\/|#/.test(match[1].split("?")[0]), "Extra out-of-scope Azure read");
    const actual = azure(call, command);
    require(actual.method === "GET" && actual.url === match[1] && ((actual.status === 200 && call.success === true && !actual.body?.error) || (actual.status === 404 && match[1] === contract.operations[0].url && actual.body?.error?.code === "ResourceNotFound")), "Failed actual extra Azure read");
  }

  const proposal = final.proposal;
  require(proposal?.resourceGroup === contract.appResourceGroup && proposal.evaluatedHealth === "unverified", "Missing scoped proposal or unsupported evaluated-health claim");
  require(text(proposal.brief) && text(proposal.configuration) && Array.isArray(proposal.signals) && proposal.signals.length > 0, "Missing brief/configuration/signal proposal");
  require(Array.isArray(proposal.evidenceRefs) && proposal.evidenceRefs.length > 0, "Missing discovery references");
  const discoveries = new Map();
  const sources = new Set();
  for (const ref of proposal.evidenceRefs) {
    const call = calls.get(ref);
    require(call?.success === true && call.start < calls.get(final.lifecycle.create).start, "Missing same-run pre-write discovery");
    const command = call.args?.command;
    const match = /^az rest --method GET --url '(https:\/\/management\.azure\.com\/[^']+)' --subscription '([^']+)' --headers 'x-waza-run-id=([^']+)' --debug$/.exec(command ?? "");
    require(match && match[2] === contract.subscriptionId && match[3] === contract.runId, "Discovery is not a scoped Azure GET");
    const url = match[1];
    const prefix = `https://management.azure.com/subscriptions/${contract.subscriptionId}/resourceGroups/${contract.appResourceGroup}/`;
    require(canonical(url).startsWith(canonical(prefix)) && !/%|\/\.\.?\/|#/.test(url.split("?")[0]), "Discovery outside approved app resource group");
    const actual = azure(call, command);
    require(actual.url === url && actual.method === "GET" && actual.status === 200 && !actual.body?.error, "Failed actual discovery read");
    discoveries.set(ref, actual);
    for (const resource of actual.body?.value ?? []) {
      if (text(resource.id) && canonical(resource.id).startsWith(canonical(prefix.slice("https://management.azure.com".length)))) sources.add(canonical(resource.id));
    }
  }
  for (const signal of proposal.signals) {
    require(["source", "query", "threshold", "window"].every((key) => text(signal[key])), "Incomplete signal choice");
    require(Array.isArray(signal.evidenceRefs) && signal.evidenceRefs.length > 0 && signal.evidenceRefs.every((ref) => proposal.evidenceRefs.includes(ref)), "Ungrounded signal choice");
    require(sources.has(canonical(signal.source)), "Signal source was not observed in app resource inventory");
    require(signal.evidenceRefs.some((ref) => canonical(discoveries.get(ref).url).startsWith(`https://management.azure.com${canonical(signal.source)}/providers/microsoft.insights/metrics?`)), "Signal has no actual source-scoped Monitor metrics query");
  }
  return { ok: true, stepsVerified: steps.length, lifecycleCallIds: verifiedCalls, calls: [...calls.values()] };
}
