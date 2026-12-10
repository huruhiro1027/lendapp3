# 備品貸出管理アプリ（後期第3回）

備品にカテゴリを設定でき、貸出・返却の履歴をユーザーごとに記録します。

## 起動方法（授業用 Dev Container）

1. ZIPを展開し、OneDrive の外に置いた `lendapp3` フォルダを VS Code で開きます。
2. Docker Desktop を起動し、VS Code のコマンドパレットから **Dev Containers: Reopen in Container** を選びます。
3. コンテナのターミナルで次を実行します。

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver 0.0.0.0:8000
```

[備品一覧](http://127.0.0.1:8000/)を開き、作成したユーザーでログインします。
「カテゴリ管理」で PC、カメラ、ケーブルなどのカテゴリを登録し、「備品を登録」でカテゴリ付きの備品を作成できます。
カテゴリと貸出履歴は[管理画面](http://127.0.0.1:8000/admin/)でも確認できます。

### Windows PowerShell で SQLite を使う場合

Python 3.12 以上をインストールし、展開した `lendapp3` フォルダで実行します。

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:DATABASE_URL = "sqlite:///db.sqlite3"
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py createsuperuser
.\.venv\Scripts\python.exe manage.py runserver
```

## 成績用課題の実装

| 難易度 | 実装した機能 | 確認方法 |
| --- | --- | --- |
| 1 | カテゴリで絞り込み | 一覧でカテゴリを選ぶと、該当する備品だけが表示される（例 `/?category=1`） |
| 1 | 期限切れを赤・太字で表示 | 返却予定日を過ぎた未返却レコードが一覧・自分の貸出・備品の履歴で強調される |
| 2 | 「自分の貸出」から返却 | `/my/` で「返却」を押すと、履歴に返却日時が残る |
| 2 | 備品ごとの貸出履歴 | 一覧の「貸出履歴」から `/<pk>/history/` を開き、貸出中・返却済みの履歴を確認できる |
| 3 | カテゴリの登録・編集・削除 | 「カテゴリ管理」で操作できる。削除したカテゴリを使っていた備品はカテゴリ未設定になる |
| 3 | 貸出期間の選択 | 3日・7日・14日から選択できる。初期値は7日 |

「自分の貸出」と備品ごとの履歴にはログインが必要です。返却できるのは借りた本人です。返却予定日当日は期限内です。

第2回のデータベースを引き継ぐ場合、ユーザー名と返却予定日を確認できた貸出中の備品は貸出履歴へ移行します。貸出日時は移行時刻になります。どちらかを確認できない備品は在庫ありに戻ります。付属の `.env` は授業のローカル環境用です。
