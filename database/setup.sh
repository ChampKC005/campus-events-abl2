#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
cat 01_schema.sql 03_triggers.sql 04_procedures.sql 02_sample_data.sql | mysql "$@"
