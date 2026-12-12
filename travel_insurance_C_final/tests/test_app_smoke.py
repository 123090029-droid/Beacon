"""Streamlit 应用冒烟测试：app.py 五页面导航无渲染异常。

需要 streamlit（在应用目录安装依赖后运行）：
    pip install -r requirements.txt
    python -m unittest tests.test_app_smoke -v

未安装 streamlit 时自动跳过，不影响其他测试。
"""

import os
import unittest

APP_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

try:
    from streamlit.testing.v1 import AppTest
    HAS_STREAMLIT = True
except ImportError:
    HAS_STREAMLIT = False


@unittest.skipUnless(HAS_STREAMLIT, "需要先安装 streamlit（pip install -r requirements.txt）")
class AppSmokeTest(unittest.TestCase):
    """逐页导航断言无异常；A 引擎已在 app.py 同级目录，应随应用正常加载。"""

    @classmethod
    def setUpClass(cls):
        cls.at = AppTest.from_file(os.path.join(APP_DIR, "app.py"), default_timeout=60)
        cls.at.run()
        if cls.at.exception:
            raise AssertionError(f"首页渲染异常: {list(map(str, cls.at.exception))}")
        # 守卫"空跑"：首页必须真的渲染出侧边栏导航
        assert len(cls.at.sidebar.radio) == 1, "侧边栏导航未渲染，应用可能没有执行 main()"

    def test_all_pages_navigate_without_error(self):
        for page in ["Home", "Create Trip Plan", "Portfolio", "My Policies", "Claims"]:
            with self.subTest(page=page):
                self.at.sidebar.radio[0].set_value(page)
                self.at.run()
                self.assertFalse(
                    self.at.exception,
                    f"{page} 页面渲染异常: {list(map(str, self.at.exception))}",
                )


if __name__ == "__main__":
    unittest.main()
