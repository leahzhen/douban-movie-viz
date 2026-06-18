@echo off
chcp 65001 >nul
echo ========================================
echo 使用国内镜像安装 Playwright 浏览器
echo ========================================
echo.
echo 正在设置国内镜像...
set PLAYWRIGHT_DOWNLOAD_HOST=https://npmmirror.com/mirrors/playwright
echo.
echo 开始下载 Chromium 浏览器...
echo 预计时间: 5-15分钟
echo.
python -m playwright install chromium
echo.
echo ========================================
echo 安装完成！
echo ========================================
echo.
echo 验证安装...
python -c "from playwright.sync_api import sync_playwright; print('Playwright 已就绪！')"
echo.
pause
