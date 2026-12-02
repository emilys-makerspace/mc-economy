#!/usr/bin/env bash
set -euo pipefail

mkdir -p coverage/client build/circleci/client
run_probe() {
  local name="$1" property="$2" prefix="$3"
  local run_root
  run_root="$(mktemp -d "/tmp/${prefix}XXXXXXXX")"
  local log="build/circleci/client/${name}.log"
  local data="coverage/client/${name}.exec"
  xvfb-run -a -s '-screen 0 1280x800x24' \
    ./gradlew runClient --console=plain -I .circleci/gradle-tests.init.gradle \
      "-P${property}" "-PeconomyRunRoot=${run_root}" "-PcircleciClientCoverage=${data}" 2>&1 | tee "$log"
  cp "${run_root}/client/${name}-passed.txt" "build/circleci/client/"
  test -s "$data"
}

run_probe corporate-workflow corporateWorkflowProbe economy-b0-06-
run_probe banking-dashboard bankingDashboardProbe economy-a10-02-01-
run_probe trader-custody traderCustodyProbe economy-a8-04-02-
