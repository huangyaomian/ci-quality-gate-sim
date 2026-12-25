#!/usr/bin/env bash
# 打包 -> 部署 -> 质量门禁(注册/登录接口) -> 不过自动回滚
set -u
cd "$(dirname "$0")"
PORT=18080; BASE=http://127.0.0.1:$PORT; PID=""
log(){ echo "[pipeline] $*"; }
gate(){
  local user="gate$RANDOM$RANDOM" jar=$1
  curl -sf -X POST -d "username=$user&password=GatePass123" $BASE/register >/dev/null || { log "gate register FAIL"; return 1; }
  curl -sf -c /tmp/gate-cookies.txt -X POST -d "username=$user&password=GatePass123" $BASE/login >/dev/null || { log "gate login FAIL"; return 1; }
  curl -sf -b /tmp/gate-cookies.txt $BASE/ | grep -q "登录成功" || { log "gate home FAIL"; return 1; }
  if curl -sf -X POST -d "username=$user&password=wrong" $BASE/login >/dev/null; then log "gate wrong-password FAIL"; return 1; fi
  log "gate PASS (register/login/home/wrong-password)"; return 0
}
deploy(){ # $1=jar $2=version $3=login-bug
  [ -n "$PID" ] && kill $PID 2>/dev/null; sleep 1
  PORT=$PORT APP_VERSION=$2 LOGIN_BUG=$3 java -jar "$1" > /tmp/app-$2.log 2>&1 & PID=$!
  for i in $(seq 1 30); do curl -sf $BASE/ >/dev/null && return 0; sleep 1; done
  log "deploy $2 failed to start"; cat /tmp/app-$2.log; return 1
}
log "build v1: mvn package"
mvn -q -DskipTests package || exit 1
cp target/ci-quality-gate-sim-1.0.0.jar app-v1.jar
log "deploy v1"; deploy app-v1.jar v1 false && gate app-v1.jar || { log "v1 gate failed"; exit 1; }
log "build v2 (带登录 bug)"; cp app-v1.jar app-v2.jar
log "deploy v2"; deploy app-v2.jar v2 true
if gate app-v2.jar; then log "v2 gate unexpectedly PASS"; else
  log "v2 gate FAIL -> rollback to v1"
  deploy app-v1.jar v1 false && gate app-v1.jar && log "rollback done, online=v1"
fi
[ -n "$PID" ] && kill $PID 2>/dev/null
