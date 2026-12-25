# CI Quality Gate Simulation
模拟流水线：build 打包（唯一 tag）-> deploy 部署 -> api-test 质量门禁 -> rollback 自动回滚 -> notice 通知。
登录页面：python3 webapp.py 后打开 http://localhost:8000 ，可注册、登录、退出；账号存 users.json，密码加盐哈希。
流水线门禁会真起服务测注册/登录接口：注册新账号、正确密码登录、带 cookie 访问首页、错误密码被拒。v1 正常，v2 故意埋了登录 bug（登录永远失败），门禁不通过自动回滚到 v1 并再测一遍。
运行：python3 pipeline.py，或在 Actions 页手动触发 workflow。
