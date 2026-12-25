#!/usr/bin/env bash
# 打包 -> 发布到 Render 外网 -> pytest 测外网接口 -> 不过回滚上一版本
set -u
cd "$(dirname "$0")"
echo "[pipeline] build: mvn package"
mvn -q -DskipTests package || exit 1
echo "[pipeline] deploy to Render + external gate + rollback on fail"
python3 scripts/render_deploy.py
