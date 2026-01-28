# app/main.py
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import os
from pathlib import Path

# データベースとルーターのインポート(エラーハンドリング付き)
try:
    from app.core.database import engine, Base
    from app.api import routes
    from app.core.config import settings
    
    # データベーステーブル作成
    Base.metadata.create_all(bind=engine)
    print("✓ データベーステーブル作成成功")
except Exception as e:
    print(f"警告: データベース初期化エラー: {e}")
    print("APIルート無しで起動します")
    Base = None
    routes = None
    
    class Settings:
        PROJECT_NAME = "AutoTestHub"
    settings = Settings()

app = FastAPI(title=settings.PROJECT_NAME)

# 静的ファイルディレクトリの確認・作成
static_path = Path("app/static")
if not static_path.exists():
    static_path.mkdir(parents=True, exist_ok=True)
    (static_path / "screenshots").mkdir(exist_ok=True)
    print(f"✓ {static_path} フォルダを作成しました")

# テンプレートディレクトリの確認・作成
templates_path = Path("app/templates")
if not templates_path.exists():
    templates_path.mkdir(parents=True, exist_ok=True)
    print(f"✓ {templates_path} フォルダを作成しました")

# 静的ファイルマウント(エラーハンドリング付き)
try:
    app.mount("/static", StaticFiles(directory="app/static"), name="static")
    print("✓ 静的ファイルマウント成功")
except Exception as e:
    print(f"警告: 静的ファイルマウントエラー: {e}")

# テンプレート設定
templates = Jinja2Templates(directory="app/templates")

# APIルーター追加(存在する場合のみ)
if routes:
    try:
        app.include_router(routes.router, prefix="/api", tags=["tests"])
        print("✓ APIルーター登録成功")
    except Exception as e:
        print(f"警告: APIルーター登録エラー: {e}")

# ルートページ
@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    try:
        return templates.TemplateResponse("index.html", {"request": request})
    except Exception as e:
        print(f"テンプレートエラー: {e}")
        # フォールバック: 直接HTMLを返す
        return HTMLResponse(content="""
        <!DOCTYPE html>
        <html lang="ja">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>AutoTestHub</title>
            <style>
                body { font-family: Arial, sans-serif; max-width: 800px; margin: 50px auto; padding: 20px; }
                h1 { color: #2563eb; }
                a { display: block; margin: 10px 0; color: #2563eb; text-decoration: none; }
                a:hover { text-decoration: underline; }
            </style>
        </head>
        <body>
            <h1>AutoTestHub</h1>
            <p>テスト自動化ダッシュボード</p>
            <h2>メニュー</h2>
            <a href="/api/docs">📚 API Documentation</a>
            <a href="/health">❤️ Health Check</a>
            <p style="color: #ef4444; margin-top: 30px;">
                ⚠️ テンプレートファイルが見つかりません。<br>
                app/templates/index.html を作成してください。
            </p>
        </body>
        </html>
        """)

@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request):
    try:
        return templates.TemplateResponse("dashboard.html", {"request": request})
    except Exception as e:
        return HTMLResponse(content=f"""
        <html>
            <body>
                <h1>Dashboard</h1>
                <p>テンプレートファイルが見つかりません: {e}</p>
                <a href="/">ホームに戻る</a>
            </body>
        </html>
        """)

@app.get("/suites", response_class=HTMLResponse)
async def suites(request: Request):
    try:
        return templates.TemplateResponse("suites.html", {"request": request})
    except Exception as e:
        return HTMLResponse(content=f"""
        <html>
            <body>
                <h1>Test Suites</h1>
                <p>テンプレートファイルが見つかりません: {e}</p>
                <a href="/">ホームに戻る</a>
            </body>
        </html>
        """)

# ヘルスチェック
@app.get("/health")
async def health_check():
    return {
        "status": "ok",
        "message": "Application is running",
        "templates_exist": templates_path.exists(),
        "static_exist": static_path.exists()
    }

if __name__ == "__main__":
    import uvicorn
    print("=" * 50)
    print("AutoTestHub Starting...")
    print(f"Templates directory: {templates_path.absolute()}")
    print(f"Static directory: {static_path.absolute()}")
    print("=" * 50)
    uvicorn.run(app, host="0.0.0.0", port=8000)