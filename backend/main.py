# backend/main.py
# #region インポート
from fastapi import FastAPI

# #endregion

# #region FastAPIインスタンスの生成
app = FastAPI(
    title="FuturumAI API",
    description="API for the FuturumAI Pokemon Battle Simulator.",
    version="0.1.0",
)
# #endregion

# #region エンドポイント定義
@app.get("/")
def read_root():
    """
    ルートエンドポイント。APIの基本情報を返す。
    """
    return {"project": "FuturumAI", "status": "ok"}


@app.get("/health")
def health_check():
    """
    ヘルスチェック用エンドポイント。サーバーが正常であれば200 OKを返す。
    """
    return {"status": "healthy"}

# #endregion