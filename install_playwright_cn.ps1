# 使用国内镜像安装 Playwright 浏览器
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "使用国内镜像安装 Playwright 浏览器" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "正在设置国内镜像..." -ForegroundColor Yellow
$env:PLAYWRIGHT_DOWNLOAD_HOST = "https://npmmirror.com/mirrors/playwright"
Write-Host "镜像地址: $env:PLAYWRIGHT_DOWNLOAD_HOST" -ForegroundColor Green
Write-Host ""

Write-Host "开始下载 Chromium 浏览器..." -ForegroundColor Yellow
Write-Host "预计时间: 5-15分钟" -ForegroundColor Yellow
Write-Host ""

python -m playwright install chromium

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "安装完成！" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "验证安装..." -ForegroundColor Yellow
python -c "from playwright.sync_api import sync_playwright; print('Playwright 已就绪！')"
Write-Host ""

Write-Host "按任意键继续..." -ForegroundColor Gray
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
