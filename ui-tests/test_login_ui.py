"""Web UI gate demo cases (Playwright): page rendering + register/login flow."""


def test_home_page_shows_login_form(page, base_url):
    page.goto(base_url)
    assert "ci-quality-gate-sim" in page.content()
    assert page.locator("form[action='/login']").count() == 1
    assert page.locator("form[action='/register']").count() == 1


def test_register_and_login_via_ui(page, base_url, credentials):
    page.goto(base_url)
    reg = page.locator("form[action='/register']")
    reg.locator("input[name='username']").fill(credentials["username"])
    reg.locator("input[name='password']").fill(credentials["password"])
    reg.locator("button, input[type='submit']").first.click()
    page.wait_for_load_state("networkidle")
    assert "注册成功" in page.content()
    page.goto(base_url)

    login = page.locator("form[action='/login']")
    login.locator("input[name='username']").fill(credentials["username"])
    login.locator("input[name='password']").fill(credentials["password"])
    login.locator("button, input[type='submit']").first.click()
    page.wait_for_load_state("networkidle")
    assert "登录成功" in page.content()


def test_wrong_password_shows_error(page, base_url, credentials):
    page.goto(base_url)
    login = page.locator("form[action='/login']")
    login.locator("input[name='username']").fill(credentials["username"])
    login.locator("input[name='password']").fill("wrong-password")
    login.locator("button, input[type='submit']").first.click()
    page.wait_for_load_state("networkidle")
    assert "登录成功" not in page.content()
