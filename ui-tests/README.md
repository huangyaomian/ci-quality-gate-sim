# ui-tests — Web UI 门禁（Playwright）

与 api-tests 分开的独立门禁：api-tests 测接口，ui-tests 测页面。
在流水线 ui-gate job 里跑，针对外网地址。

```bash
pip install -r ui-tests/requirements.txt
playwright install chromium
BASE_URL=https://ci-quality-gate-sim.onrender.com pytest ui-tests -v
```
