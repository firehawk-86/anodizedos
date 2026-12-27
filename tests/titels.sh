#!/bin/bash
# titels.sh PAGE...: colour and feature pages on the G5 under the shared lock (titels-g5.sh)
cd "$(dirname "$0")/.."; exec 9>build/g5.lock; flock -w 280 9 || { echo "no turn"; exit 1; }; timeout 110 tests/g5ssh "bash /tmp/kan/titels-g5.sh $*" 9>&-; echo KLAAR
