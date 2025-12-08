# AI News Classifier

Gemini APIを活用して、ニュース記事を自動分類・タグ付けするWebアプリケーションです。

## 機能要件

*   **カテゴリー選択**: WIRED JP (総合テクノロジー), GIZMODO JP (ガジェット・科学), ITmedia ビジネス (ビジネス) の3つのカテゴリーから選択可能。
*   **動的ニュース表示**: カテゴリー変更に応じて、RSSフィードから最新ニュースを取得し表示。
*   **AIタグ付け**: Gemini APIを使用して、各ニュース記事に自動でタグを生成・付与。
*   **リアルタイム性**: 常に最新のRSSフィードを取得。

## システム構成

### ロジック説明

1.  **カテゴリー選択**: ユーザーが画面上のボタン（WIRED JP (総合テクノロジー), GIZMODO JP (ガジェット・科学), ITmedia ビジネス (ビジネス)）をクリックします。
2.  **APIリクエスト**: フロントエンド（JavaScript）からバックエンド（Flask）の `/api/news` エンドポイントへ、選択されたカテゴリーをパラメータとしてリクエストを送信します。
3.  **RSS取得**: バックエンドは指定されたカテゴリーに対応するRSSフィードURLから最新記事データを取得（`feedparser`を使用）します。
4.  **レスポンス**: 取得した記事データ（タイトル、リンク、画像、要約など）をJSON形式でフロントエンドに返します。
5.  **画面描画**: フロントエンドは受け取ったデータを元にニュースカードを動的に生成し、画面に表示します。
6.  **タグ生成（非同期）**: ニュース表示後、各記事に対して `/api/tag` エンドポイントへリクエストを送信します。バックエンドはGemini APIを呼び出して記事のタイトル・要約からタグを生成し、フロントエンドに返します。これを受け取ってタグを表示します。

## セットアップ手順

本アプリケーションをローカル環境で動作させるための手順です。

### 前提条件

*   Python 3.8以上がインストールされていること
*   Gemini APIキーを取得していること

### インストール

1.  **リポジトリのクローン**
    ```bash
    git clone <repository-url>
    cd news-app
    ```

2.  **仮想環境の作成と有効化（推奨）**
    *   Windows:
        ```bash
        python -m venv venv
        venv\Scripts\activate
        ```
    *   Mac/Linux:
        ```bash
        python3 -m venv venv
        source venv/bin/activate
        ```

3.  **依存ライブラリのインストール**
    ```bash
    pip install -r requirements.txt
    ```

4.  **環境変数の設定**
    *   `.env.example` ファイルをコピーして `.env` ファイルを作成します。
    *   `.env` ファイルを開き、`GEMINI_API_KEY` に取得したAPIキーを設定します。
    ```text
    GEMINI_API_KEY=your_api_key_here
    ```

### 起動方法

1.  **アプリケーションの起動**
    ```bash
    python app.py
    ```

2.  **ブラウザでアクセス**
    ブラウザを開き、以下のURLにアクセスしてください。
    http://127.0.0.1:5000

## 技術スタック

*   **Backend**: Python, Flask
*   **Frontend**: HTML, CSS, JavaScript
*   **API**: Google Gemini API
*   **Library**: feedparser, python-dotenv, google-generativeai
