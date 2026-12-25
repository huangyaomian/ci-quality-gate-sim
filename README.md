# CI Quality Gate Simulation
模拟流水线：build 打包（唯一 tag）-> deploy 部署 -> api-test 质量门禁 -> rollback 自动回滚 -> notice 通知。
v1 为正常版本，v2 故意埋了价格 bug（100 变 9999），门禁不通过自动回滚到 v1。
运行：python3 pipeline.py，或在 Actions 页手动触发 workflow。
