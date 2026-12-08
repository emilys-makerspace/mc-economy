# A3 shared execution contract

**Status: Implemented**

All 5 selectable A3 packages were implemented in their recorded scopes. [A3-05 handoff](../../../.codex/phases/A3/A3-05.md)

Read the [phase design](DESIGN.md), including its approved policy entries, and the [project verification guide](../../../.codex/VERIFICATION.md). Where the design labels a technical choice as proposed, resolve it within the selected package and document the choice.

Each package requires explicit invocation, verified prerequisites and approved decisions applicable to its scope. Read this specification and only the relevant A1/A2 contracts. Use the A1 storage migration and validated backup policy for schema changes. Persist each accepted mutation's records, projections and outcome atomically with versioned canonical requests and original operation IDs. Early authorization, malformed input and overload failures do not consume an ID. An equivalent authorized replay returns the original durable outcome. A changed payload conflicts. A disconnected client can query or retry the original ID. An uncertain commit follows A1 recovery, and delivery failure never triggers a second mutation.

Use server-owned time for UTC audit records and journal sequence for commit order. Use revisions for optimistic checks. Keep caps, permissions and state checks in the transaction or consistent read snapshot. Bound request and response sizes using A1 limits and report private diagnostics through existing codes and counters without account data in routine logs. No new settings unless the approved package identifies an operator need. Each package must define relevant unit and storage integration fixtures, restart/recovery cases and bounded query or load checks. For runnable deliveries run the required Java 21 build, runClient help and dry run, with configured runClient/runServer, registered mod source set and required runtime dependencies. Record scope and results in the package handoff.

