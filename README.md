# ci-quality-gate-sim (Java Spring Boot)

模拟完整流水线：Maven 打包 jar -> 部署运行 -> 质量门禁真测注册/登录接口 -> v2 登录 bug 门禁不过 -> 自动回滚 v1 -> 复测通过。

- 架构：Java 17 + Spring Boot 3.3.5 + Maven
- 接口：GET / 登录页、POST /register、POST /login、GET /logout（Session cookie）
- 本地跑：`bash pipeline.sh`（需 JDK17 + Maven）
- CI：GitHub Actions 同样跑 pipeline.sh
