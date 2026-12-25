# api-tests — 质量门禁接口测试

Python + pytest + requests，黑盒测已部署服务的注册/登录接口。

```bash
pip install -r api-tests/requirements.txt
BASE_URL=http://127.0.0.1:18080 pytest api-tests -v
```

退出码 0 = 门禁 PASS，非 0 = FAIL，pipeline 自动回滚。
